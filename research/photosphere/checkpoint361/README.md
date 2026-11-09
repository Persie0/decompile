# Checkpoints 361–363 — batched Photo Sphere parity investigation

Original Google Camera 8.8.225 ARM64 `liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

This batch deliberately combines **three separate gaps** and uses **one grouped public Playground validation** rather than creating a GitHub Actions run for every minor edit.

## 361A — real native RANSAC/refit rotation as pair-constructor ABI input

The source-original checkpoint270 captured a 9×f32 output from actual descriptor matches, 550 original RANSAC iterations and 25-inlier native refit (test-controlled 1,100 `rand()` results). The checkpoint361 harness checks its original binary checksum, native success/inlier/count flags and exact 36-byte output. It passes those exact 36 bytes as the **first** camera-rotation ABI input for pair 0 and the **second** input for pair 1. The other pairs retain controlled rosette inputs.

This demonstrates numerical ABI compatibility and the downstream original `0x316e24` pair constructor/append/solver/FOV path using a *source-generated* refit matrix instead of only hand-written Z rotations.

**Critical qualification:** This is a host-supplied boundary from one previously verified original native capture into a second VM. The original AddImage does **not** necessarily use the RANSAC refit as either of these camera-pose matrices. It is NOT a natural, unchanged original matcher→pair-def/use execution and must never be described as such.

## 361B — original solver residual branch on actual native AddImage pairs

After original camera construction, native pair creation/append, solver cursor and real provider/child getters in the same VM, checkpoint361 resumes unchanged source instructions from `0x128d84` through the 13 observed original empty 36/28-byte residual branch PCs to `0x128b10`. The pair record, all camera children, provider pointers and metadata must be unchanged, and the finalizer must then copy all five native-created pairs into a separately allocated FOV owner buffer.

**Critical qualification:** Nested row vectors remain empty and callbacks do not build native residual observations. The nonempty solver/Ceres branch is not verified.

## 362 — actual AddImage pair-matrix producer source survey

The checksum-locked static scanner disassembles the complete `0x11db70..0x11de4c` AddImage acceptance/producer region, pins its high-level matcher call, accepted return branch and source pair constructor/register ABI, and records all stack-relative instructions/direct calls. It is intended to locate the *actual* definitions of `[SP+0x1a0]` and `[SP+0x170]`; the report explicitly keeps that provenance unresolved.

## 363 — Rust ownership and construction cleanup

The Rust compatibility model previously called `native_create_and_handoff_addimage_pair` once per source pair during the graph build. That helper redundantly allocated a deep-copied FOV snapshot on every append although the original FOV transfer only happens once in the finalizer. Split out `native_append_addimage_pair_to_estimator` and use it in the graph pipeline; preserve the old compatibility wrapper for existing tests/callers. This avoids O(n²) intermediate copies and correctly models the delayed ownership transfer. This model is isolated and does **not** modify production image stitching.

## Remains open

- Actual original AddImage matcher output → stack camera-pose matrix def-use and live call chain
- Bionic RNG and math, real sensor intrinsics/correction
- Nonempty 28/36-byte solver observations, Ceres optimization, status5→0 on real images
- Original seam/graph cut and multiband output provenance, captured-device JPEG pixels

All Actions must be run in public `Persie0/Playground` only, private source checked out read-only at exact SHA using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`; original ELF is deleted before artifacts.
