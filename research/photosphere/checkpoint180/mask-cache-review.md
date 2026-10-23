# Independent review: renderer seam-mask cache

Reviewed `baseline180src/seam.rs` and `baseline180src/stitch.rs` against the changed `engine/src/seam.rs` and `engine/src/stitch.rs` on 2026-10-21. I also ran the focused regression with the supplied fresh target directory:

```text
cargo test --manifest-path engine/Cargo.toml --lib pixel_mask_cache
1 passed; 227 filtered out
```

## Findings

I found no mask-value correctness defect in the cache implementation. The sampler preserves the old label lookup semantics: `level.min(12)` sets the sampling stride; level 0 and levels below the raw feather threshold use one binary sample; feathered levels count the same nine positions, wrap longitude at the decimated width, omit out-of-range vertical rows while keeping denominator 9, and compare the full `usize` source id against each `u16` label. A mode change at a clamped slot replaces the cached neighborhood, so levels above 12 with a threshold above 12 retain raw-level threshold behavior. This also handles width 1 / repeated horizontal neighbors and empty dimensions consistently with the old oracle. See `engine/src/seam.rs:135-190` and compare the direct test oracle at `engine/src/seam.rs:283-370`.

The cache is fixed-size and performs no heap allocation per pixel: it stores up to 13 `Option<MaskNeighborhood>` entries, with nine labels per entry, and each neighborhood is populated on first access. The source loops and per-level weight multiplication/accumulation order in both changed stitch paths are unchanged (`engine/src/stitch.rs:1967-2044`, `2175-2249`), so the code does not reorder sources or normalize in a new way. The fixed array also bounds stack use; it is larger than the old locals and should be included in the release benchmark, particularly for Rayon worker stack pressure and smooth regions where multiband is not selected.

One performance risk to check against the measured benchmark: `pixel_weights` eagerly calls `lookup_index` when the sampler is constructed, and both render paths construct it before knowing whether any source will map to that output pixel (`engine/src/seam.rs:195-209`, `engine/src/stitch.rs:1962-1965`, `2172-2173`). Previously the direct oracle lookup was reached only inside a mapped-source / available-pyramid loop. This saves repeated lookup work where several sources contribute, but does extra lookup work on uncovered pixels (and creates the sampler even if no source contributes). I do not recommend changing this without benchmark evidence; it is a concrete tradeoff for the benchmark to expose.

The regression is meaningfully broad: it checks tiny/odd map sizes including empty maps, multiple output scales, out-of-range output coordinates, sources 0/1/2/65535/65536/`usize::MAX`, thresholds including values above 12, and descending then ascending level calls (covering repeated accesses and cache-mode replacement), at `engine/src/seam.rs:1634-1655`. Its generated labels are deterministic rather than randomized, and it does not independently assert that the cache actually reuses an entry; correctness remains testable but a cache-hit/performance regression could slip through. This is acceptable for a behavioral regression, since performance is measured separately.

## Verification still needed

Mask-oracle equality does not verify renderer integration. Before concluding bit-exact full-render preservation, compare decoded full-render output hashes against the saved source-pinned baseline for fixtures that exercise both the direct masked path and the grouped/multiband masked path (including a feathered seam and horizontal wrap if the fixtures permit). Also check the release before/after benchmark output before accepting the optimization; the eager lookup and fixed per-pixel state make benchmark evidence important. These are already listed as outstanding in `research/photosphere/checkpoint180/render-mask-cache-plan.md`.
