# Final read-only review: seam coverage fallback

Reviewed `engine/src/stitch.rs` and `engine/tests/coverage_holes.rs` after the fallback implementation. No engine edits or test reruns were made for this review. Root reports the fresh full Rust suite passes 271 tests.

## Fallback and grouped rendering

- The accumulator is sized for `tile_pixels * (4 * levels + 4)` doubles at `src/stitch.rs:571-577`: four values per pyramid level plus RGB and a marker for one fallback sample.
- The buffer is cleared once before the source-group loop. Each group then renders into the same buffer at `src/stitch.rs:580-657`, so the first geometry-valid sample and seam-weighted sums persist across bounded groups. Candidates are gathered in prepared-source enumeration order at lines 552-564, and the group loop preserves that order.
- `render_multiband_group_into_tile` records the first mapped sample with positive geometry weight at lines 2100-2149. The native-warp branch uses the corresponding native sampler. The fallback is not applied while seam weights produce a usable base band: `finalize_multiband_tile` reads the existing pyramid result whenever base weight exceeds the threshold, and consults the fallback only when base weight is `<= hole_threshold` at lines 2235-2250. This preserves seam and pyramid weights for valid pixels.
- The threshold check includes sub-threshold positive weights as well as exact zero. This matches the existing finalizer's definition of uncovered; it does not replace any base-band weight above the configured threshold.
- The regression uses the zero-cache bounded path (`tests/coverage_holes.rs:44-58`), compares it against a no-seam full-coverage baseline (`:60-68`), and checks that optimal seams report zero uncovered pixels (`:70-78`). The earlier pre-fix run had 92 uncovered pixels for this fixture. It exercises five-level multiband rendering across one-source groups. It does not assert image luminance, which is appropriate because coverage is geometric and valid scene pixels can be dark.

## Memory and reporting

- The scratch allocation is consistently `4 * levels + 4` in the render loop and `render_multiband_group_into_tile`/`finalize_multiband_tile` row strides. For five levels this changes 20 to 24 doubles per tile pixel: 32 additional bytes, or 20% more than the previous multiband tile accumulator. `peak_multiband_tile_bytes` reports vector capacity times `size_of::<f64>()` at lines 928-930, so it includes this added storage; the vector is dropped before JPEG encoding at lines 931-936.
- The fallback marker is the fourth extra value. It is reset with the whole used tile slice before each tile and survives only the groups for that tile. There is no stale marker reuse across tiles.
- One existing coverage-report caveat is outside the fallback: after crop compaction, `covered_pixels` still counts the full virtual sphere. Lines 1106-1108 report `min(full_sphere_covered_count, cropped_output_pixel_count)` rather than counting coverage inside the crop. For a cropped result, this can overstate `coverage` and understate `uncovered_pixels` if uncovered pixels remain inside the crop while enough covered pixels lie outside it. The regression disables cropping, so it does not cover this case.

## Review conclusion

No regression found in fallback ordering, bounded-group persistence, tile-memory sizing, or coverage counting for full-sphere output. The fallback is limited to pixels whose base-band weight is at or below the configured hole threshold. The crop-report caveat above is the only concrete issue found and predates this fallback.
