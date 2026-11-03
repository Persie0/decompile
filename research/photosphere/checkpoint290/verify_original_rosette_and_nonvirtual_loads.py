#!/usr/bin/env python3
"""Checkpoint290: original ELF proof for six additional +0x70 false positives.

Two finalizer calls use the original StandardRosette object returned from
estimator +0x50. The other four candidate loads are not ordinary method
dispatch through an object vptr. This is path-limited original static proof,
not native session execution or a universal receiver class theorem.
"""
import argparse
import hashlib
import json
from pathlib import Path

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PINS = {
    0x11b890: "ldr x0, [x21, #0x48]",
    0x11b898: "ldr x8, [x8, #0x50]",
    0x11b89c: "blr x8",
    0x11b8a4: "mov x25, x0",
    0x11b8ec: "mov x0, x25",
    0x11b8f0: "ldr x8, [x25]",
    0x11b8f4: "ldr x8, [x8, #0x70]",
    0x11b8f8: "blr x8",
    0x11ba04: "ldr x0, [x21, #0x48]",
    0x11ba14: "ldr x8, [x8, #0x50]",
    0x11ba18: "blr x8",
    0x11ba1c: "ldr x8, [x0]",
    0x11ba20: "add x1, sp, #8",
    0x11ba24: "ldr x8, [x8, #0x70]",
    0x11ba28: "blr x8",
    0x23b154: "adrp x8, #0x413000",
    0x23b15c: "ldr x8, [x8, #0x70]",
    0x23b164: "add x8, x8, #0x10",
    0x23b168: "str x8, [x0]",
    0x3fbdb0: "adrp x16, #0x415000",
    0x3fbdb4: "ldr x17, [x16, #0x70]",
    0x3fbdb8: "add x16, x16, #0x70",
    0x3fbdbc: "br x17",
    0x349a9c: "add x1, x0, #0x60",
    0x349aa4: "ldr x8, [x0, #0x70]",
    0x349aa8: "mov w0, #1",
    0x349ab0: "blr x8",
    0x349ad4: "add x1, x0, #0x60",
    0x349adc: "ldr x8, [x0, #0x70]",
    0x349ae0: "mov w0, #1",
    0x349ae8: "blr x8",
}
EXCLUDED = ["0x11b8f4", "0x11ba24", "0x23b15c", "0x3fbdb4", "0x349aa4", "0x349adc"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("original_so", type=Path)
    ap.add_argument("--output", type=Path, default=Path("checkpoint290-six-exclusions.json"))
    args = ap.parse_args()
    data = args.original_so.read_bytes()
    assert hashlib.sha256(data).hexdigest() == SHA

    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    from elftools.elf.elffile import ELFFile
    dec = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    observed = {}
    for pc, expected in PINS.items():
        native = list(dec.disasm(data[pc:pc+4], pc))
        assert len(native) == 1, hex(pc)
        actual = native[0].mnemonic + " " + native[0].op_str
        assert actual == expected, (hex(pc), actual, expected)
        observed[hex(pc)] = actual

    relative = {}
    with args.original_so.open("rb") as h:
        elf = ELFFile(h)
        for section in elf.iter_sections():
            if section["sh_type"] != "SHT_RELA":
                continue
            for item in section.iter_relocations():
                if item["r_info_type"] == 1027:
                    relative[int(item["r_offset"])] = int(item["r_addend"])
    assert relative[0x3fdca0+0x50] == 0x11eef4
    assert relative[0x3fdca0+0x70] == 0x11ef24
    assert relative[0x40dc10+0x60] == 0x3450dc
    rosette_70 = relative[0x40dc10+0x70]
    assert rosette_70 != 0x11ef24

    result = {
        "checkpoint": 290,
        "original_elf_sha256": SHA,
        "original_instruction_assertions": observed,
        "native_estimator_vptr": "0x3fdca0",
        "estimator_get_rosette_plus_0x50": "0x11eef4",
        "estimator_eligibility_plus_0x70": "0x11ef24",
        "native_standard_rosette_vptr": "0x40dc10",
        "rosette_plus_0x60": "0x3450dc",
        "rosette_plus_0x70": hex(rosette_70),
        "two_finalizer_calls": ["0x11b8f4", "0x11ba24"],
        "finalizer_receiver_source": "estimator +0x50 returns StandardRosette at estimator+0x70",
        "other_non_estimator_slot_patterns": {
            "0x23b15c": "PC-relative global load stored to object field, not a method BLR",
            "0x3fbdb4": "ADRP GOT/PLT-style linker trampoline using x16/x17, no C++ object vptr",
            "0x349aa4": "function-pointer field load [x0,#0x70] with w0 set to 1",
            "0x349adc": "function-pointer field load [x0,#0x70] with w0 set to 1",
        },
        "six_excluded_from_estimator_eligibility_on_verified_paths": EXCLUDED,
        "genuine_original_eligibility_production_caller_proven": False,
        "all_possible_receiver_types_proven": False,
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print("CHECKPOINT290_ROSETTE_PLUS70",hex(rosette_70))
    print("CHECKPOINT290_SIX_ORIGINAL_PATH_EXCLUSIONS_PASSED",len(EXCLUDED))


if __name__ == "__main__":
    main()
