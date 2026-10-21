#!/usr/bin/env python3
"""Hash-pinned disassembly probe for the JPEG/camera identity join.

This is a static probe only. It refuses any library except the complete ELF
examined for checkpoint 181. Requires capstone and pyelftools.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs
from elftools.elf.elffile import ELFFile

EXPECTED_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
EXPECTED_SIZE = 4_286_776
ROOT = next((p for p in Path(__file__).resolve().parents if (p / "research").is_dir()), Path.cwd())
ELF_PATH = ROOT / "research/native/liblightcycle.so"
RANGES = [
    (0x0F29FC, 0x0F2A54),  # calibration context camera clone assignment
    (0x0F2FAC, 0x0F3000),  # calibration FOV getter / threshold prelude
    (0x0F1E64, 0x0F1F00),  # JPEG decode, per-image return, dimension/setup calls
    (0x11B918, 0x11B968),  # SessionImpl provider-entry path and dimension call
    (0x331118, 0x331244),  # linear camera constructor / initialized fields
    (0x331344, 0x331368),  # stored vptr in explicit linear-camera initializer
    (0x3315F8, 0x33168C),  # generic camera clone wrapper and input field reads
    (0x331690, 0x331764),  # width scaler
    (0x3317BC, 0x3318A8),  # width/height resize method
]


def main() -> int:
    data = ELF_PATH.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if len(data) != EXPECTED_SIZE or digest != EXPECTED_SHA256:
        print(f"REFUSING non-pinned ELF: size={len(data)} sha256={digest}", file=sys.stderr)
        return 2
    decoder = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    with ELF_PATH.open("rb") as stream:
        elf = ELFFile(stream)
        segments = [s for s in elf.iter_segments() if s["p_type"] == "PT_LOAD" and s["p_flags"] & 1]
        print(f"ELF={ELF_PATH} size={len(data)} sha256={digest}")
        for start, end in RANGES:
            seg = next(s for s in segments if s["p_vaddr"] <= start < s["p_vaddr"] + s["p_filesz"])
            if end > seg["p_vaddr"] + seg["p_filesz"]:
                raise RuntimeError(f"range {start:#x}..{end:#x} is not file-backed executable data")
            off = seg["p_offset"] + start - seg["p_vaddr"]
            print(f"\n=== {start:#x}..{end:#x} ===")
            for insn in decoder.disasm(data[off : off + end - start], start):
                print(f"{insn.address:08x}: {insn.mnemonic:8s} {insn.op_str}")
        print("\n=== camera vtable relocations ===")
        for section in elf.iter_sections():
            if section["sh_type"] not in ("SHT_REL", "SHT_RELA"):
                continue
            for rel in section.iter_relocations():
                target = rel["r_offset"]
                if 0x40D530 <= target <= 0x40D5C8:
                    print(f"{target:#010x} addend={rel.entry.get('r_addend')!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
