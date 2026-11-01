"""Validate checkpoint250 original-code retained-vector snapshot.

Pass an original native probe log or extracted JSON as argv[1]. This is a
structural/provenance validator; it does NOT prove sorted feature equality,
Android/Bionic libm rounding, or matching parity.
"""
import hashlib
import json
import struct
import sys
from pathlib import Path

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
START = "CHECKPOINT250_NATIVE_ADDIMAGE_FEATURE_BEGIN"
END = "CHECKPOINT250_NATIVE_ADDIMAGE_FEATURE_END"


def load(path):
    text = Path(path).read_text()
    if START in text:
        text = text.split(START, 1)[1].split(END, 1)[0].strip()
    return json.loads(text)


def verify(data):
    assert data["elf_sha256"] == SHA
    assert len(data["cases"]) == 2
    results = []
    for case, count in zip(data["cases"], (9, 47)):
        assert case["native_addimage_wrapper_return"]
        assert case["terminated_at"] == "0x11d9cc"
        assert case["native_extractor_scheduler_done"]
        assert [v["count"] for v in case["native_converter_features"]] == [count, 0, 0]
        assert len(case["original_imported_hypotf_calls"]) == count
        state = case["native_retained_feature_state"]
        outer = state["outer"]
        assert outer["classification"] == "bounded_candidate_vector"
        assert outer["byte_count"] == 72
        assert outer["record_count"] == len(state["records"]) == 1
        assert outer["begin"] + outer["byte_count"] == outer["end"]
        assert outer["capacity"] >= outer["end"]
        assert state["owner"]["byte_count"] == 8
        assert state["owner_first_record_ptr"] == state["allocated_record_ptr"]
        assert state["allocated_record_ptr"] == case["feature_malloc_ptr"]
        slots = []
        for record in state["records"]:
            raw = bytes.fromhex(record["raw_hex"])
            assert len(raw) == 72
            assert list(struct.unpack("<9Q", raw)) == record["words64"]
            assert len(record["opaque_subrecords"]) == 3
            for offset, sub in zip((0, 24, 48), record["opaque_subrecords"]):
                assert sub["offset"] == offset
                assert [sub["begin"], sub["end"], sub["capacity"]] == list(
                    struct.unpack_from("<3Q", raw, offset))
                status = sub["classification"]
                assert status in ("bounded_candidate_vector", "empty",
                                  "not_confirmed_vector", "unreadable_candidate_vector")
                match_count = 0
                if status == "bounded_candidate_vector" and sub["byte_count"]:
                    payload = bytes.fromhex(sub["payload_hex"])
                    assert len(payload) == sub["byte_count"]
                    assert hashlib.sha256(payload).hexdigest() == sub["payload_sha256"]
                    # Diagnostic only: test for contiguous original XY+direction
                    # f32 words, without assuming an unproved native feature stride.
                    for level in case["native_converter_features"]:
                        for feature in level["features"]:
                            key = struct.pack("<4I", *(feature["xy_bits"] +
                                                       feature["direction_bits"]))
                            if key in payload:
                                match_count += 1
                slots.append({"offset": offset, "state": status,
                              "bytes": sub.get("byte_count"),
                              "exact_xy_direction_occurrences": match_count})
        results.append({"name": case["name"], "native_converted_features": count,
                        "outer_record_bytes": outer["byte_count"], "opaque_slots": slots})
    return results


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python validate_native_state.py <checkpoint250-original.log|json>")
    print("CHECKPOINT250_RETAINED_VALIDATION", json.dumps(verify(load(sys.argv[1]))))
