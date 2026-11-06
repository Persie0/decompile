#!/usr/bin/env python3
"""Checkpoint330 bounded original ARM64 registration entry/virtual gates.

Source-executes unmodified Google Camera 8.8.225.510547499.09 ARM64
0xf1d48..0xf1e24 registration entry with synthetic vtables and
controlled virtual results; stops before diagnostics or per-image work.
Distinct from the actual pair-record writer, which is not executed.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2,
    UC_ARM64_REG_X3, UC_ARM64_REG_X4, UC_ARM64_REG_X5,
    UC_ARM64_REG_X30, UC_ARM64_REG_SP,
)

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY = 0xf1d48
REGISTER_CALL = 0xf1e04
CHECK_REGISTER = 0xf1e08
COUNT_CALL = 0xf1e18
INVALID_REGISTER = 0xf2094
INVALID_COUNT = 0xf20c0
FIRST_PAIR = 0xf1e24
REGISTER_STUB = 0x230400
COUNT_STUB = 0x230500
RET = bytes.fromhex("c0035fd6")
CFG = 0x241000
IMG = 0x241800
IMG_VTABLE = 0x242800
REGISTRATION = 0x243000
REGISTRATION_VTABLE = 0x244000
CAMERA = 0x245800
ARGS = 0x246000
OUT = 0x247000
STACK = 0x250800

CASES = [
    ("registration_failed_zero", 0, 2, INVALID_REGISTER, False),
    ("registration_failed_even", 2, 2, INVALID_REGISTER, False),
    ("registration_failed_high_bit", 0x80000000, 2, INVALID_REGISTER, False),
    ("registration_success_one_zero_images", 1, 0, INVALID_COUNT, True),
    ("registration_success_high_bit_zero_images", 0x80000001, 0, INVALID_COUNT, True),
    ("registration_success_three_zero_images", 3, 0, INVALID_COUNT, True),
    ("registration_success_one_negative_count", 1, -1, INVALID_COUNT, True),
    ("registration_success_one_positive_count", 1, 1, FIRST_PAIR, True),
    ("registration_success_high_bit_positive_count", 0x80000001, 2, FIRST_PAIR, True),
]


def exec_case(binary, case):
    label, reg_status, count, expected_pc, call_count = case
    vm = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    vm.mem_map(0xf0000, 0x3000)
    vm.mem_write(0xf0000, binary[0xf0000:0xf3000])
    vm.mem_map(0x230000, 0x1000)
    vm.mem_write(REGISTER_STUB, RET)
    vm.mem_write(COUNT_STUB, RET)
    vm.mem_map(0x240000, 0x8000)
    vm.mem_map(0x250000, 0x2000)
    vm.mem_write(CFG + 8, struct.pack("<Q", IMG))
    vm.mem_write(IMG, struct.pack("<Q", IMG_VTABLE))
    vm.mem_write(IMG_VTABLE + 0x20, struct.pack("<Q", COUNT_STUB))
    vm.mem_write(REGISTRATION, struct.pack("<Q", REGISTRATION_VTABLE))
    vm.mem_write(REGISTRATION_VTABLE + 0x10, struct.pack("<Q", REGISTER_STUB))
    # X3 is the 0x24-byte-stride index input copied by the producer.
    # An empty vector avoids running imported malloc/memcpy.
    vm.mem_write(ARGS, b"\0" * 0x40)
    vm.mem_write(OUT, b"\xa5" * 32)
    vm.reg_write(UC_ARM64_REG_X0, CFG)
    vm.reg_write(UC_ARM64_REG_X1, REGISTRATION)
    vm.reg_write(UC_ARM64_REG_X2, CAMERA)
    vm.reg_write(UC_ARM64_REG_X3, ARGS)
    vm.reg_write(UC_ARM64_REG_X4, OUT)
    vm.reg_write(UC_ARM64_REG_X5, 0)
    vm.reg_write(UC_ARM64_REG_SP, STACK)
    vm.reg_write(UC_ARM64_REG_X30, 0x230100)
    pcs = []
    calls = []

    def hook(u, pc, instruction_size, userdata):
        pcs.append(pc)
        if pc in (INVALID_REGISTER, INVALID_COUNT, FIRST_PAIR):
            u.emu_stop()
            return
        if pc == REGISTER_STUB:
            calls.append("registration_virtual_0x10")
            u.reg_write(UC_ARM64_REG_X0, reg_status)
        elif pc == COUNT_STUB:
            calls.append("image_count_virtual_0x20")
            u.reg_write(UC_ARM64_REG_X0, count & 0xffffffffffffffff)

    vm.hook_add(UC_HOOK_CODE, hook)
    vm.emu_start(ENTRY, 0xf2100, timeout=1_000_000, count=260)
    assert pcs and pcs[0] == ENTRY and pcs[-1] == expected_pc, (label, [hex(i) for i in pcs[-20:]])
    assert REGISTER_CALL in pcs and CHECK_REGISTER in pcs, (label, pcs)
    assert (COUNT_CALL in pcs) == call_count, label
    assert calls == (["registration_virtual_0x10", "image_count_virtual_0x20"] if call_count else ["registration_virtual_0x10"]), (label, calls)
    assert bytes(vm.mem_read(OUT, 32)) == b"\xa5" * 32, label
    assert len(pcs) < 260
    return {
        "name": label,
        "registration_virtual_return_w0_bits": reg_status,
        "image_count_virtual_return_i32": count if call_count else None,
        "original_stop_pc": hex(expected_pc),
        "virtual_stubs": calls,
        "producer_output_pointer_unchanged": True,
        "original_pc_count": len(pcs),
        "original_uses_full_registration_status_as_pair_result": False,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("elf", type=Path)
    parser.add_argument("--output", type=Path, default=Path("checkpoint330-original-registration-entry.json"))
    args = parser.parse_args()
    data = args.elf.read_bytes()
    assert hashlib.sha256(data).hexdigest() == SHA
    cs = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    pins = {
        0xf1d68: ("cbz", "x4, #0xf2108"),
        0xf1dd4: ("ldr", "q0, [x24, #0x20]"),
        0xf1e04: ("blr", "x8"),
        0xf1e08: ("tbz", "w0, #0, #0xf2094"),
        0xf1e18: ("blr", "x8"),
        0xf1e20: ("b.le", "#0xf20c0"),
        0xf1e28: ("mov", "w8, #0x24"),
        0xf1ef0: ("add", "x4, x8, x24"),
        0xf1ef4: ("ldr", "x8, [x9, #0x28]"),
        0xf1ef8: ("blr", "x8"),
        0xf206c: ("and", "w0, w22, #1"),
    }
    for pc, expected in pins.items():
        instruction = list(cs.disasm(data[pc:pc + 4], pc))
        assert len(instruction) == 1 and (instruction[0].mnemonic, instruction[0].op_str) == expected, (hex(pc), expected, instruction)
    cases = [exec_case(data, case) for case in CASES]
    report = {
        "checkpoint": 330,
        "elf_sha256": SHA,
        "original_registration_entry_source_executed": True,
        "original_first_virtual_registration_call_source_executed": True,
        "original_second_virtual_image_count_call_source_executed_when_registration_success": True,
        "original_registration_full_function_executed": False,
        "original_per_image_record_writer_executed": False,
        "original_camera_optimizer_executed": False,
        "original_android_device_execution": False,
        "opcode_pins": len(pins),
        "cases": cases,
    }
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print("CHECKPOINT330_REGISTRATION_ENTRY_PASS", len(cases), len(pins))
    for row in cases:
        print("CASE", row["name"], row["original_stop_pc"], row["virtual_stubs"], row["original_pc_count"])


if __name__ == "__main__":
    main()
