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

## Original feature extractor detector-level scheduling

[Public original detector-boundary run #41212468007](https://github.com/Persie0/Playground/actions/runs/41212468007) directly executed original processor constructor `0x125998`, original extractor `0x3a2560`, its **complete six-slot** image pyramid, and the detector's original virtual getter at `+0x18`. The getter returned `3000` in both tested byte-backed cases. The probe stops just before the costly original virtual `+0x20` feature-detection call; it is not a keypoint oracle.

[Public original three-level schedule run #41212834007](https://github.com/Persie0/Playground/actions/runs/41212834007) then executed the original ARM64 scheduling loop for **three detector calls** after building the six image slots. Only the expensive virtual detector body at `vtable+0x20` and the later descriptor/ray converter `0x3a2020` were replaced by explicitly empty-result callbacks; the original `vtable+0x18` getter, `vtable+0x10` limit setter, loop, image selection and output-vector progression executed natively.

| Source | Six original pyramid slots | Detector input slots | Native limit arguments to `vtable+0x10` |
| --- | --- | --- | --- |
| 64×48 ramp | 64×48, 33×25, 17×13, 9×7, 5×4, 3×3 | indices 0,1,2 | **3000,751,188** |
| 96×72 ramp | 96×72, 49×37, 25×19, 13×10, 7×6, 4×4 | indices 0,1,2 | **3000,751,188** |

This resolves the earlier apparent mismatch: native `w2=3` chooses three detector *iterations* while the original `0x3a259c..0x3a25bc` constructs six image slots (`w2 + extractor[+0x10] + 1`, with `extractor[+0x10]=2`).

The original limit update at `0x3a2760..0x3a2770` uses arithmetic shift by two and adds one: for the **positive** limits measured here, `next = floor(current/4)+1`. Consequently `3000 → 751 → 188`, **not 189**. An initial checkpoint238 test asserted the preexisting Rust value `189` and correctly failed after recording the original native third call; that expectation was fixed after examining native register values, not by modifying the original binary. The opt-in Rust matcher's `LEVEL_LIMITS[2]` must be corrected to `188`, without increasing its three detector levels to six.

**Limitations:** Detector vcall `+0x20` and `0x3a2020` explicitly return empty synthetic results, so these are detector **schedule** and image-owner oracles only. No original FAST candidate locations, threshold retries, 64-byte oriented descriptors, orientations, feature rays, RANSAC matches or original mobile camera output have been compared. The image source and allocator are VM-backed, original Android/Bionic libc and device rendering are absent.

## Next original detector/descriptor boundary (disassembly evidence, not dynamic feature parity)

Pinned original `0x3a26d8..0x3a2708` establishes the ABI for the next investigation:

- `0x3a26dc`: `x1 = original_pyramid[detector_level_index]`, with `x0` holding the constructed detector; `0x3a26e0..0x3a26e4` dispatches detector `vtable+0x20` to produce the temporary keypoint result at `x2=sp+0x10`.
- `0x3a26f4..0x3a2708` calls original `0x3a2020` with `x0=extractor`, `w1=detector_level_index`, `x2=sp+0x28` (all six pyramid image slots), `x3=sp+0x10` (detector keypoint result) and `x4=level's feature-record output`. This converter is **the next place to establish why six images are constructed for three detector levels**.
- Disassembly of `0x3a2714..0x3a2754` shows the detector-level feature output is a vector of **64-byte records** (`difference >> 6`). For a nonempty vector, the original code multiplies the first two f32 coordinates at record offset `+0x08` by `1 << level_index`. The current empty-result stubs intentionally skip this branch, so the coordinate scale operation is **statically grounded but not yet dynamically compared to actual original keypoint coordinates**. The host's current `scale_factor = (1 << level)` corresponds to this intended scale.

The immediate follow-up is to execute the native detector `vtable+0x20` on controlled *pixel-backed* sources and inspect first returned keypoints at `0x3a2708`, then execute `0x3a2020` with the six native image slots to recover descriptor/orientation/ray bytes and compare against Rust. Do **not** claim feature, matching or full 1:1 parity from the empty-result scheduler.

## Merge and final public validation

Companion [app PR #83](https://github.com/Persie0/PhotosphereCleanroom/pull/83) was squash-merged into `PhotosphereCleanroom/main` at commit `6fa0501d788100e9c97087af070a6dc7a2609948`. The exact PR head `9f681bf3f6a22d0241edb043612c60f3120f39fc` passed the [complete public Playground Rust validation #41213376539](https://github.com/Persie0/Playground/actions/runs/41213376539): **425 passed, 0 failed, 1 ignored**, across eleven test result groups.

Original native runs: [six-slot full pixel output #41211906636](https://github.com/Persie0/Playground/actions/runs/41211906636) (4/4), [feature-detector handoff #41212468007](https://github.com/Persie0/Playground/actions/runs/41212468007) (2/2) and [three-level native schedule #41212924667](https://github.com/Persie0/Playground/actions/runs/41212924667) (2/2). All GitHub Actions executed through public `Persie0/Playground`; no private-repository Actions were invoked.
