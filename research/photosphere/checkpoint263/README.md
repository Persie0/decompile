# Checkpoint 263 — original sampled-pair covariance at native SVD entry

## Goal

Continue the *same actual* second `AlignmentEstimator::AddImage` on the pinned original
Google Camera 8.8.225 ARM64 ELF through native high-level matching,
the real 25-pair ray preprocessing, original `0x30f860` RANSAC,
and original two-index sampler using the **explicit controlled test-only**
`rand()` stream `[0,24]` established in checkpoint262.

Unlike checkpoint262, the emulator **does not stop** at original
`0x30fde8`: it executes the original covariance construction
after selection of indices `W23=0, W8=24`. It stops at the first
original native SVD function entry `0x31082c`, captures
`x0..x7, x30, sp`, the 36-byte input covariance at `x1`,
surrounding ABI memory, and the unchanged original source ray vectors.
The verifier checks the SVD entry was actually reached, the
matrix contains finite nonzero 32-bit values and the insufficient
5-match case never enters this path.

This is **a boundary probe, not complete SVD execution**. It does
not assert original SVD factors, candidate rotation, support count,
refit, accepted registration edge, or final panorama pixels.

## Reproduction

Original APK SHA256:
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`

Original `liblightcycle.so` SHA256:
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`

Run **only in the public `Persie0/Playground`** CI runner using
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
The exact probe/validator commit is pinned by the one-shot workflow.

The `rand()` results are injected at the imported original ELF PLT.
They are **not actual Bionic RNG or device-seed parity**. The existing
single-threaded native mutex placeholder, host libm callbacks,
synthetic grayscale images/identity pose and skipped original
first-frame graph postlude remain limitations.

## Follow-on parity work

Once the original callsite is verified, independently compare its
9×f32 covariance with the existing Rust production
`native_rotation_model` on the **same** actual 25-ray fixture.
Then execute the original SVD and save native factors/candidate
matrix, followed by native sampled-pair gate, support mask, selection,
and final refit. Each step should retain exact original evidence;
do not infer them from the successful callsite alone.

## Validated result

[Public Playground original ARM64 run #41369787853](https://github.com/Persie0/Playground/actions/runs/41369787853)
**PASSED** the pinned ELF/APK SHA checks, both original AddImage scenarios,
original qualified RANSAC sampling, and the verifier's original SVD callsite assertions.
The qualified 128×96 pair selected indices **0 and 24** and reached
actual native SVD entry **`0x31082c`** with `x2=20`.

Original 3×3 SVD input (row-major f32 from actual native `x1`):
```text
 0.11321959644556046  -0.030585600063204765 -0.45064544677734375
-0.030497455969452858  0.05099068582057953   0.009388446807861328
-0.4318685531616211    0.009388446807861328  2.0
```

Original unmodified binary32 bytes are preserved in
`native-original-svd-input-compact.json` (nine little-endian u32 words),
linked to the exact original native execution. The independent host
float32 reconstruction using matched 25-record original rows and camera
intrinsics reproduces **all nine u32 words exactly**. The 96×72 five-match
control remains below native minimum seven, no solver entry.

This establishes **original covariance creation at the SVD boundary**,
NOT original SVD execution, native winning model or Android output parity.
