#!/usr/bin/env python3
"""Checkpoint243: trace original 128x96 detector tile scores and final radius5.

Uses exact checkpoint241 original native 0x39f0d8 region instrumentation,
not a reimplementation. The only mocked layers are original VM services
and the feature converter (never entered).
"""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"checkpoint241"))
import native_detector_region_trace as probe

class ExpandedArenaVM(probe.VM):
    def __init__(self):
        super().__init__()
        # Existing original-code VM uses a 2MiB scratch arena for tiny
        # probes. Expand host-only image allocator memory for larger cases.
        self.uc.mem_map(self.ns["ARENA"]+0x200000,0x1000000)

probe.VM=ExpandedArenaVM
case=probe.execute("noise_128x96",128,96)
assert case["detector_configuration"]["point_limit"]==3000
assert case["detector_configuration"]["radius"]==5
assert len(case["tile_crops"])==64
assert case["radius_call"]["radius"]==5
assert case["detector_return"]["keypoint_count"]==233
assert case["after_optional_radius"]["count"]==233
before=case["before_optional_radius"]
assert before["count"]==len(before["first"])
after=case["after_optional_radius"]
assert after["count"]==len(after["first"])
compact={
    "name":case["name"],"source_dimensions":case["source_dimensions"],
    "detector_configuration":case["detector_configuration"],
    "tile_crops":case["tile_crops"],
    "tile_region_trials":case["region_trials"],
    "score_helper_outputs":case["score_helper_outputs"],
    "pre_nms":before["first"],
    "post_nms":after["first"],
    "counts":[before["count"],after["count"]],
    "source":"Original pinned ARM64 native detector 0x39f0d8, checkpoint243 diagnostic",
}
Path("checkpoint243-noise128-native-regions.json").write_text(json.dumps(compact,indent=2)+"\n")
print("CHECKPOINT243_REGION_SUMMARY",case["name"],compact["counts"],
      [(i,reg["after_score"]["count"],reg["end"]["count"]) for i,reg in enumerate(case["region_trials"])
       if reg.get("after_score",{}).get("count",0)!=reg.get("end",{}).get("count",0)])
print("CHECKPOINT243_REGION_DIAGNOSTIC_BEGIN")
print(json.dumps(compact,separators=(",",":")))
print("CHECKPOINT243_REGION_DIAGNOSTIC_END")
