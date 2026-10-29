# Checkpoint 222 — native two-pair SVD model brought into registration

Date: 2026-10-29. Target: GCam 8.8.225.510547499.09 ARM64
`liblightcycle.so` SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
This checkpoint integrates already preserved bounded original execution evidence;
**no new complete native-estimator execution or physical device comparison** is claimed.

## Evidence chain

- GCam's estimator `0x30f860` chooses two pairs and dispatches their
  binary32 3×3 covariance through the native SVD at `0x31082c`.
  The candidate branch `0x30fe20–0x3100c4` applies determinant sign correction
  and composes `V * Uᵀ` before prechecking both sampled pairs.
- The scalar and four-lane support comparisons square the f32 dot result;
  their strict threshold admits opposite rays. Both stages now use the same
  **unconverted** candidate matrix.
- The independent Rust SVD prototype in
  `PhotosphereCleanroom/tools/native_svd_prototype.rs` was compared against
  the original ARM SVD, and the complete two-pair output reconstruction
  matched 50 deterministic matrices bit for bit in
  `tools/native_svd_model_probe.py`.
  See the app's `docs/NATIVE_ROTATION_RANSAC.md` for test scope.
- The old app RANSAC used a double-precision orthonormal basis. That maps
  its first sampled pair exactly and differs on the native conflicting-pair
  case (identity versus four-degree rotation) where native uses a
  roughly two-degree least-squares model.

## App port

[App branch](https://github.com/Persie0/PhotosphereCleanroom/tree/parity/native-two-pair-svd-model):
`src/native_rotation_model.rs` takes the standalone finite-input f32 SVD
transcription, caps the iterations at 128 for host safety, reconstructs the
native two-pair covariance and `V * Uᵀ`, and applies the determinant gate.

`src/alignment.rs::rotation_ransac` now feeds that matrix directly to
the original-squared-dot sampled-pair gate and full support scan.
A winning model is then converted to a host quaternion for reporting and
the existing refit fallback. The historic basis helper is retained only
for its explicit comparison tests.

## Open divergences and next probes

1. `rand()` sampling, duplicate samples, seeding and native trial
   increment semantics still diverge from host XorShift64.
2. The complete native refit SVD is not integrated; host f64 SVD still
   handles covariance after original support selection.
3. NaN/unordered-comparison behavior and all rank-deficient singular
   model branches are outside the bounded port; malformed input is
   rejected instead of risking unbounded loops.
4. True source camera calibration and correction objects do not reach
   the production renderer, and seam provenance, large canvas behavior
   and original-device pixels remain unverified.

Next useful controlled probe: execute the complete native `0x30f860`
model selection with a reproducible `rand()` stream and a stored
real-camera ray set. Compare sampled indices, candidate f32 matrices,
support masks, winning rotation and post-refit matrix **separately**;
do not infer whole-system parity from the 50-model corpus.

The public `Persie0/Playground` workflow
`.github/workflows/photosphere-native-ransac-222.yml`
is the isolated validation surface; do not execute CI on the private app repo.

## Final source validation

The third public Playground attempt passed 378 Rust library tests (0 failures, 1 ignored) on app source `43a710430e472531b109df161eda553e4df13244`, merged as `8be4d905`. See [checkpoint222 validation](validation.md). No Android or device-parity checks were executed for this checkpoint.
