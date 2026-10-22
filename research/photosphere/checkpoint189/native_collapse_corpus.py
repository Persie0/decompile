#!/usr/bin/env python3
"""Run the original ELF collapse entries and validate dispatch/output joins."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROBE = HERE / "native_collapse_probe.py"
ELF = HERE.parents[1] / "native" / "liblightcycle.so"
OUT = HERE / "native-collapse-cases.json"
EXPECTED_SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
RET = "0x70000000"

actual_sha = hashlib.sha256(ELF.read_bytes()).hexdigest()
assert actual_sha == EXPECTED_SHA, actual_sha
run = subprocess.run([sys.executable, str(PROBE)], check=True, capture_output=True, text=True)
results = json.loads(run.stdout)

def hits(trace, pc):
    return sum(item["pc"] == hex(pc) for item in trace)

def read_i16_rows(view):
    raw = bytes.fromhex(view["bytes"])
    stride = view["stride"]
    return [[int.from_bytes(raw[y * stride + 2*x:y * stride + 2*x + 2], "little", signed=True)
             for x in range(view["w"])] for y in range(view["h"])]

def q15(value):
    return wrap_i16((value + 0x4000) >> 15)

def wrap_i16(value):
    return ((value + 0x8000) & 0xffff) - 0x8000

def expand_i16(source):
    """Complete residual/collapse interpolation; 0x3a32a0 alone is sparse."""
    h, w = len(source), len(source[0])
    horizontal = []
    for row in source:
        out = [q15(0x7333*row[0] + 0x0ccd*row[1])]
        for x in range(w - 1):
            out.append(wrap_i16((row[x] + row[x+1] + 1) >> 1))
            if x + 1 < w - 1:
                center = x + 1
                out.append(q15(0x6666*row[center] + 0x0ccd*(row[center-1] + row[center+1])))
        out.append(q15(0x7333*row[-1] + 0x0ccd*row[-2]))
        horizontal.append(out)
    vertical = [[0 for _ in range(2*w-1)] for _ in range(2*h-1)]
    for x in range(2*w-1):
        vertical[0][x] = q15(0x7333*horizontal[0][x] + 0x0ccd*horizontal[1][x])
        for y in range(h - 1):
            vertical[2*y+1][x] = wrap_i16((horizontal[y][x] + horizontal[y+1][x] + 1) >> 1)
            if y + 1 < h - 1:
                center = y + 1
                vertical[2*center][x] = q15(0x6666*horizontal[center][x] + 0x0ccd*(horizontal[center-1][x] + horizontal[center+1][x]))
        vertical[-1][x] = q15(0x7333*horizontal[-1][x] + 0x0ccd*horizontal[-2][x])
    return vertical

cases = []
for i in range(0, len(results), 2):
    normal, special = results[i:i + 2]
    assert normal["source"] == special["source"]
    assert normal["levels"] == special["levels"]
    width, height = normal["source"]
    levels = normal["levels"]
    pair = []
    for result, mode, entry in ((normal, "normal", 0x32b348), (special, "special", 0x32cb18)):
        assert result["error"] is None
        assert result["component_direct"].get("error") is None
        collapse = result["collapse_runs"][0]
        assert collapse["error"] is None
        assert collapse["entry"] == hex(entry)
        assert collapse["return_pc"] == RET, collapse
        trace = collapse["trace"]
        assert hits(trace, entry) == 1
        assert hits(trace, 0x32b438) == 1
        assert hits(trace, 0x32bf50) == max(0, levels - 2)
        assert hits(trace, 0x32cc34) == (2 * (levels - 1) if mode == "special" else 0)
        if mode == "special":
            assert all(item["x2_view"]["w"] and item["x2_view"]["h"] for item in trace if item["pc"] == "0x32cc34")
        pixels = bytes.fromhex(result["base_descriptor"]["bytes"])
        assert len(pixels) == width * height
        upsample_joins = []
        for call in (item for item in trace if item["pc"] == "0x32bf50"):
            before = call["x2_image"]
            after = next(item["destination"] for item in collapse["phase_results"]
                         if item["destination"]["data"] == before["data"] and item["destination"]["w"] == before["w"])
            source_plane = read_i16_rows(call["x1_image"])
            destination_before = read_i16_rows(before)
            destination_after = read_i16_rows(after)
            expanded = expand_i16(source_plane)
            expected = [[max(-32767, min(32767, destination_before[y][x] + expanded[y][x]))
                         for x in range(before["w"])] for y in range(before["h"])]
            assert expected == destination_after, (width, height, mode, before["w"], before["h"])
            upsample_joins.append({
                "source_shape": [call["x1_image"]["w"], call["x1_image"]["h"]],
                "destination_shape": [before["w"], before["h"]],
                "expanded_plane_matches_destination_delta": True,
                "source_i16_rows": source_plane,
                "destination_before_i16_rows": destination_before,
                "destination_after_i16_rows": destination_after,
            })
        pair.append({
            "mode": mode,
            "entry": hex(entry),
            "return_pc": collapse["return_pc"],
            "native_hits": {
                "entry": hits(trace, entry),
                "upsample_add_0x32bf50": hits(trace, 0x32bf50),
                "final_quantize_0x32b438": hits(trace, 0x32b438),
                "edge_pass_0x32cc34": hits(trace, 0x32cc34),
            },
            "edge_views": [
                {"level_index": int(item["x1"], 16), "width": item["x2_view"]["w"], "height": item["x2_view"]["h"], "stride_bytes": item["x2_view"]["stride"]}
                for item in trace if item["pc"] == "0x32cc34"
            ],
            "upsample_joins": upsample_joins,
            "final_image": {"width": width, "height": height, "bytes_hex": pixels.hex()},
        })
    a = bytes.fromhex(normal["base_descriptor"]["bytes"])
    b = bytes.fromhex(special["base_descriptor"]["bytes"])
    changed = [j for j, (x, y) in enumerate(zip(a, b)) if x != y]
    cases.append({
        "source_width": width,
        "source_height": height,
        "level_count": levels,
        "normal_vs_special_changed_pixels": len(changed),
        "normal_vs_special_changed_bounds": None if not changed else {
            "x_min": min(j % width for j in changed),
            "x_max": max(j % width for j in changed),
            "y_min": min(j // width for j in changed),
            "y_max": max(j // width for j in changed),
        },
        "modes": pair,
    })

doc = {
    "elf_sha256": actual_sha,
    "probe": PROBE.name,
    "dispatch": {
        "normal_entry": "0x32b348",
        "special_entry": "0x32cb18",
        "shared_upsample_add": "0x32bf50",
        "final_byte_reconstruction": "0x32b438",
        "special_edge_helper": "0x32cc34",
        "normal_upsample_calls_for_N_levels": "max(0,N-2)",
        "special_edge_helper_calls_for_N_levels": "2*(N-1)",
    },
    "cases": cases,
}
OUT.write_text(json.dumps(doc, indent=2) + "\n")
print(json.dumps({
    "elf_sha256": actual_sha,
    "cases": [{"shape": [c["source_width"], c["source_height"]], "levels": c["level_count"], "changed": c["normal_vs_special_changed_pixels"]} for c in cases],
    "output": OUT.name,
}, indent=2))
