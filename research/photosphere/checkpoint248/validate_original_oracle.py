#!/usr/bin/env python3
"""Validate original AddImage-owned features against independently executed original extractor.

Both files contain output from the pinned original ARM64 liblightcycle.so;
this test proves cross-entry consistency for synthetic grayscale, not device parity.
"""
import json
import struct
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
JOIN=ROOT/"research/photosphere/checkpoint248/native-addimage-full-feature-oracle.json"
BASE=ROOT/"research/photosphere/checkpoint244/native-full-converter-oracle.json"

def bits(x):
    return struct.unpack("<I",struct.pack("<f",x))[0]

def validate():
    joined=json.loads(JOIN.read_text())
    standalone=json.loads(BASE.read_text())
    assert joined["elf_sha256"]==standalone["elf_sha256"]==SHA
    assert joined["entry"]=="0x11d570"
    assert joined["stop_before"]=="0x3a2784"
    assert len(joined["cases"])==2
    independent={tuple(c["source_dimensions"]):c for c in standalone["cases"]}
    checked=0
    comparisons=[]
    for case in joined["cases"]:
        shape=case["synthetic_pixels"]["shape"]
        ref=independent[tuple(shape)]
        assert case["terminated_at"]=="0x3a2784"
        assert case["original_wrapper_entered"]
        assert case["original_extractor_entry_args"]["x0"]==case["native_processor_extractor"]
        assert len(case["rosette_native_clones"])==2
        assert case["native_pyramid_dimensions"]==ref["pyramid_dimensions"]
        assert case["native_detector_level_counts"]==ref["native_keypoint_counts"]
        observed=case["native_converter_features"]
        assert len(observed)==len(ref["converter_outputs"])==3
        for level,(actual,expected) in enumerate(zip(observed,ref["converter_outputs"])):
            assert actual["level"]==level
            assert actual["count"]==expected["feature_count"]==len(actual["features"])
            for index,(a,e) in enumerate(zip(actual["features"],expected["features"])):
                assert a["xy_bits"]==list(map(bits,e["xy"])),(case["name"],level,index,"xy")
                assert a["direction_bits"]==e["direction_bits"],(case["name"],level,index,"direction")
                assert a["descriptor"]==e["descriptor"],(case["name"],level,index,"descriptor")
                checked+=1
        comparisons.append({"shape":shape,"detector":case["native_detector_level_counts"],
                            "converted":[x["count"] for x in observed]})
    assert checked==56
    return {"verified_original_feature_records":checked,"cases":comparisons}

if __name__=="__main__":
    print(json.dumps(validate(),sort_keys=True))
