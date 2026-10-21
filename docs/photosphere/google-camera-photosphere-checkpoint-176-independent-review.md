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
