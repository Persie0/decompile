# PhotoSphere coverage-hole investigation

## Input artifact

- Private user output inspected locally: `upload/PhotoSphere_ad0e809a-5f18-41f7-aca5-651c61c0bf8d(1).jpg`
- SHA-256: `dd50869a53aeeb547c5867dace0bfa16d50a4430236b03577def5dc3a224a203`
- Decoded RGB dimensions: 2048 × 1024 (2,097,152 pixels).
- No upload or external sharing performed.

## Observed failure

The panorama visibly contains large, hard-edged black geometric wedges across the upper-middle and side portions, plus broad rectangular exposure bands. These are distinct from ordinary dark scene content. Exact decoded-pixel counts: 110,251 pixels have all channels exactly zero (5.2572%); 159,224 have max channel ≤2 (7.5924%); 188,578 have max channel ≤4 (8.9921%); 228,359 have max channel ≤8 (10.8890%).

For max-channel ≤0, the per-128-row black percentages are 0.06, 4.27, 16.55, 8.26, 8.33, 4.01, 0.58, and 0.00 from top to bottom. The per-256-column percentages are 9.53, 5.18, 1.99, 1.73, 1.27, 13.25, 6.02, and 3.07 from left to right.

## Reproduction and root cause

After SOURCE READY, a deterministic integration fixture was added at `engine/tests/coverage_holes.rs`: 14 near-uniform Fibonacci-sphere view directions, each with 82° horizontal and vertical FOV, 2048-pixel output, 256-pixel seam reference, 128-pixel seam solve grid, and 5 multiband levels. With seams disabled, the same views report zero uncovered pixels. With optimal seams and multiband enabled, the pre-fix render reported exactly 92 uncovered pixels (coverage `0.9999561309814453`); the single-level direct path reported zero uncovered pixels.

Cause: multiband seam masks sample a lower-resolution one-hot source label at each band. Near a full-resolution source-view edge, that coarse label can select a source whose `mapped_coordinate` is invalid at the output pixel. When all mapped sources receive zero mask weight at level 0, `finalize_multiband_tile` leaves the pre-zeroed output pixel black even though the no-seam render proves the scene is geometrically covered.

## Fix state

`engine/src/stitch.rs` now keeps the first full-resolution geometry-valid RGB sample in source order per pixel while accumulating multiband groups. Finalization uses this fallback only when the seam-weighted base-band weight is below the configured threshold; all valid seam and multiband contributions retain their existing order and weights. The regression forces one-source memory-bounded groups (`decoded_cache_mb: 0`) to verify the fallback survives across group passes.

TDD evidence: the new regression failed before the renderer change with 92 seam-induced uncovered pixels, then passed after the fallback. The private user image remained local; only its hash and quantitative summaries are recorded here.
