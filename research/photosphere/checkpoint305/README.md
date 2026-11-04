# Checkpoint 305 — original RANSAC 50-attempt fallback and shared RNG consumers

## Source and bounded meaning

Pinned Google Camera 8.8.225.510547499.09 ARM64
`liblightcycle.so` SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

The original sampler inside native `0x30f860` draws twice using the
imported Bionic `rand` PLT at `0x3fbf30`, then performs **signed
32-bit** quotient/remainder using `sdiv/msub`, compares selected
indices, and tests the two cross-array rays. On rejection it enters
`0x30fdd4`, increments `w20`, compares the old counter to
`0x31` (49), and retries at `0x30fd60`. Thus exactly **50**
sampling attempts are permitted. Even if all reject, the last pair
continues at `0x30fde8`, with no checked `i != j` guarantee.

`verify_original_rng_consumers.py` audits the exact original
`.rela.plt` imports and all direct calls in this ELF, pins the
original 50-attempt retry opcodes, and uses `.eh_frame` to identify
function owners. It detects five direct `rand` calls:
`0x2d80e0`, `0x2d80e8`, `0x30fd60`, `0x30fd6c`,
`0x31394c`. The `srand` PLT `0x3fbf20` is reached by
the unconditional tail at `0x2d80d8`, so a plain
direct-`BL` scanner would miss its use. This is a static
single-library inventory, not the entire app process.

The newly resolved original `0x31394c` `rand()` shuffle call
belongs to unwind FDE owner **`0x31367c`**, distinct from native
robust RANSAC owner **`0x30f860`**. Both have an original direct-call
ancestry intersecting at **`0x303cf8`**, an RTTI-backed
`cityblock::portable::LineAlignerImpl` method (checkpoint304).
Therefore even within `liblightcycle.so` a single high-level
alignment path can have more than just the two RANSAC draws per
attempt. Static ancestry **does not** prove this shuffle executes,
its order, or the real Bionic state for an individual capture.

## Actually executed original ARM64 retry exhaustion

`native_original_ransac_retry.py` reuses the checkpoint271 original
two-AddImage, 25 matched source-ray native harness. Only the imported
libc `rand` PLT results are declared synthetic inputs.

- Trial 1: original indices `[0,24]`.
- Trial 2: **50 consecutive [0,0] pairs** force all original sample
  attempts to reject; the original code continues anyway with
  `[0,0]` after 100 imported `rand` results.
- Trials 3–550: normal `[0,24]` pairs.
- The original native code executed **550 trials and consumed 1,198
  injected `rand` outputs**, reached original full-inlier SVD/refit
  and returned success (`W0=1`), with 25/25 best inliers.
- Exact nine native binary32 refit words remain:
  `[1065352526,3095659008,1007991760,948164096,1065353217,
  925615104,3155475410,3072467968,1065352527]`.

Evidence: [public Playground #41753748680](https://github.com/Persie0/Playground/actions/runs/41753748680), green. The research script verifies every
single native chosen pair and each trial's cumulative `rand` count,
not merely the final total.

## Companion Rust parity test

`PhotosphereCleanroom/src/alignment_checkpoint305_retry_test.rs` adds a
production-code replay: the **existing** `native_sample_pair` and
`rotation_ransac_with_draws` consume the exact same controlled 1,198
draws and use the original pinned 25 rays, testing selected pair
per trial, attempt count, 550-trial return, 25 inliers and refit
rotation within the existing quaternion-to-matrix tolerance.

**No live sampler or seed changes**: the current XorShift source remains.
There is no original Bionic `rand()/srand()` execution here; the real
device's process-global seed, ordering, cross-library consumers, and
possible Ceres reseeding are still unknown. The full Photo Sphere
camera calibration/correction, seam and final output pixel parity are
not established.

All CI is in public `Persie0/Playground`; GitHub checkout of private
sources uses
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
No Actions execute in the private repositories.
