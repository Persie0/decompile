#!/usr/bin/env python3
"""Disassemble narrow, raw-address ranges from the pinned Photo Sphere ELF."""
from pathlib import Path
import sys

sys.path.insert(0, "/tmp/gcam206-python")
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
from elftools.elf.elffile import ELFFile

ELF = Path(__file__).resolve().parents[2] / "native" / "liblightcycle.so"
RANGES = ((0x333a90, 0x333c50), (0x333f3c, 0x334150))

with ELF.open("rb") as source:
    text = ELFFile(source).get_section_by_name(".text")
    base = text["sh_addr"]
    data = text.data()

md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
for start, stop in RANGES:
    print(f"\n== raw ELF 0x{start:08x}..0x{stop:08x} ==")
    for insn in md.disasm(data[start - base:stop - base], start):
        print(f"{insn.address:08x}: {insn.mnemonic:8} {insn.op_str}")
