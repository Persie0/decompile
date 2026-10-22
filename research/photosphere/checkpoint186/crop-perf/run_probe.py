#!/usr/bin/env python3
"""Run isolated crop workspace probe processes and capture child max RSS."""
import json
import pathlib
import resource
import subprocess
import sys
import time


def worker(binary, case, pattern, output, width):
    started = time.monotonic()
    run = subprocess.run([str(binary), case, pattern, str(output), str(width)], capture_output=True, text=True)
    elapsed_ms = (time.monotonic() - started) * 1000.0
    if run.returncode:
        raise RuntimeError(f"probe failed: {run.stderr}\n{run.stdout}")
    row = json.loads(run.stdout)
    row["process_wall_ms"] = elapsed_ms
    # Linux reports ru_maxrss in KiB; this worker has exactly one child process.
    row["process_peak_rss_kib"] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    print(json.dumps(row, separators=(",", ":")))


if len(sys.argv) == 7 and sys.argv[1] == "--worker":
    worker(pathlib.Path(sys.argv[2]), sys.argv[3], sys.argv[4], pathlib.Path(sys.argv[5]), int(sys.argv[6]))
    raise SystemExit(0)
if len(sys.argv) != 4:
    raise SystemExit("usage: run_probe.py BINARY OUTPUT_DIR TRIALS")
binary = pathlib.Path(sys.argv[1])
out_dir = pathlib.Path(sys.argv[2])
trials = int(sys.argv[3])
out_dir.mkdir(parents=True, exist_ok=True)
rows = []
for case in ("forward", "wrap"):
    for pattern in ("uniform", "structured"):
        for trial in range(1, trials + 1):
            output = out_dir / f"{case}-{pattern}-trial{trial}.jpg"
            command = [sys.executable, __file__, "--worker", str(binary), case, pattern, str(output), "4096"]
            run = subprocess.run(command, capture_output=True, text=True)
            if run.returncode:
                raise RuntimeError(f"worker failed for {case}/{pattern}/{trial}: {run.stderr}\n{run.stdout}")
            row = json.loads(run.stdout)
            row["trial"] = trial
            rows.append(row)
            print(json.dumps(row, separators=(",", ":")), flush=True)
(out_dir / "results.json").write_text(json.dumps(rows, indent=2) + "\n")
