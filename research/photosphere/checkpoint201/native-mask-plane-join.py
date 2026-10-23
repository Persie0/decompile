#!/usr/bin/env python3
"""Hash-pinned static trace from the mask vector to selected blender planes."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
from elftools.elf.elffile import ELFFile

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
ELF = ROOT / "native" / "liblightcycle.so"
EXPECTED_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"


def main() -> None:
    raw = ELF.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    assert digest == EXPECTED_SHA256, f"unexpected native image: {digest}"

    with ELF.open("rb") as stream:
        elf = ELFFile(stream)
        text = elf.get_section_by_name(".text")
        assert text is not None
        code = text.data()
        base = text["sh_addr"]

    decoder = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    instructions = {item.address: (item.mnemonic, item.op_str)
                    for item in decoder.disasm(code, base)}

    def check(address: int, mnemonic: str, operands: str) -> None:
        found = instructions.get(address)
        expected = (mnemonic, operands)
        assert found == expected, f"{address:#x}: expected {expected}, found {found}"

    # Parent 0x32114c builds a temporary mask vector and hands the same
    # descriptor to selector 1, selector 0, or selector 2 accumulation.
    parent_checks = [
        (0x321380, "mov", "x0, sp"),
        (0x321384, "add", "x1, sp, #0x88"),
        (0x321388, "bl", "#0x32a6a4"),
        (0x32138C, "mov", "x1, sp"),
        (0x321390, "add", "x3, sp, #0x88"),
        (0x321394, "mov", "x0, x19"),
        (0x321398, "mov", "w2, #1"),
        (0x32139C, "bl", "#0x323f2c"),
        (0x321484, "ldp", "x20, x8, [sp, #0x88]"),
        (0x321490, "ldr", "x0, [x20]"),
        (0x321498, "ldr", "x8, [x0]"),
        (0x32149C, "ldr", "x8, [x8, #8]"),
        (0x3214A0, "blr", "x8"),
        (0x32145C, "bl", "#0x32a6a4"),
        (0x321478, "mov", "x0, x19"),
        (0x32147C, "mov", "w2, wzr"),
        (0x321480, "bl", "#0x323f2c"),
        (0x321518, "bl", "#0x32a6a4"),
        (0x321524, "mov", "x0, x19"),
        (0x321528, "mov", "w2, #2"),
        (0x32152C, "bl", "#0x323f2c"),
    ]
    for check_args in parent_checks:
        check(*check_args)

    # 0x323f2c preserves the mask-vector, input context, and selector; its
    # selected plane record is parent + selector*0x88 + 0x50.
    for check_args in [
        (0x323F4C, "mov", "w24, w2"),
        (0x323F5C, "mov", "x26, x0"),
        (0x323F60, "mov", "x23, x3"),
        (0x323F64, "mov", "x29, x1"),
        (0x323F68, "smaddl", "x8, w24, w8, x0"),
        (0x323F6C, "add", "x27, x8, #0x50"),
        (0x32428C, "mov", "x0, x29"),
        (0x324294, "bl", "#0x32a400"),
        (0x324298, "str", "x0, [sp, #0x48]"),
        (0x32429C, "mov", "x0, x27"),
        (0x3242A4, "bl", "#0x32a404"),
        (0x3242A8, "str", "x0, [sp, #0x40]"),
        (0x324DC8, "ldp", "x21, x22, [sp, #0x40]"),
        (0x324E08, "ldr", "x8, [x23]"),
        (0x324E1C, "ldr", "x20, [x8, x28, lsl #3]"),
        (0x324E84, "bl", "#0x3286e0"),
        (0x324E90, "mov", "x0, x22"),
        (0x324E94, "bl", "#0x3286e0"),
        (0x324EC4, "ldr", "x14, [x22, #8]"),
        (0x324EC8, "ldr", "x11, [x21, #8]"),
        (0x324ED0, "ldr", "x15, [x20, #8]"),
        (0x324F80, "ldrb", "w3, [x17]"),
        (0x324F84, "cbz", "w3, #0x324f6c"),
        (0x324F9C, "ldrh", "w4, [x1]"),
        (0x324FE0, "strh", "w3, [x0]"),
    ]:
        check(*check_args)

    # Collapse visits the same three 0x88-spaced records selected above.
    for check_args in [
        (0x3216A4, "mov", "w20, w1"),
        (0x3216B0, "add", "x0, x0, #0x50"),
        (0x3216C0, "bl", "#0x32cb18"),
        (0x3216C8, "bl", "#0x32b348"),
        (0x3216D0, "add", "x0, x19, #0xd8"),
        (0x3216E0, "bl", "#0x32cb18"),
        (0x3216E8, "bl", "#0x32b348"),
        (0x3216F0, "add", "x0, x19, #0x160"),
        (0x321708, "b", "#0x32cb18"),
        (0x321714, "b", "#0x32b348"),
    ]:
        check(*check_args)

    result = {
        "native_sha256": digest,
        "address_space": "ARM64 little-endian ELF virtual addresses",
        "asserted_instruction_count": len(parent_checks) + 35,
        "parent_passes": {
            "selector_1": {"mask_preparation": "0x32a6a4", "accumulator": "0x323f2c"},
            "selector_0": {"mask_preparation": "0x32a6a4", "pre_accumulator": "0x323bc4", "accumulator": "0x323f2c"},
            "selector_2": {"mask_preparation": "0x32a6a4", "accumulator": "0x323f2c"},
            "temporary_mask_vector": "sp+0x88; passed as argument x3 and destroyed after each pass",
        },
        "selected_plane": {
            "formula": "parent + selector*0x88 + 0x50",
            "selected_state_register": "x27",
            "selected_level_view": "0x32a404(x27, level)",
            "source_context_level_view": "0x32a400(x29, level)",
        },
        "mask_gate": {
            "per_level_object": "*(mask_vector.begin + level*8), loaded to x20",
            "pixel_data": "mask object data is accessed through [x20+8]",
            "zero_byte": "0x324f80-0x324f84 branches over this pixel update",
            "enabled_byte": "reads source-context and selected-plane i16 samples and can write the adjusted sample to source-context [x0]",
        },
        "collapse": {
            "entry": "0x32169c",
            "records": ["parent+0x50", "parent+0xd8", "parent+0x160"],
            "stride": "0x88",
            "normal": "0x32b348",
            "special": "0x32cb18",
            "selection": "each record's byte +0xa and collapse selector bit 0",
        },
        "scope": "static instruction/dataflow evidence only; no native image render was executed",
        "limits": [
            "does not identify the semantic channel represented by every plane",
            "does not recover final normalization or byte-for-byte stitched output",
            "does not make this YUV/i16 path interchangeable with the app's RGB renderer",
        ],
    }
    output = HERE.with_suffix(".json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"ok": True, "sha256": digest, "output": str(output),
                      "selected_plane": result["selected_plane"]["formula"],
                      "collapse_records": result["collapse"]["records"]}))


if __name__ == "__main__":
    main()
