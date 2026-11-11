#!/usr/bin/env python3
"""Checkpoint430: independently audit *actual source-produced* fourth-image
pair records and the previously proven original solver's status-bit mask.

Input is the pinned, publicly validated checkpoint426 source-only JSON.
No original code is executed here, no status is synthesized or overwritten,
and no claim is made that the finalizer already received these records.
"""
from __future__ import annotations
import argparse, hashlib, json, struct
from pathlib import Path

ELF_SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
SOURCE_RUN=43046378909
SOURCE_MASK=0x6a1
PAIR_STRIDE=128
POINT_ROW_STRIDE=28

def inspect(receipt:dict)->dict:
    assert receipt["original_elf_sha256"]==ELF_SHA
    assert receipt["bionic_rand_stream_test_controlled"] is True
    assert receipt["original_full_solver_ceres_executed"] is False

    old=receipt["checkpoint414_fourth_native_graph"]
    new=receipt["checkpoint425_fourth_third_graph"]
    after=receipt["checkpoint426_fourth_postthird_graph"]
    failed=receipt["checkpoint419_fourth_second_robust"]
    assert old["source_original_reciprocal_graph_verified"]
    assert new["source_original_third_reciprocal_graph_verified"]
    assert after["source_original_endpoint"]=="postthird_native_return"
    assert after["source_native_first_pair_0_to_3_retained"]
    assert after["source_native_third_pair_2_to_3_retained"]
    assert failed["source_native_robust_return_w0"]==0
    assert not failed["source_native_refit_executed"]

    source_rows=[
      ("accepted_first",old,[0,3],
       "original_native_fourth_128byte_pair_hex",
       "original_native_fourth_pair_status_u32",
       "source_original_point_rows_28_hex",
       "source_native_fourth_point_vector_28_hex",
       "source_native_fourth_point_row_count"),
      ("accepted_third",new,[2,3],
       "source_original_third_128byte_pair_hex",
       "source_original_third_pair_status_u32",
       "source_native_third_point_rows_28_hex",
       "source_original_third_point_vector_28_hex",
       "source_original_third_point_row_count"),
    ]
    rows=[]
    for label,origin,expected_pair,pair_key,status_key,points_key,
            vector_key,count_key in source_rows:
        pair=bytes.fromhex(origin[pair_key])
        assert len(pair)==PAIR_STRIDE,(label,len(pair))
        src_status=struct.unpack_from("<I",pair,0x40)[0]
        src_pair=list(struct.unpack_from("<2i",pair,0x44))
        assert src_status==origin[status_key],(label,src_status,origin[status_key])
        assert src_pair==expected_pair,(label,src_pair,expected_pair)

        # The owner-vector header contains source-native addresses from the
        # captured original VM. Do not interpret them as runnable pointers.
        begin,end,cap=struct.unpack_from("<3Q",pair,0x50)
        assert begin>0 and begin<=end<=cap
        assert (end-begin)%POINT_ROW_STRIDE==0
        assert (cap-begin)%POINT_ROW_STRIDE==0
        count=(end-begin)//POINT_ROW_STRIDE
        assert count==origin[count_key] and count>0,(label,count)
        captured=bytes.fromhex(origin[vector_key])
        original_rows=[bytes.fromhex(h) for h in origin[points_key]]
        assert len(captured)==count*POINT_ROW_STRIDE
        assert len(original_rows)==count and all(
            len(p)==POINT_ROW_STRIDE for p in original_rows)
        assert captured==b"".join(original_rows),label
        assert all(list(struct.unpack_from("<2i",p,16))==expected_pair
                   for p in original_rows),label

        # Verified native status predicate 0x31701c..0x317034, exercised
        # for 34 source ARM64 cases in checkpoint348. This applies the
        # recovered predicate to the *actual source-owned pair bytes*.
        solver_eligible=(src_status<=10 and
                         ((SOURCE_MASK>>src_status)&1)!=0)
        rows.append({
            "source_pair_label":label,
            "original_source_pair_indices":src_pair,
            "source_original_pair_record_sha256":hashlib.sha256(pair).hexdigest(),
            "source_original_pair_record_size_bytes":len(pair),
            "source_original_status_u32":src_status,
            "native_solver_original_predicate_eligible":bool(solver_eligible),
            "source_original_point_row_count":count,
            "source_original_point_rows_sha256":hashlib.sha256(captured).hexdigest(),
            "source_record_vector_pointer_proven_in_prior_vm":True,
            "native_memory_addresses_replayed_in_finalizer":False,
        })
    assert [r["original_source_pair_indices"] for r in rows]==[[0,3],[2,3]]
    return {
        "checkpoint":430,
        "original_source_elf_sha256":ELF_SHA,
        "source_previous_original_four_image_run":SOURCE_RUN,
        "original_accepted_pair_records":rows,
        "original_rejected_pair":[1,3],
        "source_accepted_pair_graph_links_verified":True,
        "native_solver_predicate_entry_pc":"0x31701c",
        "source_native_solver_predicate_mask_hex":hex(SOURCE_MASK),
        "source_native_eligible_statuses":[0,5,7,9,10],
        "source_native_finalizer_graph_call_pc":"0x11e930",
        "source_native_finalizer_graph_callee_pc":"0x3172a4",
        "source_native_finalizer_solver_call_pc":"0x11eaf4",
        "source_native_finalizer_solver_callee_pc":"0x122fcc",
        "source_captured_original_graph_pair_records_actually_supplied_to_finalizer":False,
        "original_source_finalizer_executed":False,
        "original_global_ceres_executed":False,
        "original_android_bionic_rand_reproduced":False,
        "production_pipeline_changed":False,
    }

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("source_checkpoint426_json",type=Path)
    ap.add_argument("--out",type=Path,default=Path("checkpoint430-source-pair-status-inputs.json"))
    args=ap.parse_args()
    r=inspect(json.loads(args.source_checkpoint426_json.read_text()))
    args.out.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT430_SOURCE_ORIGINAL_FOURTH_PAIR_STATUS_PASS",json.dumps({
        "pairs":[{"pair":p["original_source_pair_indices"],
                  "status":p["source_original_status_u32"],
                  "row_count":p["source_original_point_row_count"],
                  "solver_status_eligible":p["native_solver_original_predicate_eligible"]}
                 for p in r["original_accepted_pair_records"]],
        "source_native_finalizer_executed":False,
        "source_native_solver_mask":r["source_native_solver_predicate_mask_hex"],
    },sort_keys=True))
