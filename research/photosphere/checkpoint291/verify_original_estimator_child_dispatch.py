#!/usr/bin/env python3
"""Checkpoint291: verify original ARM64 estimator-child and two nonvirtual loads.

Only categorizes original disassembly with direct source ownership or
unambiguous instruction form; does NOT prove an eligibility production caller,
execute a session, or generalize StandardRosette to every possible subtype.
"""
import argparse
import hashlib
import json
from pathlib import Path

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PINS = {
    # Actual AddImage object is in x20. The +0x70 *field* is its rosette child.
    0x11d590: "mov x20, x0",
    0x11d6d8: "subs w8, w21, #1",
    0x11d6e4: "ldr x0, [x20, #0x70]",
    0x11d6e8: "ldr x8, [x20, #0x40]",
    0x11d6ec: "ldr x9, [x0]",
    0x11d6f0: "sub x1, x8, #0x18",
    0x11d6f4: "ldr x8, [x9, #0x70]",
    0x11d6f8: "blr x8",
    # Estimator builds its child using the original StandardRosette constructor.
    0x11cab0: "ldr x0, [x19, #0x80]",
    0x11cab4: "bl #0x343d24",
    0x11cabc: "ldr x0, [x19, #0x70]",
    0x11cac0: "ldr x8, [x19, #0x70]",
    0x343e88: "adrp x8, #0x40d000",
    0x343e94: "add x8, x8, #0xc10",
    0x343ea8: "str x8, [x0]",
    # Negative-control 1: PC-relative *global pointer* and byte flag query.
    0xeefec: "adrp x8, #0x412000",
    0xeeff0: "ldr x8, [x8, #0x70]",
    0xeeff4: "ldrb w8, [x8]",
    0xeeff8: "cbnz w8, #0xef014",
    # Negative-control 2: direct field callback at offset +0x70.
    0x349b18: "add x20, x0, #8",
    0x349b1c: "mov x19, x0",
    0x349b28: "add x21, x19, #0x60",
    0x349b40: "ldr x8, [x19, #0x70]",
    0x349b44: "mov w0, #1",
    0x349b48: "mov x1, x21",
    0x349b4c: "mov x2, x21",
    0x349b50: "blr x8",
}

def original_relocations(path):
    from elftools.elf.elffile import ELFFile
    relative = {}
    with path.open("rb") as fh:
        elf = ELFFile(fh)
        for section in elf.iter_sections():
            if section["sh_type"] != "SHT_RELA":
                continue
            for item in section.iter_relocations():
                if item["r_info_type"] == 1027:  # R_AARCH64_RELATIVE
                    relative[int(item["r_offset"])] = int(item["r_addend"])
    return relative

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("original_so", type=Path)
    parser.add_argument("--output", type=Path, default=Path("checkpoint291-original-verification.json"))
    args = parser.parse_args()
    raw = args.original_so.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA, "original ELF SHA256 differs"

    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    decoder = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    evidence = {}
    for pc, expected in PINS.items():
        decoded = list(decoder.disasm(raw[pc:pc + 4], pc))
        assert len(decoded) == 1, hex(pc)
        actual = decoded[0].mnemonic + " " + decoded[0].op_str
        assert actual == expected, (hex(pc), actual, expected)
        evidence[hex(pc)] = actual

    rel = original_relocations(args.original_so)
    expected = {
        0x3fdca0 + 0x50: 0x11eef4,
        0x3fdca0 + 0x70: 0x11ef24,
        0x40dc10 + 0x60: 0x3450dc,
        0x40dc10 + 0x70: 0x3454ec,
    }
    for slot, target in expected.items():
        assert rel[slot] == target, (hex(slot),hex(rel.get(slot,0)),hex(target))

    # Exact source class is proven for the ordinary constructed
    # AlignmentEstimator child. The same virtual slot *does not* imply
    # an eligibility method for an arbitrary alternate receiver.
    result = {
        "checkpoint": 291,
        "original_elf_sha256": SHA,
        "original_arm64_instruction_assertions": evidence,
        "actual_relative_method_slots": {hex(k): hex(v) for k,v in expected.items()},
        "excluded_on_original_verified_paths": {
            "0x11d6f4": {
                "owner": "AlignmentEstimator::AddImage x20",
                "source_field": "[x20,#0x70]",
                "concrete_normal_receiver": "StandardRosette",
                "source_backed_vptr": "0x40dc10",
                "actual_virtual_target": "0x3454ec",
                "not_eligibility_target": "0x11ef24",
                "arg1": "pointer from [estimator+0x40] - 0x18"
            },
            "0xeeff0": {
                "kind": "PC-relative global pointer load and byte flag",
                "not_a_vtable_dispatch": True,
                "next_instruction": "ldrb w8,[x8]"
            },
            "0x349b40": {
                "kind": "direct object+0x70 callback field, not vptr+0x70",
                "callback_argument_w0": 1,
                "object_receiver_vptr_not_read": True
            }
        },
        "original_39_patterns": 39,
        "previously_excluded_normal_paths": 13,
        "newly_excluded_normal_paths_or_syntax": 3,
        "remaining_heuristic_load_patterns": 23,
        "estimator_eligibility_session_caller_verified": False,
        "arbitrary_other_receivers_excluded": False,
        "real_multi_image_session_executed": False
    }
    args.output.write_text(json.dumps(result, indent=2)+"\n")
    print("CHECKPOINT291_ROSETTE_ELIGIBILITY_TARGETS", "0x3454ec", "0x11ef24")
    print("CHECKPOINT291_ORIGINAL_THREE_EXCLUSIONS_PASSED",len(result["excluded_on_original_verified_paths"]))

if __name__ == "__main__":
    main()
