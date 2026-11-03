#!/usr/bin/env python3
"""Checkpoint289: verify a *specific* original LinearCamera caller of 0xf1d48.

Without --original-so this only rechecks committed independent source evidence.
With the SHA-pinned ELF, also verifies actual ARM64 bytes, vtable relocations,
and the absence of intervening x22 assignments. Neither mode runs a session.
"""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"


def check_archived(fixture, native):
    assert fixture["original_elf_sha256"] == SHA
    assert native["original_elf_sha256"] == SHA
    assert native["original_linear_camera_vptr"] == fixture["linear_camera_vptr"] == "0x40d540"
    assert native["original_linear_camera_clone_plus10"] == fixture["linear_camera_clone_slot_0x10"] == "0x3315f8"
    assert native["original_linear_camera_resize_plus70"] == fixture["linear_camera_resize_slot_0x70"] == "0x3317bc"
    assert native["original_estimator_vptr"] == fixture["estimator_vptr"] == "0x3fdca0"
    assert native["original_estimator_eligibility_plus70"] == fixture["estimator_eligibility_slot_0x70"] == "0x11ef24"
    assert fixture["arm64_pins"]["0xf1070"] == "bl #0x331344"
    assert fixture["arm64_pins"]["0xf10b4"] == "add x2, sp, #0x78"
    assert fixture["arm64_pins"]["0xf10c4"] == "bl #0xf1d48"
    assert fixture["arm64_pins"]["0xf1d7c"] == "mov x22, x2"
    assert fixture["arm64_pins"]["0xf1ea8"] == "blr x8"
    assert fixture["arm64_pins"]["0xf1ebc"] == "ldr x8, [x9, #0x70]"
    assert fixture["arm64_pins"]["0xf1ec0"] == "blr x8"


def check_original(path, fixture):
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    from capstone.arm64 import ARM64_REG_X22, ARM64_REG_W22
    from elftools.elf.elffile import ELFFile

    data = path.read_bytes()
    actual_sha = hashlib.sha256(data).hexdigest()
    assert actual_sha == SHA, (actual_sha, SHA)
    dis = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    dis.detail = True
    for address, expected in fixture["arm64_pins"].items():
        pc = int(address, 16)
        ins = list(dis.disasm(data[pc:pc + 4], pc))
        assert len(ins) == 1, address
        actual = ins[0].mnemonic + " " + ins[0].op_str
        assert actual == expected, (address, actual, expected)

    # ABI-calibrated x22: no write on the verified function body after mov x22,x2
    # and before the clone's vtable is loaded. A called native method obeys
    # AArch64 callee-saved convention; no arbitrary alternate entry is inferred.
    x22_writes = []
    for ins in dis.disasm(data[0xf1d80:0xf1e9c], 0xf1d80):
        _, writes = ins.regs_access()
        if ARM64_REG_X22 in writes or ARM64_REG_W22 in writes:
            x22_writes.append(hex(ins.address))
    assert not x22_writes, x22_writes

    # Check actual relocation addends, not unrelocated vtable pointer bytes.
    relocs = {}
    with path.open("rb") as fh:
        elf = ELFFile(fh)
        for section in elf.iter_sections():
            if section["sh_type"] == "SHT_RELA":
                for r in section.iter_relocations():
                    if r["r_info_type"] == 1027:  # R_AARCH64_RELATIVE
                        relocs[int(r["r_offset"])] = int(r["r_addend"])
    expected_slots = {
        0x40d540 + 0x10: 0x3315f8,
        0x40d540 + 0x70: 0x3317bc,
        0x3fdca0 + 0x70: 0x11ef24,
    }
    for offset, target in expected_slots.items():
        assert relocs[offset] == target, (hex(offset), hex(relocs.get(offset, 0)), hex(target))
    return {"pins_checked": len(fixture["arm64_pins"]),
            "no_intervening_x22_writes": True,
            "verified_relative_vtable_slots": {hex(a): hex(b) for a,b in expected_slots.items()}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--original-so", type=Path, help="SHA-pinned original ELF")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    f = json.loads((HERE / "original-linear-camera-caller-compact.json").read_text())
    native = json.loads((ROOT / f["prior_native_reference"]).read_text())
    check_archived(f, native)
    fresh = check_original(args.original_so, f) if args.original_so else None
    result = {
        "checkpoint": 289,
        "archive_native_camera_vtable_join_passed": True,
        "fresh_original_elf_rechecked": fresh is not None,
        "fresh_check_detail": fresh,
        "source_entry": "0xf1d48",
        "verified_direct_caller": "0xf10c4",
        "caller_native_linear_camera_constructor": "0xf1070 -> 0x331344",
        "caller_arg3": "sp+0x78",
        "callee_saved_clone_source": "x22 = x2",
        "clone_plus0x10_target_on_linear_camera_route": "0x3315f8",
        "clone_plus0x70_target_on_linear_camera_route": "0x3317bc",
        "estimator_eligibility_target_distinct": "0x11ef24",
        "f1ebc_is_estimator_eligibility_on_verified_caller_path": False,
        "all_receiver_classes_or_callers_eliminated": False,
        "genuine_eligibility_production_caller_found": False,
    }
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
    print("CHECKPOINT289_ORIGINAL_CAMERA_CALLER_VERIFIED", json.dumps(result))


if __name__ == "__main__":
    main()
