#!/usr/bin/env python3
"""Hash-pinned static checks for LightCycle's indexed region-overlap path."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
from elftools.elf.elffile import ELFFile

ROOT = Path(__file__).resolve().parents[2]
ELF = ROOT / "native" / "liblightcycle.so"
SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"


def main() -> None:
    raw = ELF.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == SHA256, f"unexpected ELF hash: {digest}"
    with ELF.open("rb") as stream:
        elf = ELFFile(stream)
        text = elf.get_section_by_name(".text")
        assert text is not None
        code, base = text.data(), text["sh_addr"]

    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    instructions = {i.address: (i.mnemonic, i.op_str) for i in md.disasm(code, base)}

    expected = {
        0x323F68: ("smaddl", "x8, w24, w8, x0"),
        0x323F6C: ("add", "x27, x8, #0x50"),
        0x324004: ("bl", "#0x32a474"),
        0x324014: ("lsr", "x10, x0, #0x20"),
        0x32402C: ("add", "w11, w0, w8"),
        0x324040: ("sub", "w8, w11, #1"),
        0x324048: ("sub", "w8, w10, #1"),
        0x324060: ("bl", "#0x32a474"),
        0x324094: ("sub", "w12, w12, #1"),
        0x324098: ("sub", "w11, w11, #1"),
        0x324164: ("add", "w8, w8, #1"),
        0x324178: ("add", "w9, w9, #1"),
        0x32418C: ("bl", "#0x3286e0"),
        0x32419C: ("bl", "#0x3286e0"),
        0x324260: ("ldrsh", "w0, [x15]"),
        0x32426C: ("add", "w0, w1, w0"),
        0x324270: ("cmp", "w0, w2"),
        0x324278: ("cmp", "w0, w3"),
        0x3247FC: ("cmp", "w9, #7"),
        0x324904: ("ldrb", "w11, [x11, #3]"),
        0x324908: ("cbz", "w11, #0x324b40"),
        0x324924: ("ldursh", "w14, [x14, #-0xc]"),
        0x324928: ("cmn", "w14, #8, lsl #12"),
    }
    for address, want in expected.items():
        got = instructions.get(address)
        assert got == want, f"{address:#x}: expected {want}, got {got}"

    result = {
        "elf_sha256": digest,
        "function": "0x323f2c",
        "asserted_instruction_count": len(expected),
        "indexed_coordinate_accessors": ["0x324004", "0x324060"],
        "inclusive_endpoint_evidence": [
            "per-index coordinate/extent sums store endpoint as sum - 1",
            "clipped dimensions use endpoint - origin + 1",
        ],
        "view_helper_calls": ["0x32418c", "0x32419c"],
        "neighbor_scan_evidence": {
            "minimum_width": 7,
            "byte_gate_offset": 3,
            "halfword_sentinel": -32768,
            "first_sentinel_check": "0x324924-0x324928",
        },
        "execution_scope": "hash-pinned static selected-instruction checks; no parent-object or pixel runtime execution",
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
