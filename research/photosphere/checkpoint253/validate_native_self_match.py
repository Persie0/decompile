"""Checkpoint253: validate real native 0x1263f0 identical-feature matcher call."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "checkpoint251"))
from validate_original_matcher_output import validate

if len(sys.argv)!=2:
    raise SystemExit("usage: python validate_native_self_match.py <checkpoint253-original.log>")

text=Path(sys.argv[1]).read_text()
begin="CHECKPOINT253_NATIVE_ADDIMAGE_FEATURE_BEGIN"
end="CHECKPOINT253_NATIVE_ADDIMAGE_FEATURE_END"
assert begin in text and end in text, "missing original native result markers"
data=json.loads(text.split(begin,1)[1].split(end,1)[0].strip())
original=validate(data)
summary=[]
for case, old in zip(data["cases"], original):
    assert case["name"]==old["name"]
    value=case["native_identical_input_match"]
    assert "error" not in value, (case["name"],value)
    assert value["call"]=="0x1263f0"
    assert value["kind"]=="identical_native_extracted_first_frame"
    count=value["record_count"]
    assert isinstance(count,int) and 0<=count<=sum(
        level["count"] for level in case["native_converter_features"]
    )
    assert value["output_end"]-value["output_begin"] == count*20
    raw=bytes.fromhex(value["record_bytes_hex"])
    assert len(raw)==count*20
    assert len(value["record_words_u32"])==count
    summary.append({"name":case["name"],"native_match_records":count,
                    "native_return_x0":value["native_return_x0"]})
print("CHECKPOINT253_NATIVE_SELF_MATCH_VALIDATED",json.dumps(summary))
