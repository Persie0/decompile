#!/usr/bin/env python3
"""Reproduce bounded ARM64 disassembly for checkpoint 180 mask/dispatch joins."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import struct

from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs


EXPECTED_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
# ELF runtime/code addresses in notes use Ghidra's +0x100000 image base.
GHIDRA_TO_ELF = 0x100000

FUNCTIONS = {
    "mask gate and feather": (0x42A6A4, 0x42AC0C),
    "3x3 boundary record producer": (0x49B77C, 0x49B900),
    "mask provider A": (0x43262C, 0x4326A8),
    "mask provider B": (0x43317C, 0x4331D0),
    "optimal seam mask provider": (0x434F20, 0x434FB8),
    "unit RLE expansion": (0x437378, 0x4373E0),
    "crop/dilate RLE expansion": (0x437498, 0x4376B4),
    "recursive collapse mode switch": (0x42169C, 0x421718),
    "candidate per-channel collapse caller": (0x421C80, 0x421E24),
    "derived blender render entry": (0x4208C0, 0x420998),
    "derived per-channel collapse dispatch": (0x428EC0, 0x429014),
    "factory threshold setup": (0x41C758, 0x41C7A0),
    "factory constructor call": (0x41CAA0, 0x41CB10),
    "stitcher object constructor": (0x41CC5C, 0x41CD78),
    "stitcher blend call path A": (0x41D330, 0x41D394),
    "stitcher blend call path B": (0x41DC68, 0x41DCD4),
    "blend object constructor": (0x41F140, 0x41F308),
    "renderer mask handoff": (0x41EC48, 0x41ECF0),
    "renderer context mode getter": (0x2100EC, 0x210100),
    "renderer context wrapper construction": (0x43F3E0, 0x43F45C),
    "renderer factory mode-2 context path": (0x41C6EC, 0x41C748),
    "renderer factory ordinary context path": (0x41CAAC, 0x41CB0C),
    "Photo Sphere context lane writes": (0x218934, 0x2189B0),
    "SessionRendererImpl factory call": (0x21A0E8, 0x21A188),
    "session worker renderer call": (0x219B08, 0x219B38),
    "projection factory mode switch": (0x2189D8, 0x218AB8),
    "FinishCapture projection-mode handoff": (0x1EE3F4, 0x1EE4BC),
    "Photo Sphere reset capture-mode zero call": (0x1EDC44, 0x1EDC64),
    "shared reset helper consumes mode zero": (0x1ED8C4, 0x1ED928),
    "projection getter mode 0/1/5": (0x27D648, 0x27D650),
    "projection getter mode 3/4": (0x41B400, 0x41B408),
}


def read_relative_relocations(path: Path) -> dict[int, int]:
    """Read ELF64 RELA relative relocations without needing a third-party ELF lib."""
    data = path.read_bytes()
    if data[:4] != b"\x7fELF" or data[4] != 2 or data[5] != 1:
        raise ValueError("expected little-endian ELF64")
    shoff = struct.unpack_from("<Q", data, 40)[0]
    shentsize, shnum = struct.unpack_from("<HH", data, 58)
    sections = [struct.unpack_from("<IIQQQQIIQQ", data, shoff + i * shentsize)
                for i in range(shnum)]
    out: dict[int, int] = {}
    for section in sections:
        _name, section_type, _flags, _addr, offset, size, _link, _info, _align, entsize = section
        if section_type != 4 or not entsize:  # SHT_RELA
            continue
        for at in range(offset, offset + size, entsize):
            where, info, addend = struct.unpack_from("<QQq", data, at)
            if info & 0xFFFFFFFF == 0x403:  # R_AARCH64_RELATIVE
                out[where] = addend & 0xFFFFFFFFFFFFFFFF
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("elf", nargs="?", type=Path,
                        default=Path("research/native/liblightcycle.so"))
    args = parser.parse_args()
    data = args.elf.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(f"ELF pin mismatch: got {digest}, expected {EXPECTED_SHA256}")

    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    md.detail = True
    print(f"ELF sha256={digest} bytes={len(data)}")
    for label, (ghidra_start, ghidra_end) in FUNCTIONS.items():
        start, end = ghidra_start - GHIDRA_TO_ELF, ghidra_end - GHIDRA_TO_ELF
        print(f"\n[{label}] Ghidra 0x{ghidra_start:08x}..0x{ghidra_end:08x}")
        for insn in md.disasm(data[start:end], start):
            print(f"  {insn.address + GHIDRA_TO_ELF:08x}: {insn.mnemonic:8s} {insn.op_str}")

    relocs = read_relative_relocations(args.elf)
    slots = [
        0x40D020, 0x40D050, 0x40D0D8, 0x40D108,
        0x40D410, 0x40CE00, 0x40D588, 0x40D4C8,
        0x40D620, 0x40D718, 0x40D788, 0x40DAB8,
    ]
    print("\n[vtable relocation targets]")
    for slot in slots:
        target = relocs.get(slot)
        print(f"  slot 0x{slot:08x} -> " +
              (f"ELF 0x{target:08x} / Ghidra 0x{target + GHIDRA_TO_ELF:08x}"
               if target is not None else "<no RELATIVE relocation>"))


if __name__ == "__main__":
    main()
