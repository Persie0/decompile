#!/usr/bin/env python3
"""Assert builder phase/extents and complete collapse numerics in corpus."""
import json
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORPUS = HERE / "origins-native-collapse-cases.json"


def trunc_half(value):
    return value // 2 if value >= 0 else -((-value) // 2)


def signed16(value):
    value &= 0xFFFF
    return value - 0x10000 if value >= 0x8000 else value


def q15(value):
    return signed16((value + 0x4000) >> 15)


def decode_i16(image):
    raw = bytes.fromhex(image["bytes"])
    stride = image["stride"]
    return [[struct.unpack_from("<h", raw, y * stride + 2 * x)[0]
             for x in range(image["w"])] for y in range(image["h"])]


def expand(source):
    h, w = len(source), len(source[0])
    horizontal = []
    for row in source:
        out = [q15(0x7333 * row[0] + 0x0CCD * row[1])]
        for x in range(w - 1):
            out.append(signed16((row[x] + row[x + 1] + 1) >> 1))
            if x + 1 < w - 1:
                c = x + 1
                out.append(q15(0x6666 * row[c] + 0x0CCD * (row[c - 1] + row[c + 1])))
        out.append(q15(0x7333 * row[-1] + 0x0CCD * row[-2]))
        horizontal.append(out)
    out_h, out_w = 2 * h - 1, 2 * w - 1
    output = [[0] * out_w for _ in range(out_h)]
    for x in range(out_w):
        output[0][x] = q15(0x7333 * horizontal[0][x] + 0x0CCD * horizontal[1][x])
        for y in range(h - 1):
            output[2 * y + 1][x] = signed16((horizontal[y][x] + horizontal[y + 1][x] + 1) >> 1)
            if y + 1 < h - 1:
                c = y + 1
                output[2 * c][x] = q15(0x6666 * horizontal[c][x] + 0x0CCD * (horizontal[c - 1][x] + horizontal[c + 1][x]))
        output[-1][x] = q15(0x7333 * horizontal[-1][x] + 0x0CCD * horizontal[-2][x])
    return output


def pairs(vector):
    return [list(struct.unpack("<ii", bytes.fromhex(item["raw"])))
            for item in vector["items"]]


def phase_model(origin, levels):
    aligned, phases = [origin], [[0, 0]]
    for _ in range(1, levels):
        half = [trunc_half(v) for v in aligned[-1]]
        phase = [v & 1 for v in half]
        aligned.append([v - p for v, p in zip(half, phase)])
        phases.append(phase)
    return aligned, phases


