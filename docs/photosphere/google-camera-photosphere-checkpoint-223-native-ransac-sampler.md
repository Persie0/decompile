# Checkpoint 223 — native RANSAC sampler control flow

[Detailed evidence and Rust integration](../../research/photosphere/checkpoint223/native-ransac-sampler.md).

Original ARM64 RANSAC draws `rand() % count` independently for both
indices, retries duplicates and cross-array near-parallel rays, and uses
the last pair after 50 failed draws. Four original controlled ARM
executions document the behavior. The app now reproduces the decision
logic while retaining a deliberately nonidentical host RNG stream.
No camera, seam, full-estimator or physical-device parity is claimed.
