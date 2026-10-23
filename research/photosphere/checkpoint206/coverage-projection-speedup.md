# Checkpoint 206 — safe seam-projection speedup proposal

Pinned source reviewed: `engine189/src/seam.rs` at the restored main32d4b snapshot. No app source was changed and no suite was run.

## Existing cost

`build_seam_map` calls `project_source` once per source at the same `solve_width × solve_height`. Each pass builds its own longitude `sin/cos` arrays, evaluates latitude `sin/cos` each row, reconstructs the same unit equirectangular world ray at every pixel, transforms it into that source camera, and only then rejects points behind the camera or outside the source rectangle.

The native per-source mask path builds a clipped, even-aligned projected-mask ROI before rasterizing it (`FUN_00437ab8 → FUN_00437e68 → FUN_004364fc`). The app currently scans the full solve grid for every camera. The ROI is an optimization opportunity, but porting its boundary raster contract would alter masks and is unnecessary for a safe speed-only change.

## Low-risk proposal

Precompute the equirectangular trigonometric basis once in `build_seam_map` and pass it read-only to each `project_source` call:

- `sin_lon[x]`, `cos_lon[x]` for x in `0..solve_width`
- `sin_lat[y]`, `cos_lat[y]` for y in `0..solve_height`

This costs `16 * (solve_width + solve_height)` bytes, independent of pixel count. Keep the exact existing formula/order for each ray component:

```rust
world = Vector3::new(
    cos_lat[y] * sin_lon[x],
    sin_lat[y],
    cos_lat[y] * cos_lon[x],
);
```

Values are computed with the same `f64` formulas and `sin_cos()` calls as today, but only once per solve grid. This preserves all projection and sampling outputs. Expected gain is modest (avoids 2×(W+H) transcendental calls per additional source) and should be measured.

An optional next step skips entire latitude rows using a conservative source-frustum angular bound. Let `f` be the camera's world-forward unit vector and `lat_y` the already computed latitude. The greatest possible camera-forward dot product across every longitude in that row is:

```text
row_max = sin(lat_y) * f.y + cos(lat_y) * hypot(f.x, f.z)
```

For the current centered/offset pinhole bounds, define `left = -1 - 2*offset_x`, `right = 1 - 2*offset_x`, `low_y = -1 + 2*offset_y`, and `high_y = 1 + 2*offset_y` (matching the current `sy = (1-ny)/2 + offset_y` convention). Any valid source ray must satisfy:

```text
camera_forward_dot >= 1 / sqrt(1 + (tan_h * max(abs(left), abs(right)))^2
                                   + (tan_v * max(abs(low_y), abs(high_y)))^2)
```

Skip a row only if `row_max < min_view_cos - epsilon` with a small conservative epsilon (e.g. `1e-9` in f64). This condition is necessary for any point inside the source rectangle, so it cannot discard a valid pixel. Keep the original per-pixel transform and bounds predicates unchanged for rows that survive. If the FOV, quaternion normalization, or offset preconditions are not finite and valid, disable this optimization and run the existing path.

## Limits and decision

The shared basis is the safest first change: exact operation ordering, tiny bounded memory, and no mask changes. The row bound can reject camera-backfacing or polar rows before the inner loop; its benefit depends on target layouts and FOV. Neither proposal fixes black gaps by itself. The source ROI's even alignment is per-source projected-mask bookkeeping and should not be applied to the final crop. Benchmark on representative multi-image layouts before promoting either optimization.

## Bound proof and regression draft

The drafted patch is `coverage-row-cull.patch`; `coverage-row-cull-regression.rs` is a separate Rust test draft, not applied. The preconditions are explicit: `max_x,max_y > 0` (a one-pixel source axis disables culling), finite positive half-FOV tangents, finite offsets, and a finite nonzero forward vector. The app's `CapturePose::validate` already limits both FOVs to `(1°,179°)`, and `project_source` constructs a normalized `UnitQuaternion`; the helper normalizes the derived forward again and fails open for unusable inputs.

For the current source-coordinate equations, validity requires `nx ∈ [-1-2cx, 1-2cx]` and `ny ∈ [-1+2cy, 1+2cy]`. Hence `|camera_x/camera_z| ≤ tan_h(1+2|cx|)` and `|camera_y/camera_z| ≤ tan_v(1+2|cy|)`. For a unit ray, this gives the necessary lower bound

```text
camera_z ≥ 1/sqrt(1 + max_x_slope² + max_y_slope²)
```

where each slope uses the corresponding tangent and offset-expanded extent. For a fixed latitude, maximizing `forward·ray` over longitude yields `sin(lat)*forward.y + cos(lat)*hypot(forward.x,forward.z)`, since equirectangular rows have `cos(lat) >= 0`. A row is skipped only when this upper bound is below the necessary lower bound by more than `1e-9`. Per-pixel transformation, bounds checks, sample coordinates, and color arithmetic are untouched on every retained row.

The regression draft scans the same pixel-center equirectangular grid and current pinhole validity predicates for six rotations (including ±89° pitch and yaw near ±180°), three FOV pairs, and four offsets up to ±0.49; it asserts no exactly valid sample lands in a row the helper rejects. Separate cases check degenerate dimensions and a polar row that should be culled. These are drafted checks only; no test command was run.
