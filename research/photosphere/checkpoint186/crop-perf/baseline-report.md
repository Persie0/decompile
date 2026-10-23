# Render-window crop benchmark: exploratory baseline

## Protocol

These 12 initial trials overlap development activity and are exploratory. Use the controlled ABBA report for comparative timing claims.

- Baseline snapshot: immutable source state `ad9704e9` in `baseline186/`; probe compiled as a release example with Rust 1.99.1 and `-j2`.
- Each process generates two deterministic 1280×960 PNG sources, stitches through the public `stitch_to_jpeg` API, then reports pipeline elapsed time, JPEG SHA-256, decoded RGB SHA-256, output/crop and virtual-sphere dimensions, and the stitch report.
- Matrix: manual output width 4096; forward partial yaw `[-22°, 23°]` and wrapped partial yaw `[158°, -157°]`; uniform and deterministic structured source pixels; seam reference/solve widths 512/256; five multiband levels; `NativeFast10`; two render workers; crop enabled; three isolated processes per case/pattern.
- `/usr/bin/time` is unavailable in this environment. Per-process peak RSS was measured from Linux `ru_maxrss` in a dedicated one-child worker process. The report’s `output_buffer_bytes` is encoded crop RGB length; the probe also records baseline full-sphere allocation derived from the legacy `OutputPixels::new(out_w*out_h*3, ...)` call. The optimized report field will be used when present.

## Results

| Crop | Source | Encoded dimensions | Virtual sphere | Pipeline median (ms) | Process median (ms) | Peak RSS median (KiB) | Render buffer bytes | JPEG SHA-256 | Decoded RGB SHA-256 |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| forward | uniform | 1376×704 | 4096×2048 | 304.5 | 319.3 | 33124 | 25,165,824 | `f584648cd21a80febbb51f44a77e70eafb9fe5cfeb4d464d081c2851e9e40d18` | `e0a961a2610611bf1f8046021c47c39e9628963117ca3682e7eb3b9ba3c44c19` |
| forward | structured | 1376×704 | 4096×2048 | 310.9 | 363.8 | 34852 | 25,165,824 | `7a9b9727b7c1ac120b367a801b78d9f68c34b0facc91bf176bcec75865ba852b` | `60331ffcca026c91b47f2abfe63adabd5ea3db0adf4b72ceddf97cdd95df1818` |
| wrap | uniform | 1376×704 | 4096×2048 | 311.1 | 326.0 | 43432 | 25,165,824 | `7e2e87cd4f1c5528accbad82d5b267cc5c01ac9bc4983592f390bf6d83ad75da` | `5acb2f3f26b11e5b9002c1207a94e90fa711517610c47a662aa33fc12ef54a31` |
| wrap | structured | 1376×704 | 4096×2048 | 299.8 | 353.2 | 45252 | 25,165,824 | `694e556a4760cff48ac9f47027c59f5a99fa14a56bab773ed75c42e38eb0ac60` | `910e3f27c2938862b466a660b867b6bf287ba79bde8d3bb6c680766aad88bc38` |

The three JPEG and decoded-RGB hashes were identical within each case/pattern group. Each encoded crop was 1,376×704 while the virtual sphere remained 4,096×2,048. The baseline still allocated the 25,165,824-byte full-sphere RGB output workspace before compaction; the legacy `output_buffer_bytes` report value was 2,906,112 bytes, which measures cropped encoded RGB bytes rather than the render allocation.

Probe source: [`crop-workspace-probe.rs`](../crop-workspace-probe.rs). Raw process records and JPEGs are retained alongside this report.
