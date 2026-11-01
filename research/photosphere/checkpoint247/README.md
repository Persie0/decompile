# Checkpoint 247 — original AddImage-owned StandardRosette forward projection

## Purpose and source identity

Pinned GCam 8.8.225.510547499.09 original ARM64 `liblightcycle.so`
SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Checkpoint 246 [research PR #54](https://github.com/Persie0/decompile/pull/54)
merged after [original ARM64 public run #41242297227](https://github.com/Persie0/Playground/actions/runs/41242297227) completed with **18** first-frame original AddImage-owned native camera-to-world rays, including a nonidentity 90° pose. That verifies original `StandardRosette::+0xa0 = 0x34587c` and the actual retained native camera/pose matrix for a controlled synthetic source image. It did **not** enter original rosette `+0x98` dynamically; its transpose multiplication is evidenced by original disassembly.

## New native experiment

`native_addimage_rosette_forward.py` preserves the checkpoint246 executable original-code setup, native AddImage camera/pose insertions, original camera +0x88 unprojection and rosette +0xa0 camera→world. For the 18 resulting world rays, it executes:

1. Original `StandardRosette::+0x98 = 0x345798` forward projection on **the original world ray** stored in native output, image index 0 and the same AddImage-owned rosette.
2. Original selected camera `LinearCamera::+0x80 = 0x331b54` direct ray projection on **the original unprojected camera ray**.
3. Compare these two original output pixels and compare the original rosette forward result against the original source coordinate, all with explicit **0.003 pixel** error bound.

The original ABI at `0x3457a4..0x34582c` is
`x0=rosette, x1=world ray, w2=image_index, x3=projected source XY out`.
It dispatches the original camera vtable `+0x80` after multiplying the original 9-f32 stored pose by its transpose. No source values, camera pose or pixel products are fabricated inside the instrumented original call; decoded source-image providers remain synthetic as in checkpoint246.

Three controlled original AddImage source sizes and the exact 90° native pose are retained. Expected output after success is **18** native forward camera and rosette pixel pairs, with binary32 bits, validity returns and per-case maximum roundtrip errors.

The [public Playground original ARM64 run #41321329385](https://github.com/Persie0/Playground/actions/runs/41321329385) completed **successfully** on source revision `38cbece03ee5628a47eac91147bd333d2983fc1c`. All **18** original rosette `+0xa0` (unproject) → `+0x98` (forward project) chains, six per synthetic source geometry, returned success. The original forward pixel bit patterns were **exactly equal** to direct original camera `+0x80` projected pixel bits in all 18 cases (maximum direct-source discrepancy **0 px**), including the native 90° nonidentity pose. The source-image pixel → world ray → source-image pixel roundtrip's maximum measured absolute error was **0.00006103515625 px**, within the original stated `0.003 px` tolerance.

The full original output, including 18 input/camera/world/output pixel IEEE754 f32 bit sequences, is retained in `native-addimage-rosette-forward.json`. Compared to checkpoint246, this additionally dynamically executes the original **forward rosette `+0x98`** on cameras and pose matrices actually inserted by the original AddImage first-frame code. This establishes both rosette projection directions and their selected-camera relationship on controlled synthetic sources; it does not establish physical capture/source image ownership.

All GitHub Actions were executed only in public `Persie0/Playground`, using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN` and a hash-pinned original GCam APK/ELF. Source changes after the tested revision consist of this research note and the retained exact JSON oracle; the executed native probe is unchanged.

## Still open

A valid synthetic image provider is not a genuine camera capture. Original feature extraction in the *same* AddImage instance, real lens calibration/correction, original process-wide RNG, native full RANSAC/refit, seams, large output encoding and physical-device pixel comparison remain unverified. The Rust [checkpoint246 raw matrix fix PR #91](https://github.com/Persie0/PhotosphereCleanroom/pull/91) independently awaits public validation of the retained native 18-ray fixture before being merged.
