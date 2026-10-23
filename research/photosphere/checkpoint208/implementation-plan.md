# Checkpoint208: join native color and accumulation owners

Baseline app main:3d7e665146abfc22d6775b597b4cbfe7e2ca4e4d. Research main:1d7225ed0fd8d2498565399ba31a2313bf29a73e.

Continue parity work sequentially. Implement the related native joins first and run one final relevant validation batch. Preserve probes, findings, limits and integration pins in this repository.

- [x] Recover the merged207 implementation without redoing its ports.
- [x] Port complete source-to-canvas coefficient accumulation, including coarsest unmasked addition, byte/signed masks, seven-pixel median eligibility, carried f32 gain, sentinels and native saturation.
- [x] Connect RGB conversion, native half-size chroma resize and owned Y/Cb/Cr source-pyramid construction with their different level counts.
- [x] Retain source immutability and reject unsupported or malformed owner layouts before destination writes; connect normal collapse and color reconstruction where evidence permits.
- [x] Use original whole-call fixtures for a single final native/Rust comparison batch and relevant existing regressions. Run fresh public Playground Android packaging only if required; no per-feature builds.
- [x] Save findings and merge app/research work with explicit remaining production-warp and mask provenance limits.

Completion: app PR12 merged at ccd877ab77597400909574484b443261ac9df977; tested feature source7305eb978ed34c679112d73a30503d8c4e5ace31. One final Rust batch:320 passed,0 failed,17 targets. Readback:123 non-documentation blobs match the tested checkout. Original corpus:15 whole accumulation/collapse cases and8 color joins (24 builders/65 planes). No Android/FFI/capture/UI call sites changed; the last Android evidence remains checkpoint207/run39982077784. No fresh GitHub Actions run was needed.

The conditional reconstruction step connects single-channel accumulation directly into the existing collapse API. Final three-channel output reconstruction remains a separate open join because the actual output consumer/footprints are not yet proved. Production RGB rendering has not switched to the composed native path. Self-review was recorded after the grouped implementation and final test run.
