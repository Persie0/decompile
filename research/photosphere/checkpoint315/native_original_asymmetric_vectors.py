#!/usr/bin/env python3
"""Checkpoint315: execute unequal original GCam ARM64 output-vector descriptors.

Runs the exact source-native 0x3145c8 helper using checkpoint314's
SHA-pinned Unicorn harness. Only allocator/memcpy/fmodf ABI services
are substituted; all original capacity comparisons and copies execute.
"""
import argparse
import hashlib
import json
from pathlib import Path

from research.photosphere.checkpoint314.native_original_vector_growth import (
    SHA, ENTRY, EXIT, run_case,
)

# name, bins, intercepted fmodf returns, tolerance,
# bin capacity, bin prior length, prior bin value, prior mapped value,
# mapped capacity, mapped prior length
CASES = [
    ("zero_asymmetric_prior", 0, [], 0.0, 8, 5, 21, 45, 1, 1),
    ("four_only_bin_grows", 4, [0.0]*4, 0.0, 1, 1, 21, 45, 8, 3),
    ("five_only_mapped_grows", 5, [0.0,2.0,0.0,2.0,0.0], 0.5,
     8, 5, 21, 45, 0, 0),
    ("seven_both_different_growth", 7, [0.0]*7, 0.0,
     3, 2, 21, 45, 1, 1),
    ("eight_initial_mapped_three", 8, [0.0]*8, 0.0,
     0, 0, 21, 45, 3, 2),
    ("eight_all_rejected_prior", 8, [2.0]*8, 0.0,
     3, 2, 21, 45, 7, 4),
    ("twelve_preallocated_mapped", 12, [0.0]*12, 0.0,
     8, 4, 21, 45, 12, 5),
    ("six_alternating_old_lengths", 6, [0.0,2.0,0.0,2.0,0.0,2.0], 0.5,
     1, 1, 21, 45, 3, 2),
]

NEW_PC = {"mapped":"0x31471c", "bin":"0x3147c8"}
COPY_PC = {"mapped":"0x314748", "bin":"0x3147f4"}
GROW_PC = {"mapped":"0x31476c", "bin":"0x31480c"}

def check_source_execution(row):
    """Check original observations against independently reconstructed policy."""
    initial = {
        "bin": row["initial_vector_capacity"],
        "mapped": row["initial_mapped_vector_capacity"],
    }
    filled = {
        "bin": row["initial_vector_length"],
        "mapped": row["initial_mapped_vector_length"],
    }
    assert filled["bin"] <= initial["bin"]
    assert filled["mapped"] <= initial["mapped"]
    capacities = dict(initial)
    expected_new, expected_copy, expected_growth = [], [], []
    expected_free = 0
    accepted = row["original_accepted_bins"]
    mapped = row["original_mapped_indices"]
    assert len(mapped)==len(accepted)
    for i in range(len(accepted)):
        for kind,values in (("mapped",mapped), ("bin",accepted)):
            if i < capacities[kind]:
                continue
            old_capacity=capacities[kind]
            new_capacity=max(i+1,2*old_capacity)
            capacities[kind]=new_capacity
            expected_new.append({
                "vector":kind,
                "requested_bytes":new_capacity*4,
                "original_bl_pc":NEW_PC[kind],
            })
            if i:
                expected_copy.append({
                    "original_bl_pc":COPY_PC[kind],
                    "bytes":i*4,
                    "contents_i32":values[:i],
                })
            if old_capacity:
                expected_free+=1
            expected_growth.append({
                "which":kind,
                "original_pc":GROW_PC[kind],
                "capacity":new_capacity,
                "length":i+1,
            })
    assert row["original_new_calls"]==expected_new, row["name"]
    assert row["original_copy_calls"]==expected_copy, row["name"]
    assert row["original_growth_events"]==expected_growth, row["name"]
    assert row["original_deallocation_count"]==expected_free, row["name"]
    assert row["original_bin_vector_final_capacity"]==capacities["bin"], row["name"]
    assert row["original_mapped_vector_final_capacity"]==capacities["mapped"], row["name"]
    assert row["original_normal_return_pc"]==hex(EXIT)
    assert row["original_full_arm64_vector_growth_instructions_executed"]
    assert row["original_new_delete_memcpy_were_test_stubs"]
    assert not row["original_bionic_fmodf_executed"]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("elf",type=Path)
    ap.add_argument("--output",type=Path,default=Path("checkpoint315-original-asymmetric-vectors.json"))
    args=ap.parse_args()
    elf=args.elf.read_bytes()
    assert hashlib.sha256(elf).hexdigest()==SHA
    rows=[]
    for scenario in CASES:
        observed=run_case(elf,scenario)
        check_source_execution(observed)
        rows.append(observed)
    report={
        "checkpoint":315,
        "original_elf_sha256":SHA,
        "original_function_entry_pc":hex(ENTRY),
        "original_fixture_count":len(rows),
        "original_full_arm64_vector_growth_executed":True,
        "original_allocator_memcpy_and_fmodf_library_calls_stubbed":True,
        "original_android_device_execution":False,
        "original_total_allocation_calls":sum(len(r["original_new_calls"]) for r in rows),
        "original_total_memcpy_calls":sum(len(r["original_copy_calls"]) for r in rows),
        "original_total_deallocation_calls":sum(r["original_deallocation_count"] for r in rows),
        "cases":rows,
    }
    args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print("CHECKPOINT315_ASYMMETRIC_VECTOR_NATIVE_PASS",
          len(rows),report["original_total_allocation_calls"],
          report["original_total_memcpy_calls"],
          report["original_total_deallocation_calls"])

if __name__=="__main__":
    main()
