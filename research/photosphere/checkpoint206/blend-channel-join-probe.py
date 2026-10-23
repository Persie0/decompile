#!/usr/bin/env python3
"""Join the native multiband vtable to its original ARM64 channel-join method.

The static checks connect Blend -> per-channel insertion/weighted block,
collapse and interleave methods on one vtable. Unicorn then dispatches the
interleave slot from that native vtable on bounded gray-plane fixtures.
"""
from __future__ import annotations
import hashlib, json, struct
from pathlib import Path
from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_INVALID, UC_PROT_ALL
from unicorn.arm64_const import *

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
ELF_PATH = ROOT / "research/native/liblightcycle.so"
SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
VT = 0x40cff8
BLEND = 0x320058
CHANNEL = 0x32114c
COLLAPSE = 0x32169c
JOIN = 0x321718
ACCUM = 0x323f2c
WEIGHTED_BLOCK = 0x324f80
RET, STACK = 0x70000000, 0x71000000
OBJ = 0x72000000
REGION = 0x72001000
WRAPS = [0x72002000, 0x72002020, 0x72002040, 0x72002060]
DESCS = [0x72003000, 0x72003040, 0x72003080, 0x720030c0]
DATA = [0x72100000, 0x72101000, 0x72102000, 0x72103000]

def desc(data: int, w: int, h: int, stride: int) -> bytes:
    b = bytearray(0x30)
    struct.pack_into("<QII", b, 0, data, w, h)
    struct.pack_into("<i", b, 0x14, stride)
    return bytes(b)

with ELF_PATH.open("rb") as f:
    elf = ELFFile(f)
    loads = [(s, s.data()) for s in elf.iter_segments() if s["p_type"] == "PT_LOAD"]
    relocs = {r.entry["r_offset"]: r.entry["r_addend"] for sec in elf.iter_sections()
              if sec["sh_type"] == "SHT_RELA" for r in sec.iter_relocations()}
raw = ELF_PATH.read_bytes()
assert hashlib.sha256(raw).hexdigest() == SHA

def instructions(start: int, size: int) -> dict[int, tuple[str, str]]:
    seg = next(s for s, _ in loads if s["p_vaddr"] <= start and start + size <= s["p_vaddr"] + s["p_filesz"])
    off = seg["p_offset"] + start - seg["p_vaddr"]
    return {i.address: (i.mnemonic, i.op_str) for i in Cs(CS_ARCH_ARM64, CS_MODE_ARM).disasm(raw[off:off+size], start)}

blend = instructions(BLEND, 0x7c0)
channel = instructions(CHANNEL, 0x560)
accum = instructions(ACCUM, 0x1300)
join_ins = instructions(JOIN, 0x240)

# Same processor vtable: high Blend's slot +0x50 is the per-channel worker;
# +0x58 collapses three planes and +0x60 joins the byte planes.
assert relocs[VT + 0x20] == BLEND
assert relocs[VT + 0x50] == CHANNEL
assert relocs[VT + 0x58] == COLLAPSE
assert relocs[VT + 0x60] == JOIN
assert blend[0x32033c] == ("ldr", "x8, [x8, #0x50]")
assert blend[0x320344] == ("blr", "x8")
# The per-channel worker calls the native pyramid accumulator twice; the
# selected per-band operation is 0x323f2c, which contains the recovered
# weighted i16 accumulation block at 0x324f80.
assert channel[0x321480] == ("bl", "#0x323f2c")
assert channel[0x32139c] == ("bl", "#0x323f2c")
assert channel[0x321528] == ("mov", "w2, #2")
assert channel[0x32152c] == ("bl", "#0x323f2c")
assert accum[0x323fc8] == ("fmov", "s8, #1.00000000")
assert accum[0x323fd0] == ("fmov", "s9, #1.00000000")
assert accum[0x324fb0][0] == "fmul" and accum[0x324fc0][0] == "fdiv"
assert accum[0x324fe0][0] == "strh"
assert not any(operands.split(",", 1)[0].strip() in ("s8", "s9")
               for address, (_, operands) in accum.items() if 0x323fd4 <= address < 0x324fb0)
# Join uses three source descriptors and destination descriptor; it checks
# equal source dimensions and copies three byte samples into destination triplets.
assert join_ins[0x32172c] == ("ldrsw", "x9, [x11, #8]")
assert join_ins[0x321734] == ("b.ne", "#0x321828")
assert join_ins[0x3217d4] == ("ldrb", "w13, [x11, x15]")
assert join_ins[0x3217dc] == ("strb", "w13, [x10]")
assert join_ins[0x3217e0] == ("ldrb", "w13, [x12, x15]")
assert join_ins[0x3217e4] == ("strb", "w13, [x10, #1]")
assert join_ins[0x3217e8] == ("ldrb", "w13, [x14, x15]")
assert join_ins[0x3217ec] == ("strb", "w13, [x10, #2]")

uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
lo = min(s["p_vaddr"] for s, _ in loads) & ~0xfff
hi = (max(s["p_vaddr"] + s["p_memsz"] for s, _ in loads) + 0xfff) & ~0xfff
uc.mem_map(lo, hi-lo, UC_PROT_ALL)
for s, data in loads:
    uc.mem_write(s["p_vaddr"], data)
for a, n in [(RET, 0x1000), (STACK, 0x10000), (OBJ, 0x1000), (REGION, 0x1000),
             (WRAPS[0], 0x1000), (DESCS[0], 0x1000),
             *((a, 0x1000) for a in DATA)]:
    uc.mem_map(a, n, UC_PROT_ALL)

