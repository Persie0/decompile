#!/usr/bin/env python3
"""Execute exact GCam 8.8.225 ARM64 line-candidate random draw/swapped slot.

The original libc rand PLT return is DECLARED TEST INPUT in W0; original
0x313950..0x313968 executes unmodified with controlled 8-byte records.
Also execute original conditional count decrement branch 0x3140b0..c0.
No native full LineAligner, original libc RNG, or physical camera runs.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PICK_START = 0x313950
PICK_END = 0x31396C
COUNT_START = 0x3140B0
COUNT_EXIT = 0x313948
CASES = [
    ("two_first", 2, 0),
    ("two_last", 2, 1),
    ("three_middle", 3, 4),
    ("three_last", 3, 2),
    ("five_middle", 5, 12),
    ("five_zero", 5, 0),
    ("twentyfive_last", 25, 24),
    ("twentyfive_wrap", 25, 0x7FFFFFFF),
    ("twentyfive_mid", 25, 0x2A54E3),
    ("fifty_randmax", 50, 0x7FFFFFFF),
    ("fifty_zero", 50, 0),
    ("hundred_ninety_nine", 100, 99),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("elf", type=Path)
    ap.add_argument("--output", type=Path, default=Path("checkpoint306-native-line-candidate-pick.json"))
    args = ap.parse_args()
    original = args.elf.read_bytes()
    assert hashlib.sha256(original).hexdigest() == SHA

    from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
    from unicorn.arm64_const import (
        UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_X19, UC_ARM64_REG_X27,
        UC_ARM64_REG_X28, UC_ARM64_REG_W0, UC_ARM64_REG_X29, UC_ARM64_REG_W8,
        UC_ARM64_REG_X9
    )
    selected_program_pcs = list(range(PICK_START, PICK_END, 4))
    count_program_pcs = list(range(COUNT_START, 0x3140C4, 4))
    rows = []
    for label, count, rand_word in CASES:
        assert 2 <= count <= 100
        assert 0 <= rand_word <= 0x7FFFFFFF
        vm = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        vm.mem_map(0x313000, 0x3000)
        vm.mem_map(0x210000, 0x1000)
        vm.mem_map(0x220000, 0x1000)
        vm.mem_write(PICK_START, original[PICK_START:PICK_END])
        vm.mem_write(COUNT_START, original[COUNT_START:0x3140C4])
        candidate_words = [(0x10000 + i) | ((0xA0000 + i) << 32) for i in range(count)]
        vm.mem_write(0x210000, struct.pack("<" + "Q" * count, *candidate_words))
        vm.reg_write(UC_ARM64_REG_X19, 0x210000)
        vm.reg_write(UC_ARM64_REG_SP, 0x220000)
        vm.reg_write(UC_ARM64_REG_X27, count)
        vm.reg_write(UC_ARM64_REG_X28, count - 1)
        vm.reg_write(UC_ARM64_REG_W0, rand_word)
        vm.mem_write(0x220160, struct.pack("<Q", 0x210000))
        trace = []
        vm.hook_add(UC_HOOK_CODE, lambda uc, pc, size, user: trace.append(pc))
        vm.emu_start(PICK_START, PICK_END, timeout=1_000_000, count=12)
        assert trace == selected_program_pcs, (label, trace)
        pick_trace = trace.copy()  # The next independent emulation reuses this VM.
        assert vm.reg_read(UC_ARM64_REG_PC) == PICK_END
        index = rand_word % count
        selected = candidate_words[index]
        expected = list(candidate_words)
        expected[index] = expected[-1]
        actual = list(struct.unpack("<" + "Q" * count, vm.mem_read(0x210000, count * 8)))
        assert actual == expected, (label, actual, expected)
        assert vm.reg_read(UC_ARM64_REG_X29) == selected
        assert struct.unpack("<Q", vm.mem_read(0x2200E8, 8))[0] == selected
        assert vm.reg_read(UC_ARM64_REG_X9) == candidate_words[-1]

        trace_count = []
        vm.hook_add(UC_HOOK_CODE, lambda uc, pc, size, user: trace_count.append(pc))
        vm.emu_start(COUNT_START, COUNT_EXIT, timeout=1_000_000, count=7)
        assert trace_count == count_program_pcs, (label, trace_count)
        assert vm.reg_read(UC_ARM64_REG_PC) == COUNT_EXIT
        assert vm.reg_read(UC_ARM64_REG_X27) == count - 1
        assert vm.reg_read(UC_ARM64_REG_X19) == 0x210000
        rows.append({
            "name": label,
            "candidate_count_before": count,
            "source_rand_w0": rand_word,
            "original_selected_index": index,
            "original_selected_u64": selected,
            "candidate_u64_before": candidate_words,
            "original_candidate_u64_after_replace_last": actual,
            "original_selected_saved_to_sp_e8": selected,
            "original_next_candidate_count": count-1,
            "original_pick_pcs": [hex(pc) for pc in pick_trace],
            "original_count_gate_pcs": [hex(pc) for pc in trace_count],
            "original_next_pc": hex(COUNT_EXIT),
        })
    output = {
        "checkpoint": 306,
        "original_elf_sha256": SHA,
        "original_machine_code_pick_start": hex(PICK_START),
        "original_machine_code_pick_exit": hex(PICK_END),
        "original_machine_code_count_gate": hex(COUNT_START),
        "original_machine_code_next_iteration": hex(COUNT_EXIT),
        "original_picked_element_size_bytes": 8,
        "original_executed_case_count": len(rows),
        "cases": rows,
        "rand_return_values_controlled_test_only": True,
        "full_original_line_candidate_function_executed": False,
        "actual_device_bionic_rng_or_interleaving_observed": False,
        "production_runtime_candidate_draw_order_proven": False,
    }
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print("CHECKPOINT306_NATIVE_LINE_CANDIDATE_ORACLE", json.dumps([
        (r["name"],r["candidate_count_before"],r["source_rand_w0"],
         r["original_selected_index"],r["original_next_candidate_count"])
        for r in rows
    ]))
    print("CHECKPOINT306_ORIGINAL_NATIVE_LINE_CANDIDATE_VERIFIED", len(rows))


if __name__ == "__main__":
    main()
