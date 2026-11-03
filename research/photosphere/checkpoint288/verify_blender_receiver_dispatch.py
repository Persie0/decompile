#!/usr/bin/env python3
"""Checkpoint288: join original ARM64 blender callsites to native vtable evidence.

A no-ELF run rechecks two separately archived *earlier* original-evidence
fixtures. Passing it is NOT a fresh native execution. Supply --original-so
to verify the original instructions and ELF relocations again.
"""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
EXPECTED_SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"


def assert_call(trace, function, pc, target):
    entries = trace["functions"][function]["calls"]
    assert any(c["at"] == pc and c["target"] == target
               for c in entries), (function, pc, target)


def verify_archived_evidence(fixture, trace):
    assert fixture["original_elf_sha256"] == EXPECTED_SHA
    assert trace["elf_sha256"] == EXPECTED_SHA
    assert trace["vtable"] == fixture["source_native_blender_vptr"] == "0x40cff8"
    assert trace["dispatch"]["0x70"] == fixture["source_native_blender_slot_0x70"] == "0x321c74"
    assert trace["channel_table_offsets"] == fixture["source_native_channel_offsets"] == [0, 1, 1]

    # Native blender output/worker methods call these real internal helpers.
    assert trace["dispatch"]["0x50"] == "0x32114c"
    assert trace["dispatch"]["0x28"] == "0x3208c0"
    assert_call(trace, "0x328ec0", "0x328ef0", "#0x322208")
    assert_call(trace, "0x32114c", "0x32146c", "#0x323bc4")
    assert_call(trace, "0x322208", "0x322284", "x8")
    assert_call(trace, "0x323bc4", "0x323bfc", "x8")

    # These are pinned, independently archived original ARM64 bytes as decoded
    # by checkpoint285, not deductions from a shared +0x70 offset.
    code = fixture["arm64_original_instructions"]
    for pc, instruction in {
        "0x322240": "str x0, [sp, #0x48]",
        "0x322250": "cmp x23, #3",
        "0x322258": "ldr x19, [sp, #0x48]",
        "0x322278": "mov x0, x19",
        "0x32227c": "mov w1, w23",
        "0x322280": "ldr x8, [x8, #0x70]",
        "0x322284": "blr x8",
        "0x323be4": "ldr x8, [x0]",
        "0x323bec": "mov w1, w2",
        "0x323bf4": "mov x24, x0",
        "0x323bf8": "ldr x8, [x8, #0x70]",
        "0x323bfc": "blr x8",
    }.items():
        assert code[pc] == instruction, (pc, code[pc])
    assert fixture["estimator_vptr"] == "0x3fdca0"
    assert fixture["estimator_slot_0x70"] == "0x11ef24"


def verify_pinned_original_elf(path, fixture):
    # Imported only for original ELF mode; fixture join has no third-party deps.
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    from elftools.elf.elffile import ELFFile

    raw = path.read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    assert actual == EXPECTED_SHA, (actual, EXPECTED_SHA)
    disasm = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    for address, expected in fixture["arm64_original_instructions"].items():
        pc = int(address, 16)
        found = list(disasm.disasm(raw[pc:pc + 4], pc))
        assert len(found) == 1, address
        actual_text = found[0].mnemonic + " " + found[0].op_str
        assert actual_text == expected, (address, actual_text, expected)

    # Vtable entries must be resolved from actual R_AARCH64_RELATIVE records,
    # not treated as pointer bytes from the unrelocated shared object.
    relocs = {}
    with path.open("rb") as source:
        elf = ELFFile(source)
        for section in elf.iter_sections():
            if section["sh_type"] != "SHT_RELA":
                continue
            for item in section.iter_relocations():
                if item["r_info_type"] == 1027:  # R_AARCH64_RELATIVE
                    relocs[int(item["r_offset"])] = int(item["r_addend"])
    assert relocs[0x40CFF8 + 0x70] == 0x321C74
    assert relocs[0x3FDCA0 + 0x70] == 0x11EF24
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--original-so", type=Path,
                        help="Optional original pinned ELF; requires capstone and pyelftools")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    fixture = json.loads((HERE / "original-blender-receiver-compact.json").read_text())
    trace = json.loads((ROOT / fixture["original_blender_native_trace"]).read_text())
    verify_archived_evidence(fixture, trace)
    original_checked = (verify_pinned_original_elf(args.original_so, fixture)
                        if args.original_so else False)
    result = {
        "checkpoint": 288,
        "archived_original_arm64_and_native_trace_join_verified": True,
        "fresh_original_elf_checked": original_checked,
        "original_blender_vptr": "0x40cff8",
        "blender_plus_0x70_target": "0x321c74",
        "original_estimator_vptr": "0x3fdca0",
        "estimator_plus_0x70_target": "0x11ef24",
        "source_backed_blender_candidate_calls": ["0x322280", "0x323bf8"],
        "normal_blender_path_calls_component_eligibility": False,
        "remaining_integer_shape_candidate": "0xf1ebc",
        "proven_original_estimator_eligibility_caller": False,
    }
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print("CHECKPOINT288_BLENDER_VPTR_CANDIDATES_PASSED", json.dumps(result))


if __name__ == "__main__":
    main()
