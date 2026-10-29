# Checkpoint 224 — original RANSAC refit executed and ported

The original ARM64 `0x30f588` refitter has now been executed under
Unicorn 2.1.4, after verifying the exact APK and ELF hashes.
Five controlled complete calls output 45 binary32 matrix words.
The Rust refit SVD implementation matches all 45 bits and is connected
to the app's RANSAC production path, with its previous f64 SVD retained
only as a safety fallback.

The critical representation detail is that the original column-major
`second * firstᵀ` accumulation is consumed as row-major
`first * secondᵀ` by SVD, followed by U sign adjustment and
`V * Uᵀ`.

[Native executed probe, code addresses, and limitations](../../research/photosphere/checkpoint224/full-refit.md).

This does not prove the original global random-sampling stream,
whole-estimator trajectory, runtime camera calibration, or physical
image parity.
