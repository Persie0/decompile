#!/usr/bin/env python3
"""Re-run bounded native oracles and check numerical Rust fixture provenance."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fixture-dir", type=Path)
    args = parser.parse_args()
    jobs = [
        (HERE.parent / "checkpoint188/native_builder_corpus.py", None),
        (HERE.parent / "checkpoint188/native-builder-review.py", None),
        (HERE / "native_collapse_corpus.py", None),
        (HERE / "native_3269ac_extreme_probe.py", "native-3269ac-extreme.json"),
        (HERE / "native_expand_extreme_probe.py", "native-expand-extreme.json"),
        (HERE / "final-render-camera-owner.py", None),
        (HERE / "mode2-output-camera-owner.py", None),
        (HERE / "native-high-loop-blender-probe.py", None),
    ]
    completed = []
    for script, output in jobs:
        run = subprocess.run([sys.executable, str(script)], cwd=ROOT,
                             check=True, capture_output=True, text=True)
        if output:
            json.loads(run.stdout)
            (HERE / output).write_text(run.stdout)
        completed.append(str(script.relative_to(ROOT)))

    native = json.loads((HERE.parent / "checkpoint188/native-builder-cases.json").read_text())
    expected_builder = []
    for case in native["cases"]:
        expected_builder.append({
            "source_width": case["source_size"][0],
            "source_height": case["source_size"][1],
            "source_stride_bytes": case["source_row_stride_bytes"],
            "levels": case["builder_levels_argument"],
            "source_pixels": case["source_pixels"],
            "base_residual_i8": case["base_plane_final_signed_i8_rows"],
            "level_planes": [{"slot": plane["slot"], "width": plane["size"][0],
                              "height": plane["size"][1], "pixels_i16": plane["pixels_signed_i16"]}
                             for plane in case["generated_i16_planes"]],
        })
    raw = json.loads((HERE / "native-3269ac-extreme.json").read_text())
    expected_expansion = [{
        "name": case["name"], "source_width": case["child_shape"][0],
        "source_height": case["child_shape"][1],
        "destination_width": case["parent_shape"][0],
        "destination_height": case["parent_shape"][1],
        "source_i16": case["source"], "expanded_i16": case["recovered_predictor_i16"],
    } for case in raw["cases"]]
    collapse = json.loads((HERE / "native-collapse-cases.json").read_text())
    expected_collapse = [{
        "width": case["source_width"], "height": case["source_height"],
        "level_count": case["level_count"], "wrap_edges": mode["mode"] == "special",
        "source_pattern": "(37*x+59*y+13)&255",
        "expected_bytes": list(bytes.fromhex(mode["final_image"]["bytes_hex"])),
    } for case in collapse["cases"] for mode in case["modes"]]
    assert len(expected_builder) == 9 and len(expected_expansion) == 12
    for case in raw["cases"]:
        assert case["exact_reference_match"] and not case["invalid_memory"]
        assert case["native_return_pc"] == case["expected_return_pc"] == "0x70000000"
        assert case["entry_hits"] == 1
    fixture_hashes = {}
    if args.fixture_dir:
        for name, expected in [("native_source_pyramid.json", expected_builder),
                               ("native_expand_source.json", expected_expansion),
                               ("native_pyramid_collapse.json", expected_collapse)]:
            path = args.fixture_dir / name
            contents = path.read_bytes()
            data = json.loads(contents)
            assert data["cases"] == expected, name
            assert data["elf_sha256"] == native["elf_sha256"], name
            fixture_hashes[name] = hashlib.sha256(contents).hexdigest()
    result = {
        "elf_sha256": native["elf_sha256"], "native_commands_passed": completed,
        "whole_builder_cases": len(expected_builder),
        "whole_builder_base_pixels": sum(c["source_width"] * c["source_height"] for c in expected_builder),
        "whole_builder_i16_planes": native["compared_i16_plane_count"],
        "whole_builder_i16_pixels": native["compared_i16_pixel_count"],
        "full_residual_expansion_cases": len(expected_expansion),
        "expansion_i16_pixels": sum(c["destination_width"] * c["destination_height"] for c in expected_expansion),
        "independent_axis_crops": [[0, 0], [1, 0], [0, 1], [1, 1]],
        "whole_collapse_cases": len(expected_collapse),
        "whole_collapse_output_bytes": sum(len(c["expected_bytes"]) for c in expected_collapse),
        "rust_fixture_sha256": fixture_hashes,
        "limits": "Numerical fixture provenance and bounded native probes; run Rust separately. No production YUV or original-device parity claim.",
    }
    (HERE / "port-fixture-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
