#!/usr/bin/env python3
"""Run controlled, isolated baseline/optimized ABBA crop probes."""
import json
import pathlib
import resource
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent


def worker(binary, case, pattern, output):
    started = time.monotonic()
    run = subprocess.run([str(binary), case, pattern, str(output), "4096"], capture_output=True, text=True)
    wall_ms = (time.monotonic() - started) * 1000.0
    if run.returncode:
        raise RuntimeError(f"probe failed: {run.stderr}\n{run.stdout}")
    row = json.loads(run.stdout)
    row["process_wall_ms"] = wall_ms
    row["process_peak_rss_kib"] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    print(json.dumps(row, separators=(",", ":")))


if len(sys.argv) == 6 and sys.argv[1] == "--worker":
    worker(pathlib.Path(sys.argv[2]), sys.argv[3], sys.argv[4], pathlib.Path(sys.argv[5]))
    raise SystemExit(0)
if len(sys.argv) != 4:
    raise SystemExit("usage: run_abba.py BASELINE_BINARY OPTIMIZED_BINARY OUTPUT_DIR")
bins = {"baseline": pathlib.Path(sys.argv[1]), "optimized": pathlib.Path(sys.argv[2])}
out_dir = pathlib.Path(sys.argv[3])
out_dir.mkdir(parents=True, exist_ok=True)
rows = []
for case in ("forward", "wrap"):
    for pattern in ("uniform", "structured"):
        for seq, label in enumerate(("baseline", "optimized", "optimized", "baseline"), start=1):
            output = out_dir / label / f"{case}-{pattern}-abba{seq}.jpg"
            output.parent.mkdir(parents=True, exist_ok=True)
            run = subprocess.run(
                [sys.executable, __file__, "--worker", str(bins[label]), case, pattern, str(output)],
                capture_output=True,
                text=True,
            )
            if run.returncode:
                raise RuntimeError(f"worker failed for {label} {case}/{pattern}/{seq}: {run.stderr}\n{run.stdout}")
            row = json.loads(run.stdout)
            row["version"] = label
            row["abba_sequence"] = seq
            rows.append(row)
            print(json.dumps(row, separators=(",", ":")), flush=True)
(out_dir / "results.json").write_text(json.dumps(rows, indent=2) + "\n")

comparisons = []
for case in ("forward", "wrap"):
    for pattern in ("uniform", "structured"):
        group = [r for r in rows if r["case"] == case and r["pattern"] == pattern]
        old = [r for r in group if r["version"] == "baseline"]
        new = [r for r in group if r["version"] == "optimized"]
        comparisons.append({
            "case": case,
            "pattern": pattern,
            "jpeg_hashes_equal": len({r["jpeg_sha256"] for r in group}) == 1,
            "decoded_rgb_hashes_equal": len({r["decoded_rgb_sha256"] for r in group}) == 1,
            "baseline_jpeg_hashes": sorted({r["jpeg_sha256"] for r in old}),
            "optimized_jpeg_hashes": sorted({r["jpeg_sha256"] for r in new}),
            "baseline_rgb_hashes": sorted({r["decoded_rgb_sha256"] for r in old}),
            "optimized_rgb_hashes": sorted({r["decoded_rgb_sha256"] for r in new}),
        })
(out_dir / "hash-comparison.json").write_text(json.dumps(comparisons, indent=2) + "\n")
print("HASH_COMPARISON " + json.dumps(comparisons, separators=(",", ":")), flush=True)
