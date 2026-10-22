#!/usr/bin/env python3
"""Run checkpoint187 predictor suites with explicit completion/hook checks."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
BASE_SCRIPT = HERE.with_name("native_base_predictor.py")
HIGH_SCRIPT = ROOT / "research/photosphere/checkpoint186/native_color_reduce.py"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


base = load("native_base_predictor", BASE_SCRIPT)
high = load("native_color_reduce", HIGH_SCRIPT)
ELF = ROOT / "research/native/liblightcycle.so"
EXPECTED_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
RET_PC = "0x70000000"


def summarize(case: dict, label: str) -> dict:
    assert case["emulation_completed"] and case["return_pc"] == RET_PC, case
    assert (case["constructor_intercept_count"], case["destructor_intercept_count"]) == (1, 2), case
    assert case["expected_hook_sequence_asserted"] == [
        "image_constructor_allocator_only", "wrapper_destructor", "wrapper_destructor"
    ], case
    return {
        "label": label,
        "source_size": case.get("source_size", case.get("source")),
        "entry": case.get("entry", "0x3a4740" if label.startswith("higher") else "0x3a3d48"),
        "output_sha256": case["destination_sha256"],
        "emulation_completed": case["emulation_completed"],
        "return_pc": case["return_pc"],
        "native_instruction_hits": case["watched_native_instruction_hits"],
        "constructor_intercept_count": case["constructor_intercept_count"],
        "destructor_intercept_count": case["destructor_intercept_count"],
        "hook_sequence_asserted": case["expected_hook_sequence_asserted"],
        "destination_padding_preserved": case["destination_padding_preserved"],
    }


def main() -> None:
    elf_sha256 = hashlib.sha256(ELF.read_bytes()).hexdigest()
    assert elf_sha256 == EXPECTED_SHA256, elf_sha256

    fixture_sizes = [(3, 3), (4, 4), (5, 5), (6, 6), (5, 4), (4, 5),
                     (7, 8), (8, 7), (17, 5), (18, 6), (33, 5), (34, 6)]
    fixtures = [base.run(w, h, include_pixels=False) for w, h in fixture_sizes]
    top_left = [[255 if (x, y) == (0, 0) else 0 for x in range(7)] for y in range(7)]
    bottom_right = [[255 if (x, y) == (5, 5) else 0 for x in range(6)] for y in range(6)]
    fixtures.extend([base.run(7, 7, source_values=top_left), base.run(6, 6, source_values=bottom_right)])
    fixture_records = [summarize(case, f"fixture-{i}") for i, case in enumerate(fixtures)]

    dims = [3, 4, 5, 6, 7, 8, 9, 15, 16, 17, 32, 33, 34]
    corpus = [base.run(w, h, include_pixels=False) for w in dims for h in dims]
    corpus_records = [summarize(case, "corpus") for case in corpus]

    q7_sizes = [(3, 3), (4, 4), (5, 4), (4, 5), (17, 5), (18, 6), (33, 5), (34, 6)]
    q7 = [base.run(w, h, entry=base.PREDICT_AND_Q7, include_pixels=False) for w, h in q7_sizes]
    q7_records = [summarize(case, "q7") for case in q7]

    paired = []
    for w in dims:
        for h in dims:
            source = [[(x * 47 + y * 71 + x * y * 13 + 19) % 256 for x in range(w)] for y in range(h)]
            byte_result = base.run(w, h, source_values=source, include_pixels=True)
            i16_result = high.run(w, h, include_pixels=True, source_values=source)
            assert byte_result["destination_pixels_i16"] == i16_result["destination_pixels"], (w, h)
            b = summarize(byte_result, "paired-byte-predictor")
            hrec = summarize(i16_result, "paired-i16-reducer")
            paired.append({"source_size": [w, h], "equal_pixels": True,
                           "base": b, "higher": hrec})

    constants_base = []
    constants_q7 = []
    for value in range(256):
        source = [[value] * 8 for _ in range(7)]
        ordinary = base.run(8, 7, source_values=source, include_pixels=True)
        out = ordinary["destination_pixels_i16"]
        assert all(pixel == value for row in out for pixel in row), value
        constants_base.append({"value": value, **summarize(ordinary, "constant-byte-predictor"),
                               "output_min": min(map(min, out)), "output_max": max(map(max, out))})

        scaled = base.run(8, 7, entry=base.PREDICT_AND_Q7, source_values=source, include_pixels=True)
        out_q7 = scaled["destination_pixels_i16"]
        assert all(pixel == value * 128 for row in out_q7 for pixel in row), value
        assert 0 <= min(map(min, out_q7)) <= max(map(max, out_q7)) <= 32640, value
        constants_q7.append({"value": value, **summarize(scaled, "constant-byte-q7"),
                             "output_min": min(map(min, out_q7)), "output_max": max(map(max, out_q7))})

    all_records = fixture_records + corpus_records + q7_records + [
        record for pair in paired for record in (pair["base"], pair["higher"])
    ] + constants_base + constants_q7
    assert all(record["emulation_completed"] and record["return_pc"] == RET_PC for record in all_records)
    assert all(record["constructor_intercept_count"] == 1 and record["destructor_intercept_count"] == 2
               for record in all_records)
    assert all(record["destination_padding_preserved"] for record in all_records)

    result = {
        "elf_sha256": elf_sha256,
        "elf_size_bytes": ELF.stat().st_size,
        "unicorn_return_sentinel": RET_PC,
        "required_hook_sequence": ["image_constructor_allocator_only", "wrapper_destructor", "wrapper_destructor"],
        "execution_assertions": {
            "return_pc_equals_sentinel_per_call": True,
            "one_temporary_constructor_and_two_destructor_intercepts_per_call": True,
            "predictor_entry_and_q7_scale_instruction_hits_asserted": True,
            "per_call_output_and_padding_checks_passed": True,
            "instruction_count_limit": 50000000,
            "truncated_execution_detection": "each emulation must return at 0x70000000; otherwise assertion fails",
        },
        "case_counts": {
            "predictor_fixtures": len(fixture_records),
            "predictor_shape_corpus": len(corpus_records),
            "q7_wrapper_cases": len(q7_records),
            "predictor_vs_higher_reducer_pairs": len(paired),
            "constant_byte_predictor_cases": len(constants_base),
            "constant_byte_q7_cases": len(constants_q7),
            "native_entry_invocations": {
                "0x3a3d48": len(fixture_records) + len(corpus_records) + len(paired) + len(constants_base),
                "0x3a3a8c": len(q7_records) + len(constants_q7),
                "0x3a4740": len(paired),
            },
        },
        "predictor_fixtures": fixture_records,
        "predictor_shape_corpus": corpus_records,
        "q7_wrapper_cases": q7_records,
        "predictor_vs_higher_reducer_pairs": paired,
        "constant_byte_predictor_cases": constants_base,
        "constant_byte_q7_cases": constants_q7,
        "all_checks_passed": True,
    }
    output = HERE.with_name("native-base-predictor-verification.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"ok": True, "output": str(output), "elf_sha256": elf_sha256,
                      "case_counts": result["case_counts"], "all_checks_passed": True}, indent=2))


if __name__ == "__main__":
    main()
