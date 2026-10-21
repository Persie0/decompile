# Renderer seam-mask reuse design and execution ledger

Goal: reduce stitching time by sharing the source-independent mask neighborhood at each output pixel and pyramid level. Keep source accumulation order, every source sample, all mask values, resolution and JPEG policy unchanged.

Scope: `src/seam.rs` gains a bounded lazy pixel sampler; `src/stitch.rs` uses it in direct and grouped multiband rendering. The existing direct occupancy calculation remains an independent test oracle. Cache keys include clamped level and hard/feathered mode so levels above 12 retain original threshold behavior. Missing vertical neighbors contribute zero occupancy; horizontal wrap and repeated neighbors at tiny widths remain exact. Source IDs above u16::MAX never alias a label.

- [ ] Preserve source-pinned before benchmark and exact source hashes.
- [ ] Add a regression comparing cached masks with direct weights across odd/tiny geometry, output scaling, poles, wrap, large source IDs, threshold modes, out-of-order queries and repeated calls; observe missing-API failure before implementation.
- [ ] Implement the lazy sampler, integrate both renderer branches and verify regression passes.
- [ ] Run all Rust configurations and compare decoded full-render hashes to baseline; run the same release benchmark before/after.
- [ ] Independent review, private source update, public Playground source-pinned Android/native verification and private evidence record.

Ruling: continue the existing authorized investigation/port and speed work in the feature checkout; do not reopen design or publishing approval already granted by the user. Keep private research outside independently authored implementation.

Baseline: authoritative engine c34530897c4a44173b26073a1502a046798c379d, all 120 blobs matched; Android 0.5 source64d80e23c383. JVM baseline45 passed. The initial local Rust incremental build linked with undefined hidden nalgebra symbols; a fresh nonincremental target directory is being used to distinguish toolchain cache behavior from source failures.

The cache design is intentionally bounded per output pixel (13 lazy neighborhoods), not a source-count×sphere-sized allocation. Queries retain usize source IDs and use valid-neighbor length so vertical padding never aliases label0.

Mask cache RED observed: missing pixel_weights API (mask-red.log); GREEN focused1/1; all-target default260 passed across13suites afterfreshbaseline259/13. Independent Luna review found no mask-value defect, noted eager per-pixel base-coordinate lookup and requiredfull-renderhash/benchmarkchecks. Initial before timing overlaps compilation/tests; usecontrolled alternating binaryruns forspeedclaim.
