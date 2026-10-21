# Independent parity review

Scope: current working diff in `engine`, read-only source review; no production files edited. `src/alignment.rs` was excluded because its owner was still investigating a native image failure.

## Previously found v2 exact-axis recovery bug: resolved in the current diff

The earlier create/load path canonicalized the start pose for FOV classification, persisted a quaternion recomputed from that canonical matrix, then canonicalized again during load. At exact strict-axis ties, that extra quaternion round-trip could move the comparison by one ULP and make the saved session fail exact FOV validation.

The current code fixes the mismatch by adding `CaptureGeometry.canonicalPose` (`CaptureGeometry.kt`): it computes the canonical quaternion once and returns both that quaternion and the matrix reconstructed from it. `CaptureStore.create` uses that returned matrix for FOV/pitch and persists that exact returned quaternion. `validate` reconstructs the same quaternion once, so its matrix and axis classification match creation. This avoids a tolerance and preserves the native strict `>` boundary.

I reran the pure-Python numerical reproduction using the exact matrix now in `CaptureGeometryTest.kt` and the same conversion formulas as Kotlin:

| Stage | `abs(R[3])-abs(R[4])` | Swapped axes? |
|---|---:|---|
| Input exact tie | `0.0` | no |
| Create canonical matrix from `q0` | `0.0` | no |
| Load matrix from the persisted same `q0` | `0.0` | no |
| Former extra `q(R0) → R2` round-trip | `4.440892098500626e-16` | yes |

The diff includes both a unit test that reproduces the extra-round-trip flip and an Android instrumentation test that creates the exact-tie session, commits a source, reloads it, and asserts the original FOV ordering and target IDs. The standalone pure 45° roll remains stable as before. The reported recovery finding is therefore resolved.

## Remaining review

I found no additional concrete correctness bug in the reviewed actual app/session-recovery/guidance/FOV wiring. In particular:

- v2 layout and guidance JSON both receive the persisted start pitch; v2 validation checks that pitch against the persisted start quaternion.
- v1 sessions retain display-based FOV and orientation-shift behavior.
- v2 orientation guidance uses the live pose until a retained source exists, reads the first retained source's pose afterward, and returns to live pose when the source list is empty after undo.
- Session metadata import preserves unknown keys, first-comma values, and last duplicate-key values. `None` preserves inferred GPano fields; `Some(map)` emits only valid parsed optional count/heading attributes.

## Validation limits / test gaps

The numerical boundary repro was run in Python with the Kotlin conversion formulas. I did not run Android instrumentation tests locally; the new test is present for the root CI run. Alignment behavior remains outside this review while its investigation is active.

## Fixed-point and focal-scaled flow follow-up review

**No concrete defect found in the reviewed primitive and Jacobian changes.**

I checked the fixed-point loops for arithmetic and address safety. Dimension doubling and minimum destination widths use checked operations; `required_len` checks `(height - 1) * stride + width`; buffer lengths are checked before indexing. Given the validated shapes and strides, row/scratch indices stay within the lengths checked, while the contract intentionally does not require trailing padding after the final logical row. The 90/10 and half-phase intermediate `i32` expressions fit signed 32-bit even at ±32768; horizontal scratch narrowing uses the intended wrapping `as i16` conversion before the vertical result saturates to [-32767,32767]. The width-2 paths index only the two source samples, both accepted destination widths (2 and 3) follow the endpoint/half phase table, and the final-row flag controls row `height-2` without writing top/bottom borders.

The optimized edge pass still matches the native ordered dependency: it caches the four original edge samples, writes p1, computes p0 from new p1, computes the last sample from cached old p0/last/penultimate, then computes penultimate using new last. The two-pass wrapper preserves that order on both calls and only writes the four edge positions of each logical row; width-6 is safe and stride padding remains untouched.

Validation performed:

- `cargo test --lib fixed_point::tests --no-default-features`: 12 passed.
- Direct Unicorn inverse differential: 240 cases passed; edge differential: 391 cases passed; scalar reference self-check passed.
- Additional direct Unicorn checks for the minimum 2×3 source: 12 cases passed across both output widths, both final-row flags, and moderate/signed-extreme sample vectors. The Rust unit suite has a 2×3/minimum-dimension fixture for the enabled flag and covers the disabled flag on 3×3; this supplemental native check fills the combined minimum-size/disabled-flag gap.
- The analytic optical-flow image-pair test and strict native threshold test both pass after the shared alignment file settled; `cargo test --lib fixed_point::tests --no-default-features` also passed on the final snapshot.

For the focal-scaled `CameraRotationModel` update, the code computes `fx = target_width / (2 tan(target_hfov/2))` and the corresponding `fy` from target height/VFOV. Those dimensions and intrinsic formulas agree with `pixel_to_ray`/`ray_to_pixel`, including when the registration grayscale image has been resized (dimensions change, angular FOV remains constant). The gradients are divided by the recovered producer factor 16, then multiplied by their respective focal lengths, matching the mapped native constraint producer. The existing row variables and Rodrigues update signs are unchanged. The new analytic rotation test supports this correction, and the convergence helper uses the strict `<` comparison to the float32 0.001 value after at least five accepted updates, capped at 50 iterations.

**Parity limitation retained:** the solver still breaks when an update does not improve its independent photometric residual and only returns a result if the best measured residual improves the initial residual. This guard is explicitly outside the recovered native step-norm threshold; it remains a clean-room safety/acceptance condition, so these edits do not establish exact native trajectory parity. No separate production RGB wiring was introduced by the fixed-point helpers.
