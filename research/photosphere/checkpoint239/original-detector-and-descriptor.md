# Checkpoint 239 — original native keypoints, score ranking, feature conversion, 64-byte descriptors

## Pinned source and actual executed code

Original Google Camera 8.8.225.510547499.09 native ARM64 `liblightcycle.so` SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

The original `0x125998` processor constructor, `0x3a2560` extractor, full six-slot original `0x3a2e18` image pyramid and detector virtual method **`vtable+0x20 = 0x39f0d8`** execute on deterministic grayscale pixels. The original detector then returns into `0x3a26e8`; the original **`0x3a2020` converter** executes with the real native detector vector and the six original native image slots, and returns into `0x3a270c`. All image-filter instructions, native feature detection, candidate scoring, suppression, descriptor creation and stores run from the pinned ELF. Input bytes are synthetic, and allocator/ELF imports/host math hooks are still simulated via the checkpoint211 VM. No original JPEG decoding or physical device comparison.

- [Original detector probe](native_detector_original_pixel_probe.py), [full five-case native score/XY records](native-detector-keypoint-score-xy.json), [public original detector validation 41215084577](https://github.com/Persie0/Playground/actions/runs/41215084577).
- [Original descriptor converter probe](native_feature_converter_probe.py), [9 original full 64-byte descriptors/directions](native-feature-descriptor-pixels.json), [public original descriptor validation 41215755597](https://github.com/Persie0/Playground/actions/runs/41215755597).

## Real detector output

The native `0x39f0d8` method writes a **vector of 12-byte records**, observed as native 32-bit score and two binary32 pixel coordinates. Records are ranked in descending score order.

| Deterministic input | Native detector points | Verified example |
| --- | ---: | --- |
| Ramp 64×48 | 0 | Empty detector result |
| 8-pixel checker 96×72 | 0 | Empty |
| 4-pixel checker 96×72 | 0 | Empty |
| Bright square 96×72 | **4** | (9,9), (86,9), (9,62), (86,62); native scores all 18207 |
| Deterministic noise 96×72 | **138** | Top result (38,4), score 17750 |

All **142** original detector points and scores across these cases were captured, not imputed from the host implementation.

## Difference from current Rust FAST candidate stage

For the controlled bright square image, Rust's existing raw FAST-9 circle test at threshold 90 generates **24 candidates**; the original native detector emits 4 scored and ranked candidates. All four native coordinates occur in the raw host FAST set. For the noise input, Rust's raw candidate counts at thresholds 90, 55, 20 and 15 are **118, 511, 1555 and 1763**, respectively. The original emits 138 ranked candidates; all 138 native XY positions belong to Rust's raw threshold-15 set, while only 14 belong to threshold-90's set. The original detector's threshold retry, score computation, nonmaximum suppression, candidate count and rank semantics are **not replicated** by Rust's raw preselection; selected final feature outputs cannot be called 1:1. The count comparison is for `fast_candidates_at_threshold`, not `detect_features` after orientation/margin/patch filtering.

[App's native-data comparison test](https://github.com/Persie0/PhotosphereCleanroom/blob/main/src/alignment.rs) uses the native score/XY fixture as regression input and verifies each native XY is reachable from the lowest raw host FAST candidate set; it deliberately does not assert native selection or ranking parity.

## Real feature conversion: original `0x3a2020`

In the converter, `x4` identifies a **24-byte selected feature vector slot** inside the parent owner vector whose three 24-byte slots occupy 72 bytes. An initial host inspection mistakenly read `[parent+0x170]` as the selected feature vector and reported a 72-byte result; this was a harness-owner mistake. Following the actual `x4` pointer at the native `0x3a2020` entry corrected the capture and the original output record length is conclusively **64 bytes**.

| Source | Native detector candidates | Native converted 64-byte features |
| --- | ---: | ---: |
| Bright square 96×72 | 4 | **0** |
| Deterministic noise 96×72 | 138 | **9** |

The native converter's output vector has records with two f32 pixel coordinates at offsets **+8,+12**, f32 direction at **+16,+20**, and a nested 64-byte descriptor vector with start/end/capacity at offsets **+40,+48,+56**. All nine nested **64-byte raw descriptor arrays** were read from native Unicorn memory before cleanup. The first 8 header bytes and optional fields **must not** be guessed from this bounded observation. The zero square output is compatible with native border or descriptor filtering but that *cause* remains to be proved by tracing the converter.

The native orientation and 64-byte descriptors in the noise image visibly differ from current host Sobel orientation and `oriented_patch` calculations on the same deterministic pixel buffer. In particular, differences need byte-for-byte analysis in the Rust fixture audit before rewriting orientation or patch parameters. Do **not** infer the original detector's candidate scoring or orientation from a few output examples; recover original intermediate writes and compare them.

## Remaining scope

This checkpoint stops at the **first** detector level after `0x3a270c`. It does not execute the extractor through all three nonempty converted levels, the downstream 64-byte record scaling at `0x3a2730..0x3a2750`, the original JNI handoff, camera calibration/correction, RANSAC input/matching, seam provenance or device-level panorama output. Original PNG/JPEG decode, Bionic details and full AddImage source lifetime also remain open.

Recommended next work: trace `0x39f0d8` detector ranking/score and threshold retry, trace `0x3a2020` orientation/bin/patch output, perform exact descriptor bit comparison with the Rust fixture, then integrate only source-proved changes into the GCam opt-in profile.

All GitHub Actions were run exclusively in **public** `Persie0/Playground` using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. No workflow ran in either private repository.

## Verified host-to-original descriptor discrepancy (Rust, not JS approximation)

[Public Playground Rust run #41216007048](https://github.com/Persie0/Playground/actions/runs/41216007048) tested `PhotosphereCleanroom` PR #84 source SHA `2d55d658c190c5b679b61eb31e6d3f45ba2bdf7c`. The actual production `feature_orientation` and `oriented_patch` functions were called on the **same deterministic noise input and same nine original native feature XY points**. All descriptor bytes and direction vectors came from real original `0x3a2020` execution, not guessed host data.

**Result: 572 mismatched descriptor bytes of 576** (nine 64-byte descriptors). The native-vs-Rust orientations also differ for **all 9/9** cases using a 0.999 dot threshold. The targeted diagnostic test passed because it expressly measures the mismatch, not asserts nonexistent parity. The complete Rust suite then passed **427 tests, 0 failed, 1 ignored**. This establishes concrete unported native orientation and descriptor behavior; it does *not* identify a validated replacement algorithm, which must come from the original ARM64 converter's intermediate computations.

## Merge record

Companion [PhotosphereCleanroom PR #84](https://github.com/Persie0/PhotosphereCleanroom/pull/84) squash-merged into app `main` as `304d8c49ef61355bc295cc90dd354e5c782d4a75`, after public [native original detector #41215084577](https://github.com/Persie0/Playground/actions/runs/41215084577), [native descriptor converter #41215755597](https://github.com/Persie0/Playground/actions/runs/41215755597), and [427-passing full Rust #41216007048](https://github.com/Persie0/Playground/actions/runs/41216007048). The app PR intentionally ships original fixtures and an audit, not an unsupported detector/orientation rewrite.
