#!/usr/bin/env python3
"""Derive phase-aware owner planes without native code and compare all cases."""
import hashlib
import json
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORPUS = HERE / "origins-native-collapse-cases.json"
OUT = HERE / "origins-phase-reference-fixtures.json"


def s16(value):
    value &= 0xFFFF
    return value - 0x10000 if value >= 0x8000 else value


def q15(value):
    return s16((value + 0x4000) >> 15)


def q4_line(samples, center):
    weights = (1, 4, 6, 4, 1)
    last = len(samples) - 1
    total = sum(weight * samples[max(0, min(last, center + offset))]
                for offset, weight in zip((-2, -1, 0, 1, 2), weights))
    return (total + 8) >> 4


def reduce_plane(source, out_w, out_h, byte_domain=False):
    src_h, src_w = len(source), len(source[0])
    horizontal = []
    for row in source:
        values = [q4_line(row, x * 2) for x in range(out_w)]
        horizontal.append([max(0, min(255, value)) if byte_domain else s16(value)
                           for value in values])
    output = []
    for y in range(out_h):
        row = []
        for x in range(out_w):
            column = [horizontal[yy][x] for yy in range(src_h)]
            value = q4_line(column, y * 2)
            row.append(max(0, min(255, value)) if byte_domain else s16(value))
        output.append(row)
    return output


def expand(source):
    h, w = len(source), len(source[0])
    horizontal = []
    for row in source:
        result = [q15(0x7333 * row[0] + 0x0CCD * row[1])]
        for x in range(w - 1):
            result.append(s16((row[x] + row[x + 1] + 1) >> 1))
            if x + 1 < w - 1:
                center = x + 1
                result.append(q15(0x6666 * row[center]
                                  + 0x0CCD * (row[center - 1] + row[center + 1])))
        result.append(q15(0x7333 * row[-1] + 0x0CCD * row[-2]))
        horizontal.append(result)
    result = [[0] * (2 * w - 1) for _ in range(2 * h - 1)]
    for x in range(2 * w - 1):
        result[0][x] = q15(0x7333 * horizontal[0][x] + 0x0CCD * horizontal[1][x])
        for y in range(h - 1):
            result[2 * y + 1][x] = s16((horizontal[y][x] + horizontal[y + 1][x] + 1) >> 1)
            if y + 1 < h - 1:
                center = y + 1
                result[2 * center][x] = q15(0x6666 * horizontal[center][x]
                    + 0x0CCD * (horizontal[center - 1][x] + horizontal[center + 1][x]))
        result[-1][x] = q15(0x7333 * horizontal[-1][x] + 0x0CCD * horizontal[-2][x])
    return result


def image_u8(image):
    raw = bytes.fromhex(image["bytes"])
    return [list(raw[y * image["stride"]:y * image["stride"] + image["w"]])
            for y in range(image["h"])]


def image_i16(image):
    raw = bytes.fromhex(image["bytes"])
    return [[struct.unpack_from("<h", raw, y * image["stride"] + 2 * x)[0]
             for x in range(image["w"])] for y in range(image["h"])]


def plane_i16(plane):
    raw = bytes.fromhex(plane["bytes"])
    return [[struct.unpack_from("<h", raw, y * plane["stride"] + 2 * x)[0]
             for x in range(plane["w"])] for y in range(plane["h"])]


def allocate_view(width, height, phase, view):
    out = [[0] * width for _ in range(height)]
    px, py = phase
    for y, row in enumerate(view):
        out[py + y][px:px + len(row)] = row
    if px:
        for y in range(height):
            out[y][0] = out[y][1]
    if py:
        out[0] = out[1].copy()
    return out


