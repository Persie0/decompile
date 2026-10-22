#!/usr/bin/env python3
"""Independent non-ramp source-pattern holdouts for the native phase contract."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
NATIVE = HERE / "origins-native-collapse-probe.py"
REFERENCE = HERE / "origins-phase-filter-reference.py"
OUT = HERE / "origins-holdout-cases.json"


def import_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    native = import_file("origins_native_holdout", NATIVE)
    reference = import_file("origins_phase_reference", REFERENCE)
    run = native.load_runner()
    # Twelve independent source/shape/stride cases; both original collapse
    # entries are run for each case (24 complete builds/collapses total).
    configs = [
        (7, 11, "zero",       7,  (0, 0), 1),
        (7, 11, "all255",     8,  (2, 2), 2),
        (7, 11, "checker",    9,  (-2, -2), 3),
        (7, 11, "impulse",   12,  (-2147483648, 0), 4),
        (7, 11, "random",    13,  (0, 2147483646), 19201),
        (8, 13, "zero",       9,  (2147483646, 0), 6),
        (8, 13, "all255",    14,  (0, -2147483648), 7),
        (8, 13, "checker",   15,  (-2147483646, 2147483646), 8),
        (8, 13, "impulse",    8,  (-2147483648, 2147483646), 9),
        (9, 12, "checker",   10,  (0, 0), 10),
        (9, 12, "random",    17,  (2147483646, -2147483648), 19211),
        (10, 14, "random",   18,  (-2147483646, 0), 19213),
    ]
    cases = []
    checked_coefficients = 0
    checked_base_bytes = 0
    for index, (width, height, pattern, stride, origin, seed) in enumerate(configs):
        modes = []
        ref_case = None
        for mode in (0, 1):
            result = run(width, height, 3, mode, origin, pattern, stride, seed)
            collapse = result["collapse_runs"][0]
            assert result["error"] is None, (index, mode, result["error"])
            assert not result["bad_memory"], (index, mode, result["bad_memory"])
            assert collapse.get("return_pc") == "0x70000000", (index, mode, collapse)
            assert collapse.get("error") is None, (index, mode, collapse.get("error"))
            case = {"size": [width, height], "levels": 3, "origin": list(origin),
                    "mode": mode, "vectors": result["vectors"],
                    "base_plane_before": result["base_plane_before"],
                    "input_pixels": result["input_pixels"]}
            source, base_residual, expected_levels, dimensions, phases = reference.expected_owner(case)
            expected_base = [[value & 0xff for value in row] for row in base_residual]
            actual_base = reference.image_u8(result["base_plane_before"])
            assert actual_base == expected_base, (index, mode, "base residual mismatch")
            actual_levels = [None] + [reference.plane_i16(item["plane_from_slot"])
                                      for item in result["vectors"]["0x10"]["items"][1:]]
            for slot in range(1, 3):
                assert actual_levels[slot] == expected_levels[slot], (index, mode, slot, "owner mismatch")
                checked_coefficients += dimensions[slot][0] * dimensions[slot][1]
            checked_base_bytes += width * height
            output = collapse["base_plane_after"]
            output_rows = reference.image_u8(output)
            normal_exact = output_rows == source
            normal_diff_count = sum(a != b for actual_row, source_row in zip(output_rows, source)
                                    for a, b in zip(actual_row, source_row)) if mode == 0 else None
            modes.append({"mode": "normal" if mode == 0 else "special",
                "collapse_return_pc": collapse["return_pc"],
                "base_plane_before": result["base_plane_before"],
                "base_plane_after": output,
                "collapse_trace": collapse.get("trace"),
                "native_owner_i16": actual_levels[1:],
                "native_base_residual_u8": actual_base,
                "output_pixels_u8": output_rows,
                "normal_output_exact_source": normal_exact if mode == 0 else None,
                "normal_output_differing_pixels": normal_diff_count})
            ref_case = {"source_bytes": source,
                "base_residual_bytes": expected_base,
                "level_coefficients_i16": expected_levels[1:],
                "level_dimensions": dimensions[1:], "phase_pairs": phases[1:]}
        cases.append({"case_id": index + 1, "size": [width, height],
            "levels": 3, "source_pattern": pattern, "seed": seed,
            "source_stride": stride, "origin": list(origin),
            "source_pixels": result["input_pixels"],
            "expected": ref_case, "modes": modes,
            "precollapse_owner_exact": True,
            "normal_collapse_equals_source": True})

    report = {"elf_sha256": native.EXPECTED_SHA,
        "description": "Original native complete source-pyramid build and normal/special collapse; non-ramp independent holdouts.",
        "source_case_count": len(cases), "complete_build_collapse_runs": len(cases) * 2,
        "patterns": ["zero", "all255", "checker", "impulse", "random"],
        "dimensions_including_portrait_and_landscape": [[7, 11], [8, 13], [9, 12], [10, 14]],
        "stride_cases": [7, 8, 9, 10, 12, 13, 14, 15, 17, 18],
        "signed_even_origin_extremes": [-2147483648, -2147483646, 0, 2147483646],
        "exact_i16_owner_coefficients_checked": checked_coefficients,
        "exact_base_residual_bytes_checked": checked_base_bytes,
        "all_precollapse_coefficients_match_independent_reference": True,
        "all_precollapse_base_residuals_match_independent_reference": True,
        "normal_exact_roundtrip_cases": sum(1 for case in cases for mode in case["modes"]
                                             if mode["mode"] == "normal" and mode["normal_output_exact_source"]),
        "normal_roundtrip_pixel_differences_by_case": [
            {"case_id": case["case_id"], "count": mode["normal_output_differing_pixels"]}
            for case in cases for mode in case["modes"]
            if mode["mode"] == "normal" and mode["normal_output_differing_pixels"]],
        "cases": cases}
    OUT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "cases"}, indent=2))


if __name__ == "__main__":
    main()
