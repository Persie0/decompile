# Checkpoint 236 — original feature extractor image-pyramid and 8-bit descriptor holder

## Source and scope

Pinned Google Camera 8.8.225.510547499.09, APK SHA-256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, ARM64 `liblightcycle.so` SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

[Reproducible original ARM64 probe](native_extractor_image_helper_probe.py) · [Four retained original-call states](native-extractor-image-holder.json) · [public original binary validation #41159803699](https://github.com/Persie0/Playground/actions/runs/41159803699).

Unlike checkpoint 235, the original extractor `0x3a2560` is **entered and its prologue executes**. It sees extractor initialized byte `+0xd9 = 1`, and its original call at `0x3a25bc` enters native image-pyramid helper `0x3a2e18`. The probe then executes that helper far enough to construct the first image holder and stops **before** next helper `0x311740`. This is still not a feature-point, image-resampling or pixel-equivalence oracle.

## Original call path

`0x125998` feature-parent constructor → `0x11d570` original AddImage → `0x126188` wrapper → `0x3a2560` extractor → `0x3a2e18` image-pyramid setup → `0x325770` native inline image descriptor constructor → **stop at `0x311740`**.

- Extractor's original argument `w2 = 3` originates in processor parent field `+0x134`; the extractor computes `w1 = 6` for the image-pyramid setup call. The former should not be described as a measured keypoint count.
- `0x3a2e18` accepts the supplied image object, six requested pyramid slots and a non-null native vector/container, extends the owner vector and allocates **56 bytes (`0x38`)** for the first child image holder.
- The original constructor `0x325770` receives `x0 = newly allocated 56-byte holder`, `x1 = source [image+8] descriptor`. It copies 32 bytes plus another 8-byte word from the source descriptor into destination `+0x10..+0x37`, i.e. **40 source descriptor bytes**. It checks signed 32-bit field at destination `+0x28` (source descriptor `+0x18`) against the literal `8`; equal takes the short success path and stores `dst+0x10` to `[dst+8]`. The source code/semantic class name and meaning of this `8` are not yet proven; call it the native descriptor format/depth code, not a confirmed RGBA or luma byte count.
- On this bounded path the next original code reaches `0x311740`, with a holder pointer in `x0` and a newly allocated additional object in `x1`, before any pixel function is executed or inferred.

The four original-CPU runs (1600×1200 identity, 1280×960 identity, 1280×960 normalized to 1600, and 3024×4032 portrait normalized to 1600) all passed. All four have native holder field code `8`, stored pointer `holder+8 = holder+16`, and copied width/height binary words from the synthetic input descriptor. The source-camera state and original rosette handoff remain unchanged.

## Synthetic inputs / external shims

The input descriptor is built by the harness with matching width, synthetic decoded height, field `+0x18=8`, and **null backing pixel pointer and unset stride/ownership fields**. The original native constructor did not require a live pixel buffer up to this stop. This does not establish that an actual image object with this incomplete descriptor would be valid for feature detection.

The image provider and insertion callbacks are synthetic, as in checkpoints 231/235; native constructor, AddImage, StandardRosette, feature-wrapper, extractor prologue, pyramid setup and descriptor constructor execute pinned ELF instructions. Imported Bionic `sincosf`, `atan2f`, `tanf` are explicitly replaced by host IEEE754-f32-returning math shims, so bitwise device-libm parity is not established. The Android diagnostic log formatting bypass applies on width-mismatch paths.

This corpus proves a native call boundary and bounded 40-byte descriptor/56-byte holder storage contract **only**. It cannot establish keypoints, orientations, 8×8 descriptors, match ordering, rays, camera correction, native image resampling, nor physical-device panorama image equality. No production Rust/Android behavior was altered.

## Next high-confidence work

1. Recover actual source image descriptor from original image constructor and owner, including valid pixel pointer, row stride, pixel format/depth and allocation lifetime; do not guess missing fields or claim `8` alone is a full pixel format.
2. Execute native `0x311740` and the subsequent original image pyramid on **small, bounded, actual synthetic pixel arrays**, capturing intermediate dimensions and pixel bytes before feature extraction.
3. Compare the original processed image bytes and feature records with host `build_registration_image` / `detect_features`, and only port behavior with original output fixtures.
4. Keep camera-correction, random sampler, seam provenance, device-level large-canvas and source-image calibration parity listed as separate unresolved goals.

The original image-pyramid requests six slots; the Rust alignment currently constructs three registration levels. These numbers refer to distinct internal operations and must not be called a demonstrated level-count mismatch until original `0x3a2e18` outputs and role of those slots are decoded.
