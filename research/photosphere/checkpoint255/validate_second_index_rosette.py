#!/usr/bin/env python3
"""Validate actual original ARM64 detector/converter/shifted-image matcher outputs.

Distinct native image byte buffers, full original 0x126188 extraction for
both, and original 0x1263f0 SSD matching in both directions. Both share
identity-pose rosette index zero: not full AddImage two-camera registration.
"""
import json
import math
import struct
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"checkpoint251"))
from validate_original_matcher_output import validate as validate_first_original

START="CHECKPOINT255_NATIVE_ADDIMAGE_FEATURE_BEGIN"
END="CHECKPOINT255_NATIVE_ADDIMAGE_FEATURE_END"

def run(path):
    src=Path(path).read_text()
    assert START in src and END in src,"native result markers missing"
    value=json.loads(src.split(START,1)[1].split(END,1)[0].strip())
    first_validated=validate_first_original(value)
    assert len(value["cases"])==len(first_validated)==2
    results=[]
    for first, validated in zip(value["cases"],first_validated):
        name=first["name"]
        assert validated["name"]==name
        pixels_a=first["synthetic_pixels"]
        pixels_b=first["second_synthetic_pixels"]
        assert pixels_b["distinct_from_first"]
        assert pixels_a["shape"]==pixels_b["shape"]
        assert pixels_a["checksum_u64"]!=pixels_b["checksum_u64"]
        second=first["native_second_frame"]
        assert second["original_wrapper"]=="0x126188"
        assert second["original_matcher_output"]["outer"]["byte_count"]==3*48
        assert len(second["original_converter_features"])==3
        assert len(second["original_detector_level_counts"])==3
        totals=[]
        for index, level in enumerate(second["original_matcher_output"]["levels"]):
            conv=second["original_converter_features"][index]
            # The shared hook labels converter callbacks globally: first\n            # extraction levels 0..2, second extraction callbacks 3..5.\n            # The native second output vector itself is indexed 0..2.\n            assert conv["level"]==index+3
            assert level["native_converter_count"]==conv["count"]
            assert level["output_bin_boundary_vector"]["byte_count"]==120
            bins=level["candidate_boundaries_i32"]
            assert len(bins)==30
            assert bins==sorted(bins)
            f=level["output_feature_vector"]
            if conv["count"]:
                assert f["classification"]=="bounded"
                assert f["byte_count"]==conv["count"]*64
                permutation=level["original_converter_permutation"]
                assert sorted(permutation)==list(range(conv["count"]))
            else:
                assert f["byte_count"]==0
                assert bins==[-1]*30
            totals.append(conv["count"])
        assert totals[0]>0, (name,"second original detector extracted zero features")
        matches=first["native_distinct_frame_matches"]
        assert len(matches)==2
        forward,reverse=matches
        assert [forward["source"],forward["target"]]==["original","shifted_x_plus_1"]
        assert [reverse["source"],reverse["target"]]==["shifted_x_plus_1","original"]
        for record_set in matches:
            assert record_set["original_native_matcher"]=="0x1263f0"
            assert record_set["record_stride_bytes"]==20
            assert record_set["coordinates_verified_against_original_native_vectors"]
            assert record_set["count"]==len(record_set["records_u32"])
            assert 0<=record_set["count"]<=record_set["source_native_feature_count"]
            assert record_set["source_native_feature_count"]>0
            assert record_set["target_native_feature_count"]>0
            for row in record_set["records_u32"]:
                assert len(row)==5
                ssd=struct.unpack("<f",struct.pack("<I",row[4]))[0]
                assert math.isfinite(ssd) and ssd>=0
        indexed=first["native_indexed_distinct_frame_matches"]
        assert len(indexed)==2
        r=first["native_second_index_rosette"]
        assert r["original_native_method"]=="0x3450dc"
        assert r["original_provider_count"]==2
        assert r["original_camera_vector"][1]-r["original_camera_vector"][0]==16
        assert r["original_pose_vector"][1]-r["original_pose_vector"][0]==72
        assert len(set(r["original_camera_pointers"]))==2
        assert len(r["camera_words_f32"])==2
        assert r["camera_words_f32"][0]==r["camera_words_f32"][1]
        assert len(r["original_pose_words_u32"])==2
        assert r["original_pose_words_u32"][0]==r["original_pose_words_u32"][1]
        assert len(r["original_world_rays"])==2
        for rays in r["original_world_rays"]:
            assert rays["ray0_bits"]==rays["ray1_bits"]
            assert any(x != 0 for x in rays["ray0_bits"])
        assert [[x["source_image_index"],x["target_image_index"]] for x in indexed]==[[0,1],[1,0]]
        for legacy,actual in zip(matches,indexed):
            assert actual["original_native_matcher"]=="0x1263f0"
            assert actual["record_stride_bytes"]==20
            assert actual["coordinates_verified_against_original_native_vectors"]
            assert actual["count"]==len(actual["records_u32"])==legacy["count"]
            assert actual["records_u32"]==legacy["records_u32"]
        results.append({
            "name":name,
            "first_original_features":[c["count"] for c in first["native_converter_features"]],
            "second_original_features":totals,
            "forward_original_matches":forward["count"],
            "reverse_original_matches":reverse["count"],
            "forward_nonzero_ssd":sum(v[4]!=0 for v in forward["records_u32"]),
            "reverse_nonzero_ssd":sum(v[4]!=0 for v in reverse["records_u32"]),
            "native_camera_index_pairs":[[0,1],[1,0]],
            "index1_exact_0_0_match_equivalence":True
        })
    print("CHECKPOINT255_DISTINCT_NATIVE_MATCHER_VALIDATED",json.dumps(results))
    return results

if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("usage: validate_distinct_matcher.py checkpoint255-original.log")
    run(sys.argv[1])
