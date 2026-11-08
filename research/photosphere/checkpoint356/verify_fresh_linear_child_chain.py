#!/usr/bin/env python3
"""Checkpoint356: source-original fresh-session LinearCamera child identity.

This reconciles the source-proven checkpoint217/226 *fresh* camera
lineage with checkpoint355's real AddImage caller and checkpoint353's
provider append.  It verifies original instructions and RELATIVE
relocations; it does NOT execute the full C++ AddImage, provider clone,
or solver, and must not be used to infer restored/corrected camera types.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection

SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
CAMERA_VPTR = 0x40D540
SLOTS = {0x10: 0x3315F8, 0x28: 0x330EB4, 0x30: 0x330EBC, 0x70: 0x3317BC}
PINS = {
    # Init creates a 1600 x 1200 camera; builder owns that camera at +0x10.
    0x10F018: ("mov", "w1, #0x640"),
    0x10F01C: ("mov", "w2, #0x4b0"),
    0x10F024: ("bl", "#0x331344"),
    0x10F028: ("str", "x22, [x21, #0x10]"),
    # Manager clones the initial camera; first clone is factory argument X4.
    0x10F118: ("ldr", "x0, [x0, #0x10]"),
    0x10F13C: ("ldr", "x8, [x8, #0x10]"),
    0x10F140: ("blr", "x8"),
    0x10F200: ("mov", "x5, x0"),
    0x10F218: ("mov", "x4, x26"),
    0x10F224: ("bl", "#0x10f310"),
    # Factory saves X4 in X23, stores it as owner+0x10 and clones it again.
    0x10F344: ("mov", "x23, x4"),
    0x10F37C: ("str", "x23, [x19, #0x10]"),
    0x10F388: ("ldr", "x0, [x19, #0x10]"),
    0x10F39C: ("ldr", "x8, [x0]"),
    0x10F3A0: ("ldr", "x8, [x8, #0x10]"),
    0x10F3A4: ("blr", "x8"),
    0x10F3A8: ("mov", "x22, x0"),
    0x10F3C4: ("mov", "x3, x22"),
    0x10F3CC: ("bl", "#0x11a204"),
    # Session wrapper stores the second clone, passes it into AddImage.
    0x11A228: ("mov", "x24, x3"),
    0x11A298: ("str", "x24, [x0, #0x58]"),
    0x11BEE0: ("ldr", "x3, [x20, #0x58]"),
    0x11BEF4: ("blr", "x8"),
    # AddImage clones X3 into X28, then passes that to the provider.
    0x11D794: ("ldr", "x0, [x20, #0x70]"),
    0x11D798: ("mov", "x1, x28"),
    0x11D79C: ("mov", "x2, x25"),
    0x11D7A8: ("blr", "x8"),
    # Original provider+0x60 uses child-source virtual +0x10.
    0x345108: ("blr", "x8"),
    # Original provider getter selects the child pointer from its vector.
    0x3448F4: ("ldr", "x0, [x8, x0, lsl #3]"),
}

def va_bytes(elf: ELFFile, raw: bytes, pc: int, count: int = 4) -> bytes:
    for seg in elf.iter_segments():
        if seg["p_type"] != "PT_LOAD":
            continue
        start = int(seg["p_vaddr"])
        if start <= pc and pc + count <= start + int(seg["p_filesz"]):
            offset = int(seg["p_offset"]) + pc - start
            return raw[offset:offset + count]
    raise AssertionError(f"unmapped source-original VA {pc:#x}")

def relocations(elf: ELFFile, addresses: set[int]) -> dict[int, int]:
    found: dict[int, int] = {}
    for section in elf.iter_sections():
        if not isinstance(section, RelocationSection):
            continue
        for r in section.iter_relocations():
            offset = int(r["r_offset"])
            if offset not in addresses:
                continue
            assert offset not in found, f"duplicate relocation at {offset:#x}"
            assert r.is_RELA() and int(r["r_info_type"]) == 1027, (
                f"not AARCH64 RELATIVE at {offset:#x}"
            )
            found[offset] = int(r["r_addend"])
    return found

def inspect(path: Path) -> dict:
    raw = path.read_bytes()
    actual_sha = hashlib.sha256(raw).hexdigest()
    assert actual_sha == SHA256, f"wrong original ELF SHA256: {actual_sha}"
    decoder = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        assert elf["e_machine"] == "EM_AARCH64", "not original ARM64 ELF"
        matched = []
        for pc, (mnemonic, operands) in sorted(PINS.items()):
            actual = list(decoder.disasm(va_bytes(elf, raw, pc), pc))
            assert len(actual) == 1, f"missing original opcode at {pc:#x}"
            ins = actual[0]
            assert (ins.mnemonic, ins.op_str) == (mnemonic, operands), (
                hex(pc), (mnemonic, operands), (ins.mnemonic, ins.op_str)
            )
            matched.append({"pc": hex(pc), "mnemonic": mnemonic, "operands": operands})
        targets = relocations(elf, {CAMERA_VPTR + offset for offset in SLOTS})
        assert len(targets) == len(SLOTS), (targets, SLOTS)
        for offset, expected in SLOTS.items():
            assert targets[CAMERA_VPTR + offset] == expected, (
                hex(CAMERA_VPTR + offset), hex(targets[CAMERA_VPTR + offset]),
                hex(expected)
            )
    return {
        "checkpoint": 356,
        "source_original_elf_sha256": SHA256,
        "source_original_verified_opcode_count": len(matched),
        "source_original_verified_relocation_count": len(SLOTS),
        "source_original_opcode_pins": matched,
        "source_original_fresh_linear_camera_vptr": hex(CAMERA_VPTR),
        "source_original_camera_slots": {
            f"+{offset:#x}": {"entry": hex(CAMERA_VPTR + offset), "target": hex(target)}
            for offset, target in SLOTS.items()
        },
        "source_original_fresh_session_model_source_provenance": [
            "Init constructor 0x331344 creates 1600x1200 LinearCamera",
            "first virtual clone 0x10f140 yields factory X4",
            "factory stores X4 at +0x10; second clone 0x10f3a4 yields X22",
            "session wrapper stores X22-derived X3 at +0x58",
            "wrapper supplies session+0x58 as AddImage X3",
            "AddImage clones X3 to X28; provider clones X28 into child vector",
            "on this fresh LinearCamera lineage child+0x30 is center (cx,cy)",
            "on this fresh LinearCamera lineage child+0x28 is focal (fx,fy)",
        ],
        "source_original_solver_child_center_virtual_slot": "+0x30",
        "source_original_solver_child_center_target": "0x330ebc",
        "source_original_solver_child_focal_virtual_slot": "+0x28",
        "source_original_solver_child_focal_target": "0x330eb4",
        "source_original_clone_null_correction_only": True,
        "source_original_real_full_addimage_executed_in_this_probe": False,
        "source_original_real_child_callback_executed_in_this_probe": False,
        "source_original_solver_full_body_executed_in_this_probe": False,
        "source_original_other_camera_types_supported": False,
        "source_original_restored_or_corrected_sessions_supported": False,
        "source_original_pixel_parity_proven": False,
    }

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("original_elf", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = inspect(args.original_elf)
    output = json.dumps(result, sort_keys=True, indent=2) + "\n"
    if args.output:
        args.output.write_text(output)
    else:
        print(output, end="")
    print(
        f"CHECKPOINT356_SOURCE_ORIGINAL_FRESH_LINEAR_PROVENANCE_PASS "
        f"{result['source_original_verified_opcode_count']} "
        f"{result['source_original_verified_relocation_count']}"
    )

if __name__ == "__main__":
    main()
