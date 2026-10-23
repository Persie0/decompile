# Crop-window and coverage review 186

## Findings

I found no blocking correctness issue in the render-window coordinate mapping, crop compaction, or crop-local coverage counting on valid internal `CropGeometry` inputs.

`RenderWindow::for_crop` aligns nonwrapping crop bounds outward to the existing tile grid. The render loops retain global `x0` and `y0`, so latitude/longitude lookup, source culling, seam-map lookup, and `NativeFast10` grid anchors use the same coordinates as a full-sphere render. The initial serpentine direction is chosen from the global tile-row parity, then alternated per rendered row, preserving the pre-crop traversal pattern. Candidate-empty tiles remain zero-initialized and still advance blending progress.

For a wrapping crop, the window spans the full virtual width and the tile rows remain globally anchored. `crop_contains` checks the two horizontal intervals around the seam. Compaction copies the right-hand segment first and then the left-hand segment through a row scratch buffer. The stored crop's relative origin is zero-adjusted only after rendering; GPano metadata continues to use the original full-sphere crop coordinates and the existing wrapped-yaw convention. A full-width crop with a nonzero start also correctly rotates the complete output.

The bounded direct-source path and multiband path both pass the same window and effective crop to their finalizers. Coverage increments only after the output pixel passes the corresponding coverage predicate: accumulated weight in direct/bounded rendering, base-band weight in normal multiband rendering, or a valid fallback marker in the multiband hole path. The crop membership test uses global output coordinates. The renderer visits each aligned tile once, so the accumulated count is bounded by crop area; `uncovered_pixels` is then derived from the cropped dimensions. This matches the report contract.

Odd virtual heights are supported by the current math: output width is even, but need not be divisible by four, so `out_h` can be odd. The window bottom clamps to `full_height`, the final tile row is shortened, and the finalizer slices that shortened row count. Crop scaling preserves the vertical extent bound when the source crop is valid. I found no odd-row indexing or compaction overrun in static review.

The output workspace length uses checked multiplication before allocation. Since the crop lies inside the window, later row-byte and compaction sizes are bounded by that validated allocation. On realistic 64-bit targets, the unchecked crop-bound additions are bounded by dimensions derived from `u32` output sizes. I did not find a practical overflow path from valid internally generated crops. The wrapping case intentionally retains the full virtual width, so memory savings for wrapped crops come from the vertical crop only; two disjoint horizontal windows could reduce that further, but would need extra bookkeeping to preserve global tile anchors.

## Reporting and compatibility notes

`render_output_buffer_bytes` reports the tile-aligned pre-compaction workspace. `output_buffer_bytes` reports the compacted encoded RGB extent. `output_buffer_file_backed` still describes the backing of the render workspace, so a consumer comparing it to `output_buffer_bytes` may infer a different threshold result for large partial crops. Consider clarifying that field's documentation and changing benchmark labels that currently print `output_buffer_bytes` beside `file_backed_output` as if they describe the same buffer. In `examples/mobile_bench.rs`, `output_buffer_mib` is based on compacted bytes while the boolean comes from the pre-compaction workspace.

Adding `render_output_buffer_bytes` with `#[serde(default)]` preserves deserialization of older JSON reports. `StitchReport` is public and has public fields, so external Rust callers that construct it with a struct literal will need to add the new field. That is a source-compatibility consideration for the crate's release policy, not a renderer correctness issue.

The new `examples/crop_workspace_probe.rs` uses the new workspace field and provides a JSON fallback for older report payloads. I successfully ran it from `/tmp` with a bare output filename (`cargo run --example crop_workspace_probe -- forward uniform crop-probe-bare.jpg 512`); it produced a 172×88 JPEG and reported a 98,304-byte render window versus 45,408 compacted RGB bytes. The reported workspace matches a 256×128 tile-aligned window. The example's `wrap` source poses are appropriate for testing the seam-crossing path.

`src/gpano.rs` only needed a value for the new field in its test report constructor. The metadata writer still consumes encoded dimensions and the original crop placement, so it is unaffected by the smaller render workspace.

## Validation and scope

The parent agent reports the full default suite passed (277 tests across 17 integration suites). I also ran my dedicated public cropped-coverage test after formatting; it passed for ordinary and wrapped automatic crops. I ran the workspace probe example with a 512-pixel output as described above. I did not edit production code or rerun the full suite.

The earlier public-pipeline search is preserved in [cropped-coverage.md](cropped-coverage.md): 125 scenes at 512px and 44 scenes at 2048px did not produce a false-100% report. Its limitation is explicit: the explored automatic crops did not have enough valid output outside the crop to offset holes inside it. The root's explicitly supplied `CropGeometry` internal test isolates that report contract and is the direct regression for the old full-sphere-count/min-count behavior.
