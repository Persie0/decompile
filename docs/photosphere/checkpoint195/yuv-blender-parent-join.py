#!/usr/bin/env python3
"""Hash-pinned assertions for the native YUV multiband blender call path."""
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
    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    with ELF.open("rb") as f:
        elf = ELFFile(f)
        text = elf.get_section_by_name(".text")
        assert text is not None
        code, base = text.data(), text["sh_addr"]
        relocations = {}
        rela = elf.get_section_by_name(".rela.dyn")
        assert rela is not None
        for rel in rela.iter_relocations():
            relocations[rel.entry["r_offset"]] = rel.entry.get("r_addend", 0)

    insns = {i.address: (i.mnemonic, i.op_str) for i in md.disasm(code, base)}

    def check(address: int, mnemonic: str, operands: str) -> None:
        got = insns.get(address)
        want = (mnemonic, operands)
        assert got == want, f"{address:#x}: expected {want}, got {got}"

    # The vtable address point is 0x40cff8. These entries resolve the blend,
    # the per-region YUV accumulation method, collapse, and planar interleave.
    vtable = {
        "address_point": 0x40CFF8,
        "blend_offset_20": relocations.get(0x40D018),
        "parent_offset_50": relocations.get(0x40D048),
        "collapse_offset_58": relocations.get(0x40D050),
        "interleave_offset_60": relocations.get(0x40D058),
    }
    assert vtable == {
        "address_point": 0x40CFF8,
        "blend_offset_20": 0x320058,
        "parent_offset_50": 0x32114C,
        "collapse_offset_58": 0x32169C,
        "interleave_offset_60": 0x321718,
    }, vtable

    # Blend calls the same object's +0x50 method with the source index,
    # provider/source pointers, and two stack-backed region descriptors.
    for address, mnemonic, operands in [
        (0x320328, "add", "x4, sp, #0xf0"),
        (0x32032C, "add", "x5, sp, #0x110"),
        (0x320330, "mov", "x0, x19"),
        (0x320334, "mov", "w1, w22"),
        (0x320338, "mov", "x2, x23"),
        (0x320340, "mov", "x3, x21"),
        (0x32033C, "ldr", "x8, [x8, #0x50]"),
        (0x320344, "blr", "x8"),
        (0x32118C, "bl", "#0x323310"),
        (0x3211A4, "bl", "#0x31fb10"),
        (0x321204, "bl", "#0x3a7d28"),
        (0x321388, "bl", "#0x32a6a4"),
        (0x32139C, "bl", "#0x323f2c"),
        (0x3213A4, "bl", "#0x32a24c"),
        (0x321420, "bl", "#0x3297ec"),
        (0x32144C, "bl", "#0x32a4fc"),
        (0x32145C, "bl", "#0x32a6a4"),
        (0x32146C, "bl", "#0x323bc4"),
        (0x321480, "bl", "#0x323f2c"),
        (0x3214EC, "bl", "#0x3297ec"),
        (0x321518, "bl", "#0x32a6a4"),
        (0x32152C, "bl", "#0x323f2c"),
        (0x3216C0, "bl", "#0x32cb18"),
        (0x3216C8, "bl", "#0x32b348"),
        (0x3216E0, "bl", "#0x32cb18"),
        (0x3216E8, "bl", "#0x32b348"),
        (0x321708, "b", "#0x32cb18"),
        (0x321714, "b", "#0x32b348"),
        (0x3217D4, "ldrb", "w13, [x11, x15]"),
        (0x3217DC, "strb", "w13, [x10]"),
        (0x3217E0, "ldrb", "w13, [x12, x15]"),
        (0x3217E4, "strb", "w13, [x10, #1]"),
        (0x3217E8, "ldrb", "w13, [x14, x15]"),
        (0x3217EC, "strb", "w13, [x10, #2]"),
        (0x3217F0, "add", "x10, x10, #3"),
    ]:
        check(address, mnemonic, operands)

    # Ensure the cited +0x50 call site follows the vtable load, not a direct BL.
    assert insns[0x320344] == ("blr", "x8")
    expected = {
        "elf_sha256": digest,
        "vtable": {k: hex(v) if isinstance(v, int) else v for k, v in vtable.items()},
        "asserted_instruction_count": 34,
        "parent_path": [
            "Blend virtual +0x50 -> 0x32114c",
            "region/crop validation -> 0x323310",
            "input crop/view setup -> 0x31fb10",
            "plane preparation -> 0x3a7d28",
            "source pyramid -> 0x3297ec",
            "mask -> 0x32a6a4",
            "weighted/additive accumulation -> 0x323bc4 / 0x323f2c",
            "three-plane normal/special collapse -> 0x32169c -> 0x32b348 / 0x32cb18",
            "three-byte planar interleave -> 0x321718",
        ],
        "execution_scope": "static selected-instruction and relocation assertions; no runtime object/image execution",
    }
    print(json.dumps(expected, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
