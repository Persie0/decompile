# Checkpoint 215 implementation plan

Goal: continue evidence-led GCam Photo Sphere parity work from merged checkpoint 214, port confirmed behavior and improve capture holes while retaining every new probe and correction.

Architecture: six independent Luna investigations own source camera, output camera, native renderer bridge, photometry, capture timing and coverage geometry. The root integrates supported changes into an isolated exact-source snapshot at engine215. Native behavior and host quality extensions remain explicitly distinguished.

Baseline app: a8293331434263fc12ce80cb34a62ea6bfc28b54. Baseline research: 1e9fa26c7213a900e56a25b6f99ab2719eda3c9c. Pinned ELF SHA256: 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1.

Constraints: retain saved target IDs and source order; preserve old engine/engine189 work; never publish original binary/source dumps on public runners; GitHub Actions runs only in Persie0/Playground; group validation at the end as requested; no claim of complete parity without end-to-end proof. User renewed parallel Luna delegation explicitly this turn and already authorized feature/research merges.

- [x] Restore app baseline from exact Git blob hashes, preserving earlier snapshots.
- [x] Dispatch six bounded investigations with nonoverlapping ownership.
- [x] Coverage: reproduce degenerate spherical centroid/annular gap omission; update src/capture_coverage.rs with a deterministic interior selector; retain stable IDs, area filtering, wrap and pole topology. Add belt, annulus and edge cases.
- [x] Native ports: review each original-instruction/runtime finding against current product. Port only confirmed mismatches with original-output fixtures and bounded memory. Record unsupported proposals as open, not completed.
- [x] Capture/photometry: compare current shutter/FOV/lock and native Gamma caller before changing behavior. Require a reproducible mismatch; do not infer exposure cause from a flattened panorama.
- [x] Integration: review combined diffs, run one Rust suite and relevant Android/JVM validation for changed boundaries, source-pin results, publish and merge app/research branches.
- [x] Preserve all probes, outputs, corrections, source hashes and remaining parity gaps in decompile checkpoint215 and update all three research indexes.

Review focus: thin wrapping gap with zero resultant; annular mean inside covered pixels; tiny polar cells; broad unscanned hemisphere; accidental double photometric correction; original projection selector versus capture-mode selector; native nonwrapping borders and world-even origins.
