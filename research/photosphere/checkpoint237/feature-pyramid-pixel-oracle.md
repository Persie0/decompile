# Checkpoint 237 — first native feature-pyramid pixel downsample

## Proven original-code execution

The pinned Google Camera 8.8.225.510547499.09 ARM64 `liblightcycle.so` (SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`) now executes **original** image descriptor constructor `0x325770` and the original first-level feature-pyramid downsampling routine `0x311740` through actual pixel arithmetic. The harness supplies a small byte-backed source image with row padding, real generated pixel patterns, the source descriptor's original 8-bit format flag and a VM-backed image allocation. The original routine returns an allocated output descriptor whose actual bytes are captured before cleanup.

[Reproducible bounded native oracle](native_feature_downsample_pixels.py) · [full 14 original source/output pixel pairs](native-feature-downsample-pixels.json) · [successful public Playground run 41162067366](https://github.com/Persie0/Playground/actions/runs/41162067366).

The tested source dimensions and native child outputs are:

| Cases | Native output | Byte comparison against Rust baseline |
| --- | --- | --- |
| ramp 9×7 | 5×4 | identical |
| checker 8×6 | 5×4 | identical |
| XOR 13×11 | 7×6 | identical |
| constant 5×5 | 3×3 | identical |
| checker 2×2 | 2×2 | **diverged: 4/4 bytes** before short-axis fix |
| XOR 3×2 | 2×2 | **diverged: 4/4 bytes** before short-axis fix |
| ramp 17×13 | 9×7 | identical |
| checker 32×24 | 17×13 | identical |
| XOR 6×8 | 4×5 | identical |
| ramp 5×4 | 3×3 | identical |
| checker 2×3 | 2×2 | identical after short-axis fix |
| XOR 3×3 | 2×2 | identical |
| ramp 2×4 | 2×3 | identical after short-axis fix |
| checker 4×2 | 3×2 | identical after short-axis fix |

**Result:** With the native short-axis handling enabled, the app's Rust binomial downsample reproduces **all captured native pixels (zero mismatches) across all fourteen bounded fixtures**. This is an original **first-level** pixel oracle, not full six-slot pyramid or device parity.

## Short-axis discrepancy and resolution

The previous Rust binomial filter applied `[1,4,6,4,1]/16` with clamp-to-border for every axis, even length two. Original `0x311800` branches to its short-width/short-height routines instead of always filtering a short dimension.

- For native 2×2 checker `[0,255,255,0]`, original output is **unchanged** `[0,255,255,0]`; the former Rust output was `[110,169,169,30]`.
- For native 3×2 XOR `[90,73,124,63,44,25]`, original output is `[88,109,56,32]`; former Rust output was `[78,85,58,37]`. The native output applies the horizontal binomial but preserves the two source rows.
- Controlled native 2×3 and 2×4 cases independently validate horizontal-axis passthrough; 4×2 independently validates vertical-axis passthrough. The recovered native geometry remains `floor(W/2)+1 × floor(H/2)+1` and original allocation reports 1 channel, 8-bit code.

Only **opt-in GCam matcher-width registration** applies short-axis bypass. Balanced/default host binomial filtering and dimensions are not changed. Original native 1-pixel-wide cases and larger physical-device images have not been executed in this corpus. For dimension 1, the short-axis handling follows the native `<3` branch shape but is not a measured bitwise image oracle.

## Execution boundaries

The source pixel buffer, source 40-byte descriptor, source stride `W+5`, camera-free direct entry parameters and image allocation are **synthetic host facilities**. Actual constructor `0x325770`, native filtering math and the original destination write loop execute from the pinned ELF; checkpoint211 VM hooks allocate destination memory, initialize the typed descriptor and provide import/relocation support. This **does not** run entire original `AddImage` for the same 14 images; checkpoint236 separately proved the constructor/feature wrapper to first downscale handoff with source pixels deliberately absent. An independent full-path join remains outstanding.

The host's binomial filter and rounding already agreed for all 12 non-divergent cases. No change to filter coefficients or rounding was warranted. Remaining source quality gaps include downsampling multiple original levels, six-slot scheduling, feature detector/descriptor extraction and score comparisons, RANSAC/refit, original camera correction, seams and physical-device output.

## Verification

1. Native public-only original-code run #41162067366: **14/14 images emitted, first-level native source and output bytes archived**.
2. The port's Rust byte-comparison regression reads the original fixture and checks every source pixel and output byte including odd/even and short axes, using `binomial_downsample_gray(..., true)`.
3. Full Rust validation is run only in public `Persie0/Playground`, which checks out the private app source via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. The full Rust suite [Playground run 41162192683](https://github.com/Persie0/Playground/actions/runs/41162192683) **passed 423 tests, 0 failed, 1 ignored** on app revision `fb3129e633abe09876b0445682aff2ebb187bfbf`; the later app PR edits were documentation-only. App [PR #82](https://github.com/Persie0/PhotosphereCleanroom/pull/82) implements the narrow source-backed short-axis correction.

**Merge record:** App [PR #82](https://github.com/Persie0/PhotosphereCleanroom/pull/82) squash-merged to `PhotosphereCleanroom/main` as `21dce25f01f9a470622a2fb36321fa9a7fe42031` after public native run 41162067366 and the 423-passing public Rust run 41162192683. No private repository workflow was invoked.
