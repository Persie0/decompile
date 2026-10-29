# Checkpoint 223 — native RANSAC pair-selection gate integrated

Date: 2026-10-29. Original target: Google Camera 8.8.225.510547499.09
(`liblightcycle.so` SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`).

## Original evidence

This checkpoint carries forward the **previously executed** Unicorn native
sampler probe in [the app's preserved evidence](https://github.com/Persie0/PhotosphereCleanroom/blob/main/docs/validation/native-ransac-sampler-research.md)
and `tools/native_ransac_sampler_probe.py`, which enters
`0x30fd54–0x30fde8` and intercepts `rand()` calls with controlled integers.
Its four executed cases prove:

- Two independent draws are reduced modulo the **full** match count.
- Equal indices retry; distinct indices are additionally filtered using the
  strict f32 **cross-array** comparison of source ray `a[i]` and
  destination ray `b[j]` with the square of threshold bits `0x3f7f069e`.
- After 50 failed pair attempts the native path uses the last drawn pair,
  including duplicates.
- Direct selection, duplicate retry, cross-ray retry and 50-attempt fallback
  were observed at exactly 2, 4, 4 and 100 `rand()` calls respectively.

These executions use deliberately exact unit axis rays. They do not prove
the complete estimator's hypothesis sequence, SVD result or real-camera
behavior.

## Rust port and comparison

[App branch](https://github.com/Persie0/PhotosphereCleanroom/tree/parity/checkpoint223-native-ransac-sampler)
adds `alignment::native_sample_pair`, injects a draw callback to make
the pair filter independently testable, and wires it into the
checkpoint222 SVD estimator before model construction.
Regression tests reproduce the original four fixture cases and add strict
cross-array and opposite-ray assertions.

The f32 predicate evaluates `dot = ((ax * bx + 0.0) + ay * by) + az * bz`
and `norm_sq(a) * norm_sq(b) * threshold_sq`, using the existing
native-order norm helper. This intentionally does **not** implement
process-global Bionic RNG state. Production still supplies its local
XorShift64 draws; only modulo behavior and the pair filter are ported.

## Still unresolved

- Precise process-global Android `srand` / `rand` state, including
  other loaded consumers, possible concurrency and interleaved calls.
- Original trial counter transitions on determinant-invalid models and
  the full estimator's outer early-stopping behavior.
- Native refit's completed 3×3 SVD and its rank-deficient branches.
- Exact live camera calibration, correction, seam provenance and
  large-canvas/device output comparison.

The host has no claim of complete native RANSAC or physical-device parity.
CI must use **public Playground only** and the private checkout token
`PRIVATE_REPO_TOKEN || GH_TOKEN || GH_RELEASE_TOKEN`.

## Validation

Public workflow: [Playground checkpoint223](https://github.com/Persie0/Playground/actions/workflows/photosphere-native-sampler-223.yml).
Report the exact tested source commit, fixture count and scope after the run;
no passing result is asserted by this research draft.