def verify_case(case):
    vectors = case["vectors"]
    aligned, phases = phase_model(case["origin"], case["levels"])
    assert pairs(vectors["0x40"]) == aligned
    assert pairs(vectors["0x58"]) == phases
    dims = [[case["size"][0], case["size"][1]]]
    for slot in range(1, case["levels"]):
        prev_w, prev_h = dims[-1]
        dims.append([prev_w // 2 + 1 + phases[slot][0],
                     prev_h // 2 + 1 + phases[slot][1]])
    observed = [None] + [[v["plane_from_slot"]["w"], v["plane_from_slot"]["h"]]
                         for v in vectors["0x10"]["items"][1:]]
    assert observed == [None] + dims[1:]

    phase_views = []
    build_returns = [j["return_view"] for j in case["builder_joins"]
                     if j["at"] == "0x3299fc"]
    assert len(build_returns) == case["levels"] - 1
    for slot, view in enumerate(build_returns, start=1):
        plane = vectors["0x10"]["items"][slot]["plane_from_slot"]
        px, py = phases[slot]
        expected_data = int(plane["data"], 16) + 2 * px + plane["stride"] * py
        assert int(view["data"], 16) == expected_data
        assert [view["w"], view["h"]] == [dims[slot - 1][0] // 2 + 1,
                                            dims[slot - 1][1] // 2 + 1]
        phase_views.append({"slot": slot, "allocated": dims[slot],
                            "view": [view["w"], view["h"]],
                            "leading_offset": [px, py],
                            "data_byte_offset": 2 * px + plane["stride"] * py})
    reductions = [call for call in case["reducer_calls"]
                  if call["pc"] in ("0x3a3a8c", "0x3a3b48")]
    assert len(reductions) == case["levels"] - 1
    for slot, call in enumerate(reductions, start=1):
        plane = vectors["0x10"]["items"][slot]["plane_from_slot"]
        px, py = phases[slot]
        assert [int(call["x2"], 16), int(call["x3"], 16)] == [px, py]
        assert [call["x1_view"]["w"], call["x1_view"]["h"]] == [
            dims[slot - 1][0] // 2 + 1, dims[slot - 1][1] // 2 + 1]
        assert int(call["x1_view"]["data"], 16) == (
            int(plane["data"], 16) + 2 * px + plane["stride"] * py)

    by_dest = {result["destination"]["data"]: result["destination"]
               for result in case["collapse"]["phase_results"]}
    joins = []
    for event in case["collapse"]["trace"]:
        if event["pc"] != "0x32bf50":
            continue
        src = decode_i16(event["x1_image"])
        before = decode_i16(event["x2_image"])
        slot = case["levels"] - 1 - len(joins)
        child_plane = vectors["0x10"]["items"][slot]["plane_from_slot"]
        px, py = phases[slot]
        assert int(event["x1_image"]["data"], 16) == (
            int(child_plane["data"], 16) + 2 * px + child_plane["stride"] * py)
        assert [event["x1_image"]["w"], event["x1_image"]["h"]] == [
            child_plane["w"] - px, child_plane["h"] - py]
        parent_plane = vectors["0x10"]["items"][slot - 1]["plane_from_slot"]
        assert event["x2_image"]["data"] == parent_plane["data"]
        assert [event["x2_image"]["w"], event["x2_image"]["h"]] == dims[slot - 1]
        after_img = by_dest[event["x2_image"]["data"]]
        after = decode_i16(after_img)
        full = expand(src)
        ph, pw = len(full), len(full[0])
        dh, dw = len(before), len(before[0])
        assert pw >= dw and ph >= dh
        expected = [[max(-32767, min(32767, before[y][x] + full[y][x]))
                     for x in range(dw)] for y in range(dh)]
        assert expected == after, (case["size"], case["origin"], case["mode"], dw, dh)
        joins.append({"child": [len(src[0]), len(src)], "parent": [dw, dh],
                      "expanded": [pw, ph], "trailing_crop": [pw - dw, ph - dh],
                      "source_slot": slot, "source_leading_offset": [px, py],
                      "top_left_crop_exact": True})

    assert case["builder_error"] is None
    assert not case["bad_memory"]
    assert case["collapse"]["error"] is None
    assert case["collapse"]["return_pc"] == "0x70000000"
    final = bytes.fromhex(case["base_plane_after"]["bytes"])
    if case["mode"] == 0:
        w, h = case["size"]
        source = bytes((37 * x + 59 * y + 13) & 255 for y in range(h) for x in range(w))
        assert final == source, (case["size"], case["origin"])
    return {"size": case["size"], "origin": case["origin"], "mode": case["mode"],
            "aligned_origins": aligned, "phase_pairs": phases, "level_dimensions": dims,
            "builder_phase_views": phase_views, "upsample_joins": joins,
            "normal_source_roundtrip": case["mode"] == 0}


def main():
    doc = json.loads(CORPUS.read_text())
    verified = [verify_case(case) for case in doc["cases"]]
    result = {"elf_sha256": doc["elf_sha256"], "verified_cases": len(verified),
              "all_phase_vectors_exact": True,
              "all_phase_adjusted_extents_exact": True,
              "all_native_upsample_add_deltas_match_reference": True,
              "all_normal_collapses_reproduce_source": True,
              "cases": verified}
    out = HERE / "origins-numeric-verification.json"
    out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "cases"}, indent=2))


if __name__ == "__main__":
    main()