w, h = 5, 4
strides = [8, 9, 10, 17]
planes = []
for c, (wrap, dp, data, stride) in enumerate(zip(WRAPS, DESCS, DATA, strides)):
    if c < 3:
        plane = bytearray([0xA5] * (stride*h))
        for y in range(h):
            for x in range(w):
                plane[y*stride+x] = (c*70 + y*13 + x*3 + 1) & 255
    else:
        plane = bytearray([0xCC] * (stride*h))
    uc.mem_write(data, bytes(plane))
    uc.mem_write(dp, desc(data, w, h, stride))
    uc.mem_write(wrap+8, dp.to_bytes(8, "little"))
    planes.append(plane)

# Native rect is [left, top, right, bottom], inclusive. Join is dispatched
# from the same class vtable's +0x60 entry, with padded one-channel inputs and
# a padded three-byte destination row.
uc.mem_write(REGION, struct.pack("<4i", 1, 1, 4, 3))
uc.mem_write(OBJ, VT.to_bytes(8, "little"))
calls = []
bad = []
def hook(emu, address, size, user):
    if address == JOIN:
        calls.append({"pc": hex(address), "x0_this": hex(emu.reg_read(UC_ARM64_REG_X0)),
                      "x1": hex(emu.reg_read(UC_ARM64_REG_X1)), "x2": hex(emu.reg_read(UC_ARM64_REG_X2)),
                      "x3": hex(emu.reg_read(UC_ARM64_REG_X3)), "x4": hex(emu.reg_read(UC_ARM64_REG_X4)),
                      "x5": hex(emu.reg_read(UC_ARM64_REG_X5))})
    if address == RET:
        emu.emu_stop()
uc.hook_add(UC_HOOK_CODE, hook)
def invalid(emu, access, address, size, value, user):
    bad.append({"access": access, "address": hex(address), "pc": hex(emu.reg_read(UC_ARM64_REG_PC))})
    return False
uc.hook_add(UC_HOOK_MEM_INVALID, invalid)

dest_stride = 19
dest = bytearray([0xCC] * (dest_stride*h))
uc.mem_write(DATA[3], bytes(dest))
# Destination descriptor uses the same logical dimensions and padded row.
uc.mem_write(DESCS[3], desc(DATA[3], w, h, dest_stride))
uc.reg_write(UC_ARM64_REG_SP, STACK+0xf000)
uc.reg_write(UC_ARM64_REG_X30, RET)
uc.reg_write(UC_ARM64_REG_X0, OBJ)
uc.reg_write(UC_ARM64_REG_X1, WRAPS[0])
uc.reg_write(UC_ARM64_REG_X2, WRAPS[1])
uc.reg_write(UC_ARM64_REG_X3, WRAPS[2])
uc.reg_write(UC_ARM64_REG_X4, REGION)
uc.reg_write(UC_ARM64_REG_X5, WRAPS[3])
target = relocs[VT+0x60]
uc.emu_start(target, RET, count=10000)
actual = bytes(uc.mem_read(DATA[3], dest_stride*h))
expected = bytearray(dest)
for y in range(1, 4):
    for x in range(1, 5):
        out = (y-1)*dest_stride + (x-1)*3
        expected[out:out+3] = bytes(planes[c][y*strides[c]+x] for c in range(3))
assert actual == bytes(expected), {"actual": actual.hex(), "expected": bytes(expected).hex()}
assert len(calls) == 1 and not bad, {"calls": calls, "invalid": bad}

result = {
    "native_elf_sha256": SHA,
    "processor_vtable": hex(VT),
    "native_addresses": {
        "Blend": hex(BLEND), "per_channel_worker": hex(CHANNEL), "collapse_three_planes": hex(COLLAPSE),
        "channel_join": hex(JOIN), "pyramid_accumulator": hex(ACCUM), "weighted_i16_block": hex(WEIGHTED_BLOCK)
    },
    "verified_live_call_chain": [
        "0x320058 Blend is vtable slot +0x20",
        "Blend dispatches three per-channel operations through slot +0x50 (0x32114c)",
        "0x32114c enters 0x323f2c for per-band source accumulation; 0x324f80 is its weighted signed-i16 block",
        "same vtable slot +0x58 is the three-plane collapse; +0x60 is byte-plane interleave"
    ],
    "runtime_probe": {
        "entry_dispatch": f"vtable[+0x60] -> {hex(target)}",
        "region_inclusive": [1, 1, 4, 3], "plane_shape": [w, h],
        "plane_strides_bytes": strides[:3], "destination_stride_bytes": dest_stride,
        "return_pc": hex(uc.reg_read(UC_ARM64_REG_PC)), "dispatches": calls,
        "native_output_hex": actual.hex(), "expected_output_hex": bytes(expected).hex(),
        "all_bytes_match": actual == bytes(expected), "invalid_memory_accesses": bad
    },
    "limits": [
        "The runtime invocation exercises the native class-vtable channel join, while the upstream Blend->worker->accumulator relation is established by original-ELF callsite/vtable checks.",
        "The native weighted block's saved coefficient registers are both fixed at 1.0; the engine helper's generalized scale range is not evidenced as a production input.",
        "This probe does not run a full camera render or prove which external caller invokes the channel join after collapse."
    ]
}
out = HERE.with_suffix(".json")
out.write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({"ok": True, "output": str(out), "join_pixels": 12, "native_call_chain_checks": 11, "invalid_accesses": len(bad)}))
