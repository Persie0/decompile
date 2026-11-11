#!/usr/bin/env python3
"""Checkpoint435: verify source-native AddImage pair vector aliases finalizer +0xf8.

Only the source-only checkpoint434 numerical receipt is consumed. No
proprietary APK/ELF, original native code, or Ceres runs here.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
SOURCE_RUN = 43064077192

def inspect(source: dict) -> dict:
    assert source["original_elf_sha256"] == SHA
    assert source["bionic_rand_stream_test_controlled"] is True
    assert source["original_full_solver_ceres_executed"] is False
    fourth = source["checkpoint409_fourth_source_descriptor"]
    original = source["checkpoint434_fourth_pair_constructor_provenance"]
    post = source["checkpoint426_fourth_postthird_graph"]
    assert post["source_original_endpoint"] == "postthird_native_return"
    assert post["source_native_first_pair_0_to_3_retained"]
    assert post["source_native_third_pair_2_to_3_retained"]
    assert original["source_original_native_constructor_and_append_execution_verified"]
    assert original["source_original_real_native_pair_owner_verified"]
    assert original["source_original_status_write_observer_did_not_modify_memory"]

    # The source-original 0x11d590 MOV X20,X0 saves AddImage estimator's X0.
    # Earlier original third-image branch observations retain that same
    # estimator in the *same* four-image VM; no host pointer is synthesized.
    x20 = [int(x["x20_before_instruction"],16) for x in
           source["natural_pair_matrix_provenance"]["postlink_guard_snapshots"]]
    x20 += [int(x["x20"],16) for x in
            source["source_original_third_image_callsite"]["original_third_gate_entries"]]
    assert x20 and len(set(x20)) == 1, x20
    estimator = x20[0]
    native_pair_vector = estimator + 0xf8
    assert estimator > 0 and estimator % 8 == 0

    calls = fourth["original_native_descriptor_calls"]
    assert len(calls) == 3
    assert [c["native_candidate_index_w25"] for c in calls] == [0,1,2]
    x7 = [int(c["source_64bit_native_args_x0_x7"][7],16) for c in calls]
    assert x7 == [native_pair_vector]*3, (hex(estimator),[hex(x) for x in x7])

    records = original["source_original_temporary_pair_construction_events"]
    assert len(records) == 3
    assert [r["source_candidate_index"] for r in records] == [0,1,2]
    assert all(int(r["source_original_vector_x23"],16) == native_pair_vector
               for r in records)
    count_deltas = [(r["source_original_vector_count_before"],
                     r["source_original_vector_count_after"]) for r in records]
    assert count_deltas == [(3,4),(4,5),(5,6)], count_deltas
    for item in records:
        before = [int(x,16) for x in item["source_original_vector_before"]]
        after = [int(x,16) for x in item["source_original_vector_after"]]
        assert item["source_original_vector_header_before_canonical"]
        assert before[1]-before[0] == 128*item["source_original_vector_count_before"]
        assert after[1]-after[0] == 128*item["source_original_vector_count_after"]
        assert int(item["source_original_appended_pair_owner"],16) == after[1]-128
        assert item["source_original_appended_pair_indices_i32"] == [
            item["source_candidate_index"],3]
        assert item["source_native_temp_status_after_constructor_u32"] == 10
        assert item["source_original_appended_pair_status_u32"] == 10
        assert item["source_original_temp_status_copied_exactly"]
        assert not item.get("_source_constructor_call_active",False)
    actual_writes = [(e["source_candidate_index"],
                      int(e["source_original_write_value_u64"],16),
                      e["source_original_status_before_u32"]) for e in
                     original["source_original_appended_pair_status_write_events"]]
    assert actual_writes == [(0,0,10),(1,2,10),(2,0,10)]
    assert [r["source_original_robust_w24"] for r in records] == [1,0,1]
    assert [r.get("source_original_point_append_call_count",0)
            for r in records] == [11,0,19]

    return {
        "checkpoint":435,
        "original_elf_sha256":SHA,
        "source_replayed_original_native_run":SOURCE_RUN,
        "source_original_estimator_x20":hex(estimator),
        "source_original_matcher_x7_pair_vector":hex(native_pair_vector),
        "native_estimator_pair_vector_offset_hex":"0xf8",
        "original_finalizer_uses_estimator_plus_f8_static_pc":"0x11e920",
        "source_actual_fourth_pair_vector_count_progression":count_deltas,
        "source_actual_appended_record_statuses":[{
            "original_pair":[e["source_candidate_index"],3],
            "status_on_original_append":e["source_original_appended_pair_status_u32"],
            "status_after_original_matcher":s,
            "source_original_point_rows":e.get("source_original_point_append_call_count",0)
        } for e,s in zip(records,[0,2,0])],
        "source_original_accepted_pairs_status_zero":[[0,3],[2,3]],
        "source_original_rejected_pair_status_two":[1,3],
        "source_original_fourth_pair_graph_links_retained":True,
        "source_native_matcher_output_aliases_finalizer_pair_vector":True,
        "source_original_finalizer_executed":False,
        "original_global_ceres_executed":False,
        "device_level_pixel_parity":False,
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("checkpoint434_source_json",type=Path)
    parser.add_argument("--out",type=Path,default=Path(
        "checkpoint435-original-pair-finalizer-alias.json"))
    args = parser.parse_args()
    report = inspect(json.loads(args.checkpoint434_source_json.read_text()))
    args.out.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print("CHECKPOINT435_ORIGINAL_NATIVE_ESTIMATOR_F8_ALIAS_PASS",json.dumps({
        "source_estimator_x20":report["source_original_estimator_x20"],
        "source_native_matcher_x7":report["source_original_matcher_x7_pair_vector"],
        "original_source_pair_vector_count_deltas":
            report["source_actual_fourth_pair_vector_count_progression"],
        "source_native_pair_status_after_matcher":[r["status_after_original_matcher"]
            for r in report["source_actual_appended_record_statuses"]],
        "source_original_finalizer_executed":False,
    },sort_keys=True))
