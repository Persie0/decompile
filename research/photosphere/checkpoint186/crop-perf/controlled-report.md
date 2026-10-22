# Render-window crop benchmark: controlled ABBA comparison

## Protocol

- Both binaries were built from the on-disk baseline and optimized sources with Rust/Cargo 1.99.1, release profile, default features (`fast-jpeg`, `mmap-output`), `-j2`, and incremental compilation disabled. Exact executable and source SHA-256 values are in [`builds.json`](builds.json).
- The controlled timing started after root reported its full tests idle. No cargo tests/builds ran during this 16-process series.
- For each case and pixel pattern, processes ran in order baseline, optimized, optimized, baseline (ABBA), each in a fresh process. Each process generated deterministic 1280×960 PNG sources and called the public `stitch_to_jpeg` API. All settings and source patterns were identical between versions.
- Configuration: manual 4096px output; `NativeFast10`; seam reference/solve widths 512/256; 5 multiband levels; 2 worker threads; optimal seams and partial crop enabled; exposure and visual alignment disabled; 64 MiB decoded cache, 32 MiB multiband cache. Forward yaw pair `[-22°, 23°]`; wrapped pair `[158°, -157°]`.
- Pipeline time is measured inside the Rust probe around `stitch_to_jpeg`. Process wall time includes PNG source generation, decoding/hash work and process startup. `/usr/bin/time` is absent, so peak RSS is Linux `ru_maxrss` (KiB) queried from a dedicated Python worker that has exactly one child (the Rust process); this reports the child’s maximum RSS, not the worker’s.
- `render_output_buffer_bytes` is the exact optimized report field. For baseline, the probe derives the legacy allocation from full virtual dimensions (`OutputPixels::new(out_w*out_h*3, ...)`). The older `output_buffer_bytes` field is the cropped RGB encode length and does not measure render workspace.

## Per-case results

| Crop | Source | Crop / virtual dimensions | Pipeline median ms, baseline → optimized | Peak RSS median KiB, baseline → optimized | Render output bytes, baseline → optimized | Workspace reduction | JPEG SHA-256 | Decoded RGB SHA-256 | Exact match |
|---|---|---:|---:|---:|---:|---:|---|---|:---:|
| forward | uniform | 1376×704 / 4096×2048 | 304.3 → 324.1 (+6.5%) | 33238 → 27958 (-15.9%) | 25,165,824 → 3,538,944 | 85.9% | `f584648cd21a80febbb51f44a77e70eafb9fe5cfeb4d464d081c2851e9e40d18` | `e0a961a2610611bf1f8046021c47c39e9628963117ca3682e7eb3b9ba3c44c19` | yes |
| forward | structured | 1376×704 / 4096×2048 | 336.5 → 294.6 (-12.4%) | 34982 → 29592 (-15.4%) | 25,165,824 → 3,538,944 | 85.9% | `7a9b9727b7c1ac120b367a801b78d9f68c34b0facc91bf176bcec75865ba852b` | `60331ffcca026c91b47f2abfe63adabd5ea3db0adf4b72ceddf97cdd95df1818` | yes |
| wrap | uniform | 1376×704 / 4096×2048 | 315.2 → 309.3 (-1.9%) | 43648 → 36058 (-17.4%) | 25,165,824 → 9,437,184 | 62.5% | `7e2e87cd4f1c5528accbad82d5b267cc5c01ac9bc4983592f390bf6d83ad75da` | `5acb2f3f26b11e5b9002c1207a94e90fa711517610c47a662aa33fc12ef54a31` | yes |
| wrap | structured | 1376×704 / 4096×2048 | 312.4 → 321.3 (+2.8%) | 45192 → 37516 (-17.0%) | 25,165,824 → 9,437,184 | 62.5% | `694e556a4760cff48ac9f47027c59f5a99fa14a56bab773ed75c42e38eb0ac60` | `910e3f27c2938862b466a660b867b6bf287ba79bde8d3bb6c680766aad88bc38` | yes |

Every case has byte-identical full JPEG output and decoded RGB pixels across all four baseline/optimized ABBA runs. Output crop dimensions stay 1,376×704 and virtual sphere dimensions stay 4,096×2,048. The forward crop reduces the reported render-output allocation from 24 MiB to 3.375 MiB (85.9%); the wrap crop conservatively keeps full virtual width and allocates 768 intersecting rows, reducing 24 MiB to 9 MiB (62.5%). These are reserved output-buffer reductions.

## Interpretation and limits

Per-process RSS fell 15.4–17.4% across this workload, less than the reserved-byte reduction because peak RSS includes source images, image pyramids, seam data, encoder state, executable/runtime pages and other allocations. The 2-run-per-version timing medians are mixed: forward/structured improved 12.4%, wrap/uniform improved 1.9%, while forward/uniform was 6.5% slower and wrap/structured was 2.8% slower. The small controlled series does not establish a general speed improvement; it supports byte-for-byte output preservation and lower output-buffer workspace/RSS on this host.

This is a deterministic desktop synthetic workload, not a phone-performance estimate. The optimized wrapped crop intentionally retains full virtual width to preserve wrap and global tile/grid anchors. The formal records, output images and hash comparison are in [`controlled/`](controlled/); the baseline 3-trial exploratory run overlaps earlier development and is separately labeled in [`baseline-report.md`](baseline-report.md).

Reproduction commands (from each crate root):

```sh
RUSTUP_HOME=/workspace/scratch/a2ee55373e22/toolchain/rustup CARGO_HOME=/workspace/scratch/a2ee55373e22/toolchain/cargo CARGO_TARGET_DIR=/workspace/scratch/a2ee55373e22/target186-bench CARGO_INCREMENTAL=0 /workspace/scratch/a2ee55373e22/toolchain/cargo/bin/cargo +1.99.1 build --release -j2 --example crop_workspace_probe
python3 research/photosphere/checkpoint186/crop-perf/run_abba.py research/photosphere/checkpoint186/crop-perf/baseline/bin/crop_workspace_probe research/photosphere/checkpoint186/crop-perf/optimized/bin/crop_workspace_probe research/photosphere/checkpoint186/crop-perf/controlled
```

The baseline binary and controlled output JPEGs remain local artifacts; they should be excluded from any research commit. The numeric JSON, probe source, scripts, hashes, and reports are sufficient to reproduce/verify the comparison.
