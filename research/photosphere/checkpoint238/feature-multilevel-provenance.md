# Checkpoint 238 — original six-slot feature pyramid pixel oracle

## Source and execution boundary

Pinned GCam 8.8.225.510547499.09, `liblightcycle.so` SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

[Standalone original ARM64 six-slot executable probe](native_feature_multilevel_probe.py) · [Retained native original level pixels and traces](native-feature-multilevel-pixels.json) · [Public-only native validation #41211906636](https://github.com/Persie0/Playground/actions/runs/41211906636).

The original `0x3a2e18` feature-image pyramid routine was invoked with its native image-wrapper argument and a six-element output owner whose image-pointer vector occupies `+0x08..+0x1f`. The **original** `0x325770` constructor allocates and clones a 40-byte typed source descriptor into its 56-byte holder, then the original `0x311740` executes **five successive image downsample calls**, allocating each subsequent image holder and writing its pixels from the pinned ELF instructions. Bounded 8-bit input images are synthesized with five bytes of non-image padding at the end of each row; image allocations and selected imported services are supplied by the existing checkpoint211 VM host shims, not by Android/Bionic.

The original routine creates `n` holders for `n` requested slots and executes exactly `n-1` native downsample calls. It stores IEEE754 `0.5f` at the image-pyramid owner `+0x20`; the current bounded probe verifies the original native implementation path but does not infer the meaning of that scalar.

## Native byte comparison (four complete original runs)

| Source | Original pyramid dimensions | Native filtered levels | Byte mismatches against Rust |
| --- | --- | ---: | ---: |
| 17×13 ramp | 17×13 → 9×7 → 5×4 → 3×3 → 2×2 → 2×2 | 5 | 0 |
| 32×24 checkerboard | 32×24 → 17×13 → 9×7 → 5×4 → 3×3 → 2×2 | 5 | 0 |
| 41×31 XOR | 41×31 → 21×16 → 11×9 → 6×5 → 4×3 → 3×2 | 5 | 0 |
| 8×6 checkerboard | 8×6 → 5×4 → 3×3 → 2×2 | 3 | 0 |

Across **22 retained original image-slot outputs (18 filtered levels)**, each original dimension and every original pixel matches the host's existing GCam opt-in binomial filter, including the 2×2 fixed-point image. Public Playground native run #41211906636 passed 4/4 full-pyramid cases. The Rust fixture regression independently reproduces all levels using repeated `binomial_downsample_gray(..., true)`.

## What this does *not* prove

- Calling original `0x3a2e18` directly with a controlled source is not the same as executing full native `AlignmentEstimator::AddImage`. Checkpoints 235/236 established the original AddImage-to-pyramid argument lineage separately; this checkpoint joins the actual pyramid pixels through the original native helper.
- Native extractor requests six slots for the checkpoint236 `w2=3` configuration, but the **meaning** of six versus the host Rust's three feature-detection levels remains unverified. There may be different native detector-stage scheduling than one feature detector per image slot. Do not blindly double feature detection or introduce new matching levels without observing the original detector iteration, its scale values and keypoint output.
- Feature detector virtual methods, thresholds, keypoints, descriptor orientation and ray unprojection have not run in this probe. No production feature-matching algorithm changed.
- Real original JPEG decode/format/row strides, ownership, Bionic math, camera calibration/correction, seams and device-level panorama image fidelity remain open.

## Next investigation

Execute original `0x3a2560` feature extractor *after* pyramid construction using a real small byte-backed image, capture detector calls and the original pyramid slot indices before invoking native feature-point code. Then feed larger synthetic patterns to the original feature detector, capture keypoints and descriptors, and build direct Rust comparison fixtures. Prefer recording the exact five/effective detector entries before changing the Rust level count.
