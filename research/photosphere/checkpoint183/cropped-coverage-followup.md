# Cropped coverage and fallback sampling follow-up

Read-only investigation against the current pinned source. No engine edits or test runs were performed.

## Smallest correct cropped coverage count

`covered_pixels` is accumulated while finalizing full virtual-sphere tiles, but after crop compaction `StitchReport` uses `covered_pixels.min(crop_width * crop_height)` (`engine/src/stitch.rs:1106-1125`). The minimum bounds the result but does not measure which covered pixels lie inside the crop.

The smallest correct design does not need RGB inspection or a full-resolution validity bitmap:

1. Compute the same scaled `effective_crop` before the tile render loop (it depends only on the supplied `CropGeometry`, `crop_partial_panorama`, and output dimensions; current calculation is at `stitch.rs:948-964`). Reuse that value for later compaction and metadata.
2. Pass an optional reference to that crop to each finalizer that currently returns a covered count: `render_tile_direct` (`:1813+`), `finalize_multiband_tile` (`:2209+`), and `finalize_tile` (`:2497+`).
3. Keep each finalizer's existing coverage predicate: normal weight must exceed `hole_threshold`, or in multiband mode the base weight must be at/below threshold and the stored geometry-valid fallback marker must be set. Increment the report count only when the output coordinate is also in the crop.
4. For horizontal wrapping, test the equirectangular x coordinate modulo `full_width` relative to `crop.left`; y remains the ordinary `[top, top + height)` range. With no crop, count every output coordinate.

This uses existing per-pixel finalization work, so extra memory is zero. It adds a crop-membership check per output pixel (or per covered pixel if the check follows the coverage predicate), with modulo needed only for wrapping crops. A row-range check plus one or two x-interval checks can avoid modulo. The extra work is O(output pixels), with no second full-image scan or luma heuristic. The existing accumulator's normalized weights and the multiband fallback marker already encode the geometric coverage decision, including genuinely black input pixels.

## Fallback source sample bounds

The multiband fallback is recorded only after `mapped_coordinate` returns a coordinate and `geometry_weight > 0` (`stitch.rs:2093-2149`). For the exact mapper, accepted normalized bounds are set from the principal-point offset at `stitch.rs:1341-1344`, while sample scale and offset are `(dimension - 1) / 2` and `offset * (dimension - 1)` at `:1406-1409`. Substituting either accepted x bound into `sx = (nx + 1) * sample_scale_x + sample_offset_x` gives exactly the first or last source pixel; the y bounds likewise map exactly to `[0, height - 1]`. Thus a coordinate accepted by the exact projection does not select a sample outside the source rectangle in exact arithmetic.

For `NativeFast10`, mixed-validity grid cells call the exact mapper; fully valid cells interpolate valid corners and pass the coordinates through `from_source_pixel`, which clamps x/y to the source rectangle (`stitch.rs:1638-1661`, `:1685-1688`, `:1555-1558`). The bilinear sampler also pins its neighbor indices at the right/bottom edge (`:2583-2590`). Floating-point epsilon at an exact lower edge could make the interpolation fraction slightly negative after float-to-integer saturation, but there is no evidence that this causes an out-of-bounds read or a macroscopic gap. No concrete fallback sampling defect was found.

## Limits

The regression proves seam-induced holes for one full-coverage multiband fixture and exercises bounded one-source groups; it does not test crop-local coverage counting. The crop-report issue is independent of the fallback. The fallback corrects only zero or sub-threshold base-band pixels with a mapped, positive-geometry-weight source; it does not fill pixels that have no such source or whose geometry feather weight is zero.
