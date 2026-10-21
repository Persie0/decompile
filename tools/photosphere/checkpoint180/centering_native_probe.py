#!/usr/bin/env python3
"""Bounded native probe of source-byte sign interpretation at 0x324620."""
from pathlib import Path
import hashlib
import json
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_PROT_ALL
from unicorn.arm64_const import *

ELF = next((p for p in Path(__file__).resolve().parents if (p / "research").is_dir() and (p / "tools").is_dir()), Path.cwd()) / "research/native/liblightcycle.so"
EXPECTED = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PAGE = 0x1000
HEAP = 0x800000
STACK = 0x900000
START = 0x324620
STOP = 0x323FEC


def load(uc):
    with ELF.open("rb") as f:
        elf = ELFFile(f)
        for seg in elf.iter_segments():
            if seg["p_type"] != "PT_LOAD":
                continue
            va, off = int(seg["p_vaddr"]), int(seg["p_offset"])
            filesz, memsz = int(seg["p_filesz"]), int(seg["p_memsz"])
            lo, hi = va & ~(PAGE - 1), (va + memsz + PAGE - 1) & ~(PAGE - 1)
            try:
                uc.mem_map(lo, hi - lo, UC_PROT_ALL)
            except Exception:
                pass
            f.seek(off)
            uc.mem_write(va, f.read(filesz))
            if memsz > filesz:
                uc.mem_write(va + filesz, b"\0" * (memsz - filesz))


def run(source: int, base: int, mask: int):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    load(uc)
    uc.mem_map(HEAP, 0x10000, UC_PROT_ALL)
    uc.mem_map(STACK, 0x10000, UC_PROT_ALL)
    src, dst, msk = HEAP + 0x100, HEAP + 0x200, HEAP + 0x300
    uc.mem_write(src, bytes([source]))
    uc.mem_write(dst, bytes([base]))
    uc.mem_write(msk, bytes([mask]))
    sp = STACK + 0x8000
    uc.mem_write(sp + 0x128, struct.pack("<I", 1))  # loop width
    uc.mem_write(sp + 0x12c, struct.pack("<I", 1))  # loop height
    uc.reg_write(UC_ARM64_REG_SP, sp)
    uc.reg_write(UC_ARM64_REG_X13, src)
    uc.reg_write(UC_ARM64_REG_X14, dst)
    uc.reg_write(UC_ARM64_REG_X15, msk)
    uc.reg_write(UC_ARM64_REG_X16, 0)
    uc.reg_write(UC_ARM64_REG_X30, 0xA00000)
    uc.reg_write(UC_ARM64_REG_W2, 127)
    uc.reg_write(UC_ARM64_REG_W3, (-127) & 0xFFFFFFFF)
    # Isolate just the signed-byte contribution by setting its rational gain
    # to one: w4=0, s8=s9=1. The native loads, sentinel handling, sxtb,
    # addition, signed clamp and byte store still execute unchanged.
    uc.reg_write(UC_ARM64_REG_W4, 0)
    uc.reg_write(UC_ARM64_REG_S8, struct.unpack("<I", struct.pack("<f", 1.0))[0])
    uc.reg_write(UC_ARM64_REG_S9, struct.unpack("<I", struct.pack("<f", 1.0))[0])
    stopped = []

    def hook(emu, address, size, data):
        if address == STOP:
            stopped.append(address)
            emu.emu_stop()

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(START, 0, count=1000)
    if not stopped:
        raise RuntimeError("native one-pixel body did not reach loop exit")
    return uc.mem_read(dst, 1)[0]


def run_i16(source: int, base: int):
    """Execute the signed-16 add/saturate body for one level>0 sample."""
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    load(uc)
    uc.mem_map(HEAP, 0x10000, UC_PROT_ALL)
    src, dst = HEAP + 0x100, HEAP + 0x200
    uc.mem_write(src, struct.pack("<h", source))
    uc.mem_write(dst, struct.pack("<h", base))
    uc.reg_write(UC_ARM64_REG_X15, src)
    uc.reg_write(UC_ARM64_REG_X16, dst)
    uc.reg_write(UC_ARM64_REG_X17, 1)
    uc.reg_write(UC_ARM64_REG_W2, 32767)
    uc.reg_write(UC_ARM64_REG_W3, (-32767) & 0xFFFFFFFF)
    stops = {0x324250, 0x324284}
    seen = []

    def hook(emu, address, size, data):
        if address in stops:
            seen.append(address)
            emu.emu_stop()

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(0x324260, 0, count=20)
    if not seen:
        raise RuntimeError("native i16 add body did not reach its sample exit")
    return struct.unpack("<h", uc.mem_read(dst, 2))[0], hex(seen[0])


def main():
    digest = hashlib.sha256(ELF.read_bytes()).hexdigest()
    if digest != EXPECTED:
        raise SystemExit(f"ELF SHA-256 mismatch: {digest}")
    samples = [0, 1, 127, 128, 129, 255]
    cases = []
    for source in samples:
        got = run(source, 0x80, 1)
        signed = source if source < 128 else source - 256
        contribution = max(-127, min(127, signed)) if source else 0
        expected = contribution & 0xFF
        cases.append({"source_u8": source, "signed_source": signed,
                      "dest_initial": 128, "mask": 1,
                      "dest_after_native": got, "expected": expected})
    # Inactive mask and zero-valued source leave an existing destination alone.
    inactive = run(255, 77, 0)
    zero_source = run(0, 77, 1)
    # Non-sentinel active base accumulates the signed source then saturates.
    add_to_10 = run(129, 10, 1)
    i16_cases = []
    for source, base in [(0, -32768), (1, -32768), (0x1234, -32768),
                         (-32768, 1000), (32767, 1000)]:
        got, stop = run_i16(source, base)
        expected = base if source == 0 else max(-32767, min(32767, base + source))
        i16_cases.append({"source_i16": source, "dest_initial_i16": base,
                          "dest_after_native_i16": got, "expected": expected,
                          "sample_exit": stop})
    print(json.dumps({"elf_sha256": digest, "function_va": hex(START),
                      "contract": "active nonzero byte is sign-extended directly; 0x80 base is cleared; sum clamps to [-127,127]",
                      "cases": cases, "inactive_mask_preserves_77": inactive,
                      "zero_source_preserves_77": zero_source,
                      "base_10_plus_source_129": add_to_10,
                      "higher_level_i16_cases": i16_cases}, indent=2))
    if any(c["dest_after_native"] != c["expected"] for c in cases):
        raise SystemExit("native byte mapping mismatch")
    if (inactive, zero_source, add_to_10) != (77, 77, (-117) & 0xFF):
        raise SystemExit("native mask/base contract mismatch")
    if any(c["dest_after_native_i16"] != c["expected"] for c in i16_cases):
        raise SystemExit("native i16 add contract mismatch")


if __name__ == "__main__":
    main()
