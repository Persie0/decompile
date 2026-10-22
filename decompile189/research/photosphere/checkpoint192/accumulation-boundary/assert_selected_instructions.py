#!/usr/bin/env python3
"""Assert only selected merge and boundary-consumer instructions in the pinned ELF."""
import hashlib
from pathlib import Path
from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs
from elftools.elf.elffile import ELFFile

HERE = Path(__file__).resolve()
ELF = HERE.parents[3] / "native/liblightcycle.so"
EXPECTED = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
raw = ELF.read_bytes()
assert hashlib.sha256(raw).hexdigest() == EXPECTED
with ELF.open("rb") as f:
    segments = [s for s in ELFFile(f).iter_segments() if s["p_type"] == "PT_LOAD"]
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
def ins(address):
    seg = next(s for s in segments if s["p_vaddr"] <= address < s["p_vaddr"] + s["p_filesz"])
    off = seg["p_offset"] + address - seg["p_vaddr"]
    return next(md.disasm(raw[off:off + 4], address))
expected = {
    0x32139c: ("bl", "#0x323f2c"),
    0x32146c: ("bl", "#0x323bc4"),
    0x321480: ("bl", "#0x323f2c"),
    0x323be8: ("mov", "x20, x1"),
    0x323ca8: ("ldr", "x19, [x20, #0x70]"),
    0x323e3c: ("cbz", "x10, #0x323e58"),
    0x323e50: ("str", "w8, [x17, #8]"),
    0x323d50: ("add", "x11, x9, x24"),
    0x323d5c: ("ccmp", "w26, w11, #4, ge"),
    0x323d58: ("add", "x10, x9, x22"),
    0x323d60: ("lsr", "x9, x10, #0x20"),
    0x323d64: ("bfxil", "x10, x11, #0, #0x20"),
    0x323e40: ("madd", "x8, x19, x27, x8"),
    0x323e4c: ("add", "w8, w9, w8"),
    0x324260: ("ldrsh", "w0, [x15]"),
    0x324264: ("cbz", "w0, #0x324250"),
    0x324268: ("ldrsh", "w1, [x16]"),
    0x32426c: ("add", "w0, w1, w0"),
    0x324280: ("strh", "w0, [x16]"),
    0x324440: ("ldrsb", "w17, [x15, x16]"),
    0x324444: ("cbz", "w17, #0x324434"),
    0x32444c: ("add", "w13, w13, w17"),
    0x324460: ("strb", "w13, [x14, x16]"),
    0x324f80: ("ldrb", "w3, [x17]"),
    0x324fc8: ("fcvtzs", "w4, s0"),
}
for address, pair in expected.items():
    got = ins(address)
    assert (got.mnemonic, got.op_str) == pair, (hex(address), got.mnemonic, got.op_str, pair)
print(f"PASS: {len(expected)} selected assertions; ELF sha256 {EXPECTED}")
