# Checkpoint 244 — Original ARM64 feature conversion at all three levels

Original Google Camera 8.8.225.510547499.09 native `liblightcycle.so` SHA-256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Evidence A: original detector and converter

[Original ARM64 public run #41229560653](https://github.com/Persie0/Playground/actions/runs/41229560653) executes the **original** `0x3a2560` feature-extraction scheduler, all six original native grayscale-pyramid images, the real original detector virtual `+0x20=0x39f0d8`, and the original native descriptor/direction converter `0x3a2020`. There is no detector or converter output stub. Original machine code is executed in Unicorn; the grayscale source and VM imports are controlled simulations, not Android JPEG/camera inputs.

| Input | Original detector score/XY counts L0/L1/L2 | Original converted 64-byte features L0/L1/L2 |
| --- | --- | --- |
| 96×72 deterministic noise | 138 / 31 / 3 | **9 / 0 / 0** |
| 128×96 deterministic noise | 233 / 55 / 6 | **47 / 0 / 0** |
| 192×144 deterministic noise | 500 / 120 / 14 | **220 / 9 / 0** |

All **285 converted features** across these cases have native pixel coordinates, original direction values/underlying 32-bit representations, and all 64 descriptor bytes in [native-full-converter-oracle.json](native-full-converter-oracle.json). The nine 96×72 level0 descriptor byte vectors are **identical** to the independently captured checkpoint239 original converter oracle.

The absence of converted level2 points on these inputs is expected from small pyramid geometries and conversion margins; a zero-feature case does not prove nonempty level2 converter parity.

## Evidence B: original converter with *synthetic* detector XY

[Public original ARM64 run #41229736258](https://github.com/Persie0/Playground/actions/runs/41229736258) replaces **only** detector `vtable+0x20` with explicit controlled 12-byte keypoint records for a 256×256 noise source. The original six-image native pyramid, original three-level scheduler, **unmodified original `0x3a2020` converter**, original orientation/patch and native stores execute normally. It produced **4 / 3 / 2 nonempty** converted features for the three levels. The full nine original feature records are retained in [native-injected-converter-oracle.json](native-injected-converter-oracle.json). These injected coordinates are **not** native FAST detector outputs, and this must not be described as complete detector-level2 parity.

## Rust comparison

Companion [PhotosphereCleanroom PR #89](https://github.com/Persie0/PhotosphereCleanroom/pull/89) contains both original data fixtures and test functions that call Rust's current GCam-compatible `binomial_downsample_gray`, `detect_features_with_native_patch_source`, `native_feature_orientation` and `oriented_patch`. The original level0-2 converted coordinate sets, directions and descriptors are compared to independent original ARM64 outputs, including level2 injected samples. [Public Playground Rust workflow #41229962567](https://github.com/Persie0/Playground/actions/runs/41229962567) runs both targeted tests and the complete Rust suite; the two targeted tests passed. The complete suite result must be checked before merge.

## Native post-conversion coordinate scaling

The original extractor's source `0x3a2730..0x3a2750` multiplies output coordinates of each 64-byte feature record by `1 << level_index` after descriptor conversion. [Public original ARM64 scaling validation #41230075401](https://github.com/Persie0/Playground/actions/runs/41230075401) **passed** after executing those exact instructions with explicit detector-only keypoint injection. It captured the post-converter data at `0x3a2754`:

| Level | Before native scaling | Original scaled XY |
| --- | --- | --- |
| 0 (×1) | (48,48), (96,80), (128,128), (200,170) | (48,48), (96,80), (128,128), (200,170) |
| 1 (×2) | (40,40), (64,64), (90,90) | (80,80), (128,128), (180,180) |
| 2 (×4) | (32,32), (33,33) | (128,128), (132,132) |

The reproducible probe is [native_injected_scaling.py](native_injected_scaling.py); exact original outputs are retained in [native-scaled-converter-oracle.json](native-scaled-converter-oracle.json). Companion app regression compares the original scaled XY to Rust `build_registration_image` native per-level scale metadata. This is original **coordinate scaling with injected detector points**, not full device/calibration equivalence.

## Remaining 1:1 parity gaps

This proves bounded synthetic feature direction and descriptor behavior only. It does not establish original per-feature ray/intrinsic payload, JPEG/camera decoding, calibration/correction, matching/ratio/RANSAC sampling and refit, seam provenance/graphcut, large-canvas rendering or physical device output. Exact original order among equal-score detector keypoints is also not proven. Validation runs only in public `Persie0/Playground`, never private repository Actions.
