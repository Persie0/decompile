#!/usr/bin/env python3
"""Execute original GCam 8.8 ARM64 candidate mask-gate → rand retry loop.

Fully executes original 0x313948..0x31399c and 0x3140b0..0x3140c0
for candidates with mask != 0xc8. Stops on first 0xc8 candidate at
0x31399c (before downstream geometric line validation), or at original
0x314380 when the rejected one-candidate exit fires. The imported libc
rand() PLT is a single RET stub with explicitly supplied W0 test words.

No original libc RNG, full line validator, physical device, or other
threads are executed. These are bounded synthetic mask-grid inputs.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY = 0x313948
RAND_PLT = 0x3FBF30
MASK_BRANCH = 0x313998
GEOMETRY_ENTRY = 0x31399C
COUNT_GATE = 0x3140B0
COUNT_LOOP = 0x3140C0
COUNT_EXIT = 0x314380
MASK_REQUIRED = 0xC8
# Each pool's coordinate i is x=2+i, y=3+(i%3), inside 32x32.
SCENARIOS = [
    ("all_rejected_two_zero", [0, 0], [0, 1]),
    ("all_rejected_two_marked", [0x64, 0x96], [1, 0]),
    ("all_rejected_five_mixed", [0, 0x64, 0x96, 0xFF, 0], [0, 5, 0x7FFFFFFF, 2, 0]),
    ("all_rejected_eight_max", [0, 0x96, 0x64, 0xFF, 0x01, 0, 0x96, 0], [0x7FFFFFFF] * 8),
    ("eligible_first", [0, 0, 0xC8, 0, 0], [2]),
    ("eligible_after_one_reject", [0, 0xC8, 0, 0], [0, 1]),
    ("eligible_after_two_rejects", [0, 0, 0xC8], [1, 0, 0]),
    ("eligible_last_element", [0, 0, 0, 0xC8], [3]),
    ("eligible_initial_single", [0xC8], [0]),
    ("rejected_initial_single", [0x96], [0]),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("elf", type=Path)
    parser.add_argument("--output", type=Path, default=Path("checkpoint308-original-mask-retry.json"))
    args = parser.parse_args()
    b = args.elf.read_bytes()
    assert hashlib.sha256(b).hexdigest() == SHA
    from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
    from unicorn.arm64_const import (
        UC_ARM64_REG_SP, UC_ARM64_REG_X19, UC_ARM64_REG_X27,
        UC_ARM64_REG_W0, UC_ARM64_REG_W9, UC_ARM64_REG_PC,
    )
    results = []
    for name, mask_values, rand_values in SCENARIOS:
        n = len(mask_values)
        assert 1 <= n <= 8
        original_records = [
            ((3 + i % 3) << 32) | (2 + i) for i in range(n)
        ]
        vm = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        vm.mem_map(0x313000, 0x3000)
        vm.mem_write(0x313000, b[0x313000:0x316000])
        vm.mem_map(0x3FB000, 0x1000)
        vm.mem_write(RAND_PLT, bytes.fromhex("c0035fd6"))  # original-import controlled return
        vm.mem_map(0x210000, 0x1000)
        vm.mem_write(0x210000, struct.pack("<" + "Q" * n, *original_records))
        vm.mem_map(0x220000, 0x1000)
        vm.mem_map(0x230000, 0x1000)
        vm.mem_map(0x240000, 0x1000)
        vm.mem_write(0x220158, struct.pack("<Q", 0x230000))
        vm.mem_write(0x220160, struct.pack("<Q", 0x210000))
        vm.mem_write(0x230000, struct.pack("<Q", 0x240000))
        vm.mem_write(0x230014, struct.pack("<i", 32))
        image = bytearray(32 * 32)
        for i, mask in enumerate(mask_values):
            image[(3 + i % 3) * 32 + (2 + i)] = mask
        vm.mem_write(0x240000, bytes(image))
        vm.reg_write(UC_ARM64_REG_SP, 0x220000)
        vm.reg_write(UC_ARM64_REG_X19, 0x210000)
        vm.reg_write(UC_ARM64_REG_X27, n)

        step_events = []
        gate_counts = []
        trace_markers = []
        counter = [0]
        completed = [None]
        def at_pc(uc, pc, size, unused):
            if pc == RAND_PLT:
                idx = counter[0]
                assert idx < len(rand_values), (name, "unexpected original rand draw", idx)
                uc.reg_write(UC_ARM64_REG_W0, rand_values[idx])
                counter[0] = idx + 1
                trace_markers.append(hex(pc))
            elif pc == MASK_BRANCH:
                before = list(struct.unpack(
                    "<" + "Q" * n, uc.mem_read(0x210000, 8 * n)
                ))
                selected = struct.unpack("<Q", uc.mem_read(0x2200E8, 8))[0]
                observed = uc.reg_read(UC_ARM64_REG_W9)
                step_events.append({
                    "draw_index": len(step_events),
                    "candidate_count_before_gate": uc.reg_read(UC_ARM64_REG_X27),
                    "injected_rand_w0": rand_values[counter[0]-1],
                    "selected_candidate_u64": selected,
                    "selected_mask_byte": observed,
                    "full_candidate_memory_after_pick": before,
                    "mask_compare_pc": hex(MASK_BRANCH),
                    "mask_branch_to_retry": observed != MASK_REQUIRED,
                })
                trace_markers.append(hex(pc))
            elif pc == COUNT_GATE:
                gate_counts.append(uc.reg_read(UC_ARM64_REG_X27))
                trace_markers.append(hex(pc))
            elif pc in (GEOMETRY_ENTRY, COUNT_EXIT):
                completed[0] = pc
                trace_markers.append(hex(pc))
                uc.emu_stop()
        vm.hook_add(UC_HOOK_CODE, at_pc)
        vm.emu_start(ENTRY, 0x316000, timeout=1_000_000, count=250)
        assert completed[0] in (GEOMETRY_ENTRY, COUNT_EXIT), (name, "native not terminated", completed)
        assert counter[0] == len(rand_values), (name, counter[0], len(rand_values))
        assert len(step_events) == counter[0], (name, len(step_events), counter[0])
        assert len(gate_counts) == sum(
            1 for e in step_events if e["mask_branch_to_retry"]
        ), (name, gate_counts)
        if completed[0] == GEOMETRY_ENTRY:
            assert step_events[-1]["selected_mask_byte"] == MASK_REQUIRED
        else:
            assert step_events[-1]["selected_mask_byte"] != MASK_REQUIRED
            assert gate_counts[-1] == 1
        pool = list(original_records)
        expected_steps = []
        expected_gates = []
        for word in rand_values:
            count = len(pool)
            pick = word % count
            selected = pool[pick]
            selected_id = selected & 0xFFFFFFFF
            mask = mask_values[selected_id - 2]
            pool[pick] = pool[-1]
            full_after = pool + [0] * (n-len(pool))
            # Original copies last physical record into the chosen slot
            # before either deciding to retry or accepting a candidate.
            observed = step_events[len(expected_steps)]
            assert observed["candidate_count_before_gate"] == count, (name, observed, count)
            assert observed["injected_rand_w0"] == word
            assert observed["selected_candidate_u64"] == selected
            assert observed["selected_mask_byte"] == mask
            assert observed["full_candidate_memory_after_pick"][:count] == pool
            assert observed["mask_branch_to_retry"] == (mask != MASK_REQUIRED)
            expected_steps.append((count, selected, mask))
            if mask == MASK_REQUIRED:
                assert completed[0] == GEOMETRY_ENTRY
                break
            expected_gates.append(count)
            if count == 1:
                assert completed[0] == COUNT_EXIT
                break
            pool.pop()
        assert gate_counts == expected_gates, (name, gate_counts, expected_gates)
        final_mem = list(struct.unpack(
            "<" + "Q" * n, vm.mem_read(0x210000, 8 * n)
        ))
        results.append({
            "name": name,
            "source_mask_values_by_initial_candidate": mask_values,
            "initial_candidates_u64": original_records,
            "controlled_imported_rand_words": rand_values,
            "selected_steps": step_events,
            "original_retry_count_gate_values": gate_counts,
            "original_full_candidate_memory_at_exit": final_mem,
            "original_active_candidate_count_at_exit": vm.reg_read(UC_ARM64_REG_X27),
            "original_exit_pc": hex(completed[0]),
            "original_status": "needs_downstream_geometry" if completed[0] == GEOMETRY_ENTRY else "rejected_all_candidates",
            "original_trace_key_pcs": trace_markers,
        })

    report = {
        "checkpoint": 308,
        "original_elf_sha256": SHA,
        "original_mask_compare_pc": hex(MASK_BRANCH),
        "original_required_mask_byte": MASK_REQUIRED,
        "original_mask_rejected_branch_to_count_gate": hex(COUNT_GATE),
        "original_mask_accepted_next_geometry_pc": hex(GEOMETRY_ENTRY),
        "original_rand_plt_pc": hex(RAND_PLT),
        "original_count_one_exit_pc": hex(COUNT_EXIT),
        "original_scenario_count": len(results),
        "original_rand_return_count": sum(len(c["selected_steps"]) for c in results),
        "original_unmodified_mask_and_retry_arm64_executed": True,
        "original_imported_rand_values_test_injected": True,
        "original_downstream_geometry_executed": False,
        "original_bionic_rng_or_actual_capture_executed": False,
        "cases": results,
    }
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print("CHECKPOINT308_ORIGINAL_MASK_CASE_SUMMARY", json.dumps([
        (x["name"], len(x["selected_steps"]), x["original_status"],
         x["original_active_candidate_count_at_exit"])
        for x in results
    ]))
    print("CHECKPOINT308_ORIGINAL_MASK_RETRY_VERIFIED",
          report["original_scenario_count"], report["original_rand_return_count"])


if __name__ == "__main__":
    main()