def expected_owner(case):
    width, height = case["size"]
    levels = case["levels"]
    phases = [list(struct.unpack("<ii", bytes.fromhex(item["raw"])))
              for item in case["vectors"]["0x58"]["items"]]
    dimensions = [[width, height]]
    for slot in range(1, levels):
        prev_w, prev_h = dimensions[-1]
        px, py = phases[slot]
        dimensions.append([prev_w // 2 + 1 + px, prev_h // 2 + 1 + py])

    source = case.get("input_pixels")
    if source is None:
        source = [[(37 * x + 59 * y + 13) & 255 for x in range(width)]
                  for y in range(height)]
    assert len(source) == height and all(len(row) == width for row in source)
    predictions = [None] * levels
    for slot in range(1, levels):
        prev_w, prev_h = dimensions[slot - 1]
        px, py = phases[slot]
        out_w, out_h = prev_w // 2 + 1, prev_h // 2 + 1
        source_plane = source if slot == 1 else predictions[slot - 1]
        filtered = reduce_plane(source_plane, out_w, out_h, byte_domain=(slot == 1))
        if slot == 1:
            filtered = [[value * 128 for value in row] for row in filtered]
        predictions[slot] = allocate_view(dimensions[slot][0], dimensions[slot][1],
                                          (px, py), filtered)

    expected_levels = [None] * levels
    expected_levels[levels - 1] = predictions[levels - 1]
    for slot in range(levels - 2, 0, -1):
        px, py = phases[slot + 1]
        child_w = dimensions[slot][0] // 2 + 1
        child_h = dimensions[slot][1] // 2 + 1
        child_view = [row[px:px + child_w]
                      for row in predictions[slot + 1][py:py + child_h]]
        expanded = expand(child_view)
        residual = case["vectors"]["0x10"]["items"][slot]["plane_from_slot"]
        # The native in-place residual is prediction minus expanded child,
        # narrowed modulo 2^16. Recompute from the pre-residual prediction.
        expected_levels[slot] = [[s16(predictions[slot][y][x] - expanded[y][x])
                                  for x in range(dimensions[slot][0])]
                                 for y in range(dimensions[slot][1])]

    # Base residual uses the Q7 phase-leading level-one view, expands into the
    # source-sized byte plane, rounds back to byte, then clamps to [-127,127].
    px, py = phases[1]
    view_w, view_h = dimensions[0][0] // 2 + 1, dimensions[0][1] // 2 + 1
    level1_view = [row[px:px + view_w] for row in predictions[1][py:py + view_h]]
    expanded = expand(level1_view)
    base_residual = [[max(-127, min(127, source[y][x] - ((expanded[y][x] + 127) >> 7)))
                      for x in range(width)] for y in range(height)]
    return source, base_residual, expected_levels, dimensions, phases


def main():
    corpus = json.loads(CORPUS.read_text())
    cases_out = []
    coefficient_count = 0
    for case in corpus["cases"]:
        source, base_residual, expected_levels, dims, phases = expected_owner(case)
        native_base = image_u8(case["base_plane_before"])
        native_levels = [None] + [plane_i16(item["plane_from_slot"])
                                  for item in case["vectors"]["0x10"]["items"][1:]]
        # Base residual bytes are an i8 representation in the native u8 plane.
        expected_base_bytes = [[value & 0xFF for value in row] for row in base_residual]
        assert native_base == expected_base_bytes, (case["size"], case["origin"], case["mode"], "base")
        for slot in range(1, case["levels"]):
            assert native_levels[slot] == expected_levels[slot], (
                case["size"], case["origin"], case["mode"], "level", slot)
            coefficient_count += dims[slot][0] * dims[slot][1]
        cases_out.append({"size": case["size"], "levels": case["levels"],
            "origin": case["origin"], "collapse_mode": case["mode"],
            "source_bytes": source, "base_residual_bytes": expected_base_bytes,
            "level_coefficients_i16": expected_levels[1:],
            "level_dimensions": dims[1:], "phase_pairs": phases[1:],
            "all_native_coefficients_exact": True})

    result = {"elf_sha256": corpus["elf_sha256"], "complete_native_cases": len(cases_out),
              "exact_i16_coefficients_checked": coefficient_count,
              "exact_base_residual_bytes_checked": sum(c["size"][0] * c["size"][1]
                                                        for c in corpus["cases"]),
              "phase_changes_filter_centers": False,
              "filter_centers": "2*k on both axes; phase selects leading output view only",
              "leading_margin": "copy first interior column then first interior row",
              "all_expected_owner_coefficients_match": True, "cases": cases_out}
    OUT.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "cases"}, indent=2))


if __name__ == "__main__":
    main()
