#!/usr/bin/env python3
"""Assert the pinned ELF's YUV multiband finalize dispatch and byte conversion."""
from __future__ import annotations
import hashlib
from pathlib import Path
from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs
from elftools.elf.elffile import ELFFile

HERE = Path(__file__).resolve()
ELF_PATH = HERE.parents[3] / "native" / "liblightcycle.so"
EXPECTED = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
raw = ELF_PATH.read_bytes()
assert hashlib.sha256(raw).hexdigest() == EXPECTED
with ELF_PATH.open("rb") as f:
    elf = ELFFile(f)
    loads = [s for s in elf.iter_segments() if s["p_type"] == "PT_LOAD"]
    relocs = {r.entry["r_offset"]: r.entry["r_addend"] for sec in elf.iter_sections()
              if sec["sh_type"] == "SHT_RELA" for r in sec.iter_relocations()}

def insns(start: int, size: int):
    seg = next(s for s in loads if s["p_vaddr"] <= start and start + size <= s["p_vaddr"] + s["p_filesz"])
    off = seg["p_offset"] + start - seg["p_vaddr"]
    return {i.address: (i.mnemonic, i.op_str) for i in Cs(CS_ARCH_ARM64, CS_MODE_ARM).disasm(raw[off:off+size], start)}

def check(d, pc, mnemonic, operands):
    assert d[pc] == (mnemonic, operands), (hex(pc), d.get(pc))

finalize = insns(0x32169c, 0x80)
conv = insns(0x32b438, 0x1d8)
normal = insns(0x32b348, 0x100)
special = insns(0x32cb18, 0x180)
finalize_caller = insns(0x321c80, 0x180)
high_loop = insns(0x31e8ac, 0x760)

# The multiband class vtable exposes finalize at slot +0x58.
assert relocs[0x40cff8 + 0x58] == 0x32169c
# Finalize calls the same collapse path independently for three component states.
for pc, pair in [(0x3216ac, ("ldrb", "w8, [x0, #0xa]")),
                 (0x3216b8, ("tbz", "w20, #0, #0x3216c8")),
                 (0x3216bc, ("ldr", "w1, [x19, #0x14]")),
                 (0x3216c0, ("bl", "#0x32cb18")),
                 (0x3216c8, ("bl", "#0x32b348")),
                 (0x3216d0, ("add", "x0, x19, #0xd8")),
                 (0x3216f0, ("add", "x0, x19, #0x160"))]:
    check(finalize, pc, *pair)
assert finalize[0x3216b0] == ("add", "x0, x0, #0x50")
assert finalize[0x3216d8] == ("tbz", "w20, #0, #0x3216e8")
assert finalize[0x3216dc] == ("ldr", "w1, [x19, #0x14]")
assert finalize[0x3216e0] == ("bl", "#0x32cb18")
assert finalize[0x3216e8] == ("bl", "#0x32b348")
assert finalize[0x3216f8] == ("tbz", "w20, #0, #0x32170c")
assert finalize[0x3216fc] == ("ldr", "w1, [x19, #0x14]")
assert finalize[0x321700] == ("ldp", "x20, x19, [sp, #0x10]")
assert finalize[0x321708] == ("b", "#0x32cb18")
assert finalize[0x321714] == ("b", "#0x32b348")
# 0x321c80 is a concrete caller of the finalizer. It obtains a policy bit from
# arg1's virtual +0x60 result, then that result's +0x48 method, masks bit0,
# and passes it in w1 to receiver-vtable slot +0x58. The helper returns before
# the subsequent receiver+0x68 and arg2+0x10 output-side calls.
assert relocs[0x40d0d8] == 0x321c80
assert finalize_caller[0x321d10] == ("ldr", "x8, [x22]")
assert finalize_caller[0x321d18] == ("ldr", "x8, [x8, #0x60]")
assert finalize_caller[0x321d1c] == ("blr", "x8")
assert finalize_caller[0x321d24] == ("ldr", "x8, [x8, #0x48]")
assert finalize_caller[0x321d28] == ("blr", "x8")
assert finalize_caller[0x321d30] == ("and", "w1, w0, #1")
assert finalize_caller[0x321d38] == ("ldr", "x8, [x8, #0x58]")
assert finalize_caller[0x321d3c] == ("blr", "x8")
assert finalize_caller[0x321d88] == ("ldr", "x8, [x8, #0x68]")
assert finalize_caller[0x321d8c] == ("blr", "x8")
assert finalize_caller[0x321d9c] == ("ldr", "x8, [x8, #0x10]")
assert finalize_caller[0x321da0] == ("blr", "x8")
assert not any(m == "bl" and op == "#0x32169c" for m, op in high_loop.values())
# Both paths call the same residual-to-byte reconstructor exactly once.
assert normal[0x32b3c0] == ("ldr", "x2, [x19, #8]")
assert normal[0x32b3cc] == ("bl", "#0x32b438")
assert special[0x32cbbc] == ("ldr", "x2, [x19, #8]")
assert special[0x32cbc8] == ("bl", "#0x32b438")
# Conversion: i16 residual inputs; Q15 mix constants; signed base byte; final u8 saturation.
assert conv[0x32b52c] == ("ldrsh", "w15, [x13, x14]")
assert conv[0x32b534] == ("ldrsh", "w12, [x12, x14]")
assert conv[0x32b510] == ("mov", "w9, #0x7333")
assert conv[0x32b514] == ("mov", "w10, #0xccd")
assert conv[0x32b54c] == ("ldrsb", "w14, [x13, x8]")
assert conv[0x32b560] == ("cmp", "w12, #0xff")
assert conv[0x32b568] == ("bic", "w12, w12, w12, asr #31")
assert conv[0x32b56c] == ("strb", "w12, [x13, x8]")
# Alternate two-sample/chroma branch combines two signed-i16 samples at 1/2 weight.
assert conv[0x32b5f0] == ("lsl", "w13, w13, #0xf")
assert conv[0x32b600] == ("add", "w13, w14, w13, asr #7")

print("normalization assertions passed; pinned ELF", EXPECTED)
