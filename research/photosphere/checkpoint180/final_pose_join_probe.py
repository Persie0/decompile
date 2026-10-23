#!/usr/bin/env python3
"""Guarded static probe for the Photo Sphere final-pose/provider joins.

Run only against the pinned, complete stock ELF. The guard is intentional: a
truncated or similarly named library must never be treated as evidence.
Requires capstone and pyelftools.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs
from elftools.elf.elffile import ELFFile


EXPECTED_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
EXPECTED_SIZE = 4_286_776
ELF_PATH = next((p for p in Path(__file__).resolve().parents if (p / "research").is_dir() and (p / "tools").is_dir()), Path.cwd()) / "research/native/liblightcycle.so"

# Bounded call-chain neighborhoods from the previous checkpoint. New ranges
# should be added only after a caller or relocation identifies them.
RANGES = [
    (0x11B500, 0x11BA20),  # SessionImpl finalizer and provider collection
    (0x11C4E0, 0x11CC30),  # estimator construction / rosette ownership
    (0x11D570, 0x11D7D8),  # AddImage pose append into both estimator rosettes
    (0x11EEC0, 0x11F120),  # estimator virtual getter vicinity
    (0x119760, 0x119C00),  # renderer queue worker and pair packaging
    (0x11A0E0, 0x11A1C0),  # SessionRendererImpl receiver
    (0x343D00, 0x343E20),  # StandardRosette construction/copy helpers
    (0x343E20, 0x344060),  # StandardRosette image/provider operations
    (0x3450DC, 0x345214),  # StandardRosette append implementation
    (0x344800, 0x3449C0),  # StandardRosette indexed pointer accessor vicinity
]


def main() -> int:
    data = ELF_PATH.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if len(data) != EXPECTED_SIZE or digest != EXPECTED_SHA256:
        print(
            f"REFUSING non-pinned ELF: {ELF_PATH}\n"
            f"  actual size={len(data)} sha256={digest}\n"
            f"  expected size={EXPECTED_SIZE} sha256={EXPECTED_SHA256}",
            file=sys.stderr,
        )
        return 2

    decoder = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    with ELF_PATH.open("rb") as stream:
        elf = ELFFile(stream)
        exec_segments = [
            segment
            for segment in elf.iter_segments()
            if segment["p_type"] == "PT_LOAD" and segment["p_flags"] & 1
        ]
        print(f"ELF={ELF_PATH} size={len(data)} sha256={digest}")
        for start, end in RANGES:
            segment = next(
                (s for s in exec_segments if s["p_vaddr"] <= start < s["p_vaddr"] + s["p_filesz"]),
                None,
            )
            if segment is None or end > segment["p_vaddr"] + segment["p_filesz"]:
                raise RuntimeError(f"range {start:#x}..{end:#x} is not file-backed executable data")
            offset = segment["p_offset"] + start - segment["p_vaddr"]
            code = data[offset : offset + end - start]
            print(f"\n=== {start:#x}..{end:#x} ===")
            for insn in decoder.disasm(code, start):
                print(f"{insn.address:08x}: {insn.mnemonic:8s} {insn.op_str}")

        print("\n=== relocations near StandardRosette vtable 0x40dc10 ===")
        found = False
        for section in elf.iter_sections():
            if section["sh_type"] not in ("SHT_REL", "SHT_RELA"):
                continue
            for rel in section.iter_relocations():
                target = rel["r_offset"]
                if 0x40DBF0 <= target <= 0x40DCC0:
                    found = True
                    addend = rel.entry.get("r_addend")
                    print(f"{target:#010x} type={rel['r_info_type']} addend={addend!r}")
        if not found:
            print("(no relocations in requested range)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
