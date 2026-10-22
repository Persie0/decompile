#!/usr/bin/env python3
"""Execute only the original signed add/clamp instruction blocks under Unicorn."""
import hashlib
import importlib.util
import json
import struct
from pathlib import Path
from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs
from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import *

HERE = Path(__file__).resolve()
VM_PATH = HERE.parents[2] / "checkpoint190/native_chroma_resize_probe.py"
spec = importlib.util.spec_from_file_location("native_vm", VM_PATH)
vm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vm)
EXPECTED = vm.EXPECTED
SOURCE = vm.SW + 0x2000
DEST = vm.SW + 0x2100
STOP_PC = 0x70200000

uc = vm.create_vm()
uc.mem_map(STOP_PC, 0x1000, 7)
uc.hook_add(UC_HOOK_CODE, lambda e, a, _s, _u: e.reg_write(UC_ARM64_REG_PC, STOP_PC) if a in (0x324250, 0x324434) else None)

def run_short(src, dst):
    uc.mem_write(SOURCE, struct.pack("<h", src))
    uc.mem_write(DEST, struct.pack("<h", dst))
    for reg, value in [(UC_ARM64_REG_SP, vm.STACK + 0xf000),
                       (UC_ARM64_REG_X30, STOP_PC),
                       (UC_ARM64_REG_X15, SOURCE),
                       (UC_ARM64_REG_X16, DEST),
                       (UC_ARM64_REG_W2, 32767),
                       (UC_ARM64_REG_W3, (-32767) & 0xffffffff)]:
        uc.reg_write(reg, value)
    uc.emu_start(0x324260, STOP_PC, count=32)
    assert uc.reg_read(UC_ARM64_REG_PC) == STOP_PC
    return struct.unpack("<h", uc.mem_read(DEST, 2))[0]

def run_byte(src, dst):
    uc.mem_write(SOURCE, struct.pack("b", src))
    uc.mem_write(DEST, struct.pack("b", dst))
    for reg, value in [(UC_ARM64_REG_SP, vm.STACK + 0xf000),
                       (UC_ARM64_REG_X30, STOP_PC),
                       (UC_ARM64_REG_X15, SOURCE),
                       (UC_ARM64_REG_X14, DEST),
                       (UC_ARM64_REG_X16, 0),
                       (UC_ARM64_REG_W0, 127),
                       (UC_ARM64_REG_W1, (-127) & 0xffffffff)]:
        uc.reg_write(reg, value)
    uc.emu_start(0x324440, STOP_PC, count=32)
    assert uc.reg_read(UC_ARM64_REG_PC) == STOP_PC
    return struct.unpack("b", uc.mem_read(DEST, 1))[0]

short_values = [-32768, -32767, -1, 0, 1, 32766, 32767]
byte_values = [-128, -127, -1, 0, 1, 126, 127]
short_cases, byte_cases = [], []
for src in short_values:
    for dst in short_values:
        actual = run_short(src, dst)
        expected = dst if src == 0 else max(-32767, min(32767, dst + src))
        assert actual == expected, ("s16", src, dst, actual, expected)
        short_cases.append({"src": src, "dst": dst, "actual": actual})
for src in byte_values:
    for dst in byte_values:
        actual = run_byte(src, dst)
        expected = dst if src == 0 else max(-127, min(127, dst + src))
        assert actual == expected, ("s8", src, dst, actual, expected)
        byte_cases.append({"src": src, "dst": dst, "actual": actual})

# Inspect the full 0x323f2c code extent only for vector/SIMD instructions.
raw = vm.ELF_PATH.read_bytes()
with vm.ELF_PATH.open("rb") as f:
    segs = [s for s in ELFFile(f).iter_segments() if s["p_type"] == "PT_LOAD"]
start, end = 0x323f2c, 0x3252b8
seg = next(s for s in segs if s["p_vaddr"] <= start and end <= s["p_vaddr"] + s["p_filesz"])
off = seg["p_offset"] + start - seg["p_vaddr"]
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
ins = list(md.disasm(raw[off:off + end - start], start))
vector_ops = [i for i in ins if any(r.startswith("v") for r in i.op_str.split(","))]
# Scalar float registers are sN/dN and do not enter this list.
result = {
    "elf_sha256": hashlib.sha256(raw).hexdigest(),
    "scope": "native instruction blocks only; not a call to 0x323f2c",
    "native_entry_blocks": {"s16": "0x324260", "s8": "0x324440"},
    "execution": "original ARM64 instructions under Unicorn; branch backedges land at a stop hook",
    "s16_cases": len(short_cases), "s16_exact": True,
    "s8_cases": len(byte_cases), "s8_exact": True,
    "s16_fixture": short_cases,
    "s8_fixture": byte_cases,
    "whole_function_decode_count": len(ins),
    "vector_simd_instruction_count": len(vector_ops),
    "vector_simd_mnemonics": sorted({i.mnemonic for i in vector_ops}),
    "note": "The observed add/clamp branches are scalar. No SIMD-vs-scalar divergence is demonstrated; this probe only validates these scalar blocks."
}
assert result["elf_sha256"] == EXPECTED
assert len(short_cases) == len(byte_cases) == 49
assert result["s16_exact"] and result["s8_exact"]
HERE.with_name("native-arithmetic-fixtures.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({k: v for k, v in result.items() if "fixture" not in k}, indent=2))
