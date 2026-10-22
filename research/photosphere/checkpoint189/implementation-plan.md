# Zero-origin source-pyramid builder implementation plan

> **For agentic workers:** Execute the existing user-authorized parallel implementation workflow. Steps use checkboxes for evidence tracking.

**Goal:** Independently port the verified zero-origin grayscale builder without changing production rendering.

**Architecture:** Keep owned byte-base and signed-16 levels in one private module. Reuse the later signed reducer and raw expansion arithmetic; leave unresolved source cameras, chroma resizing, masks and collapse integration outside this port.

**Tech stack:** Rust 2021, Rust 1.99.1; Python/Unicorn numerical oracles against the digest-pinned AArch64 ELF.

**Spec:** [Checkpoint 188 builder contract](../checkpoint188/native-whole-builder.md), [independent builder review](../checkpoint188/native-builder-review.md), and checkpoint 189 residual-contract measurements.

## Constraints

- Original ELF SHA-256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
- Public research contains summaries and numerical probes; private application source and CI diagnostics stay in the private application repository.
- No original binary or full decompiled function body is added to the application.
- No production YUV switch, Android version bump or parity claim follows from an isolated helper.
- All existing source files were verified against application commit `47ff8006ec2d8fa33f6a54afde9b796f4d0f3782` before edits: 114 blobs, zero mismatches.

## Review focus

- Even parent dimensions crop the right/bottom expanded sample; each axis is independent.
- Horizontal and vertical stores narrow to i16, preserving the `-32768` value instead of clamping it.
- Byte residual storage is signed i8 with the recovered saturation contract.
- Invalid sizes, strides, level counts and allocations return an error without touching caller-owned input.
- Too many levels must be rejected before a reducer receives a dimension below its verified minimum.

## Task 1: Owned builder and expansion

**Files:** private app `src/source_pyramid.rs`, `src/fixed_point.rs`, `src/lib.rs`, `tests/fixtures/native_source_pyramid.json`.

**Interfaces:** `fixed_point::expand_source_plane_i16` accepts the same eight source/destination layout arguments and `Result<(), &'static str>` as `reduce_source_plane_i16`. The new module exposes a crate-private owned builder with explicit width, height, stride and level-count input. Source data is borrowed and never modified.

- [x] Verify the missing interlevel residual contract against original whole-builder outputs before implementing it: all six joins from the nine checkpoint-188 cases match raw expansion and wrapping subtraction.
- [x] Add numerical-fixture assertions for byte residuals and every signed level; run them against a deliberate unimplemented stub and retain the failing output privately.
- [x] Implement byte predictor, Q7 conversion, byte residual construction and ordered signed residual levels, reusing the verified reducer and raw expansion.
- [x] Test padded rows, constants, minimum supported dimensions, even/odd extents, i16-minimum expansion and invalid layouts/level counts.
- [x] Run focused tests, then all-targets default, portable and JNI feature configurations; independently review native-oracle provenance and arithmetic.

## Task 1B: Join the owned builder to isolated collapse

**Files:** private app `src/pyramid_collapse.rs`, `src/lib.rs`, `tests/fixtures/native_pyramid_collapse.json`.

**Interface:** `collapse_source_pyramid(pyramid: SourcePyramid, wrap_edges: bool) -> Result<Vec<u8>, &'static str>` consumes the isolated owner and returns packed reconstructed base bytes.

- [x] Capture original normal and alternate whole-collapse output for four shapes/N2–4: eight cases, 2,954 base bytes, ten intermediate signed-plane joins.
- [x] Run a fixture-first unimplemented collapse against all eight expected outputs and retain RED privately.
- [x] Descend signed levels using existing inverse-add primitives. In alternate mode, apply the two verified edge passes before each descending reconstruction; finish with signed base-byte conversion. No production integration.
- [x] Compare the full independent builder→collapse output to all eight native fixtures; reject malformed ownership/layout rather than panicking.
- [x] Run the final frozen source matrix and review both modules together. Earlier builder-only matrix results remain preliminary and are not counted as final-source validation.

## Task 2: Evidence and continuation

**Files:** this checkpoint's numerical probes/reports, research index/progress/implementation docs, and private app parity documentation/validation.

- [x] Rerun current-source JVM capture/guidance/policy tests. The earlier local 15-test run used the stale 0.3 snapshot and is explicitly excluded from current-source evidence.
- [x] Independently rerun the camera-owner and high-loop blender probes; preserve unresolved dynamic types and NoMask reachability.
- [x] Publish bounded research with negative results and corrections under `research/photosphere/checkpoint189/`.
- [x] Validate the new private source pin in public Playground CI, preserving token fallback, private diagnostics, exact source assertions and zero public Actions artifacts.
- [x] Read back committed source/research blobs and CI results. Keep both existing PRs open and unmerged.

No test in this plan establishes physical-camera capture quality, full stock-GCam pixel equality or a general phone-speed improvement.
