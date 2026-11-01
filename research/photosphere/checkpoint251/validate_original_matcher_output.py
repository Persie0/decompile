"""Validate original AddImage caller-owned matcher output without invented features."""
import hashlib
import json
import struct
import sys
from pathlib import Path

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
START="CHECKPOINT251_NATIVE_ADDIMAGE_FEATURE_BEGIN"
END="CHECKPOINT251_NATIVE_ADDIMAGE_FEATURE_END"

def load(path):
    s=Path(path).read_text()
    if START in s:
        s=s.split(START,1)[1].split(END,1)[0].strip()
    return json.loads(s)

def validate(data):
    assert data["elf_sha256"]==SHA
    assert len(data["cases"])==2
    results=[]
    for case,expected in zip(data["cases"],(9,47)):
        counts=[x["count"] for x in case["native_converter_features"]]
        assert counts==[expected,0,0]
        assert case["native_addimage_wrapper_return"]
        assert case["terminated_at"]=="0x11d9cc"
        out=case["native_original_matcher_output"]
        assert out["output_pointer"]==case["original_feature_wrapper_args"]["x4"]
        assert out["outer"]["classification"]=="bounded"
        assert out["outer"]["byte_count"]==144
        assert len(out["levels"])==3
        summary=[]
        for level in out["levels"]:
            raw=bytes.fromhex(level["record_hex"])
            assert len(raw)==48
            f=level["output_feature_vector"]
            b=level["output_bin_boundary_vector"]
            for offset,v in ((0,f),(24,b)):
                triple=struct.unpack_from("<3Q",raw,offset)
                assert triple==(v["begin"],v["end"],v["capacity"])
                assert v["classification"] in ("empty","bounded")
                if v["classification"]=="bounded":
                    content=bytes.fromhex(v["raw_hex"])
                    assert len(content)==v["byte_count"]
                    assert hashlib.sha256(content).hexdigest()==v["sha256"]
            decoded=level.get("decoded_stride64_features")
            if decoded is not None:
                assert len(decoded)==level["feature_count_stride64"]
                for record in decoded:
                    assert len(bytes.fromhex(record["raw_hex"]))==64
                if level["original_converter_permutation"] is not None:
                    permutation=level["original_converter_permutation"]
                    assert sorted(permutation)==list(range(len(decoded)))
                    assert len(permutation)==level["native_converter_count"]
            bins=level.get("candidate_boundaries_i32")
            if bins is not None:
                assert len(bins)==level["candidate_boundary_count_int32"]
            summary.append({
                "level":level["level"],
                "original_converter_count":level["native_converter_count"],
                "retained_feature_bytes":f["byte_count"],
                "retained_stride64_count":level.get("feature_count_stride64"),
                "exact_original_permutation":level.get("original_converter_permutation"),
                "original_boundary_int32_count":level.get("candidate_boundary_count_int32"),
                "boundaries":bins,
            })
        results.append({"name":case["name"],"outputs":summary})
    return results

if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("usage: python validate_original_matcher_output.py <original log|json>")
    print("CHECKPOINT251_OUTPUT_VALIDATED",json.dumps(validate(load(sys.argv[1]))))
