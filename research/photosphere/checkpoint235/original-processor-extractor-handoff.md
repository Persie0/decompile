# Checkpoint 235 — original AddImage feature processor and extractor-entry handoff

## Audited original and bounded test

Original Google Camera 8.8.225.510547499.09, APK SHA-256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, ARM64 `liblightcycle.so` SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

[Reproducible native script](native_processor_handoff_probe.py) · [four original ARM64 execution records](native-processor-handoff.json) · [successful public Playground run 41156899101](https://github.com/Persie0/Playground/actions/runs/41156899101).

Checkpoint 231 reached original `AlignmentEstimator::AddImage` wrapper call `0x11d9c8` with a **null** feature-processing parent, because the synthetic estimator omitted `+0x08`. Checkpoint 233 separately executed the original feature processor constructor `0x125998`, confirming its original oriented-patch extractor subobject at parent `+0x10`. Checkpoint 235 connects these two native paths inside the same controlled VM.

Four first-image geometries (1600×1200 matched, 1280×960 matched, 1280×960 normalized to 1600, and 3024×4032 portrait normalized to 1600) execute:

1. The **original** `0x125998` feature-parent constructor, initializing the detector pointer, extractor vtable, 16×64 oriented patch tables, and extractor byte `+0xd9 = 1`.
2. The **original** `0x11d570` AddImage prefix, cloned camera, original StandardRosette image/pose insertions, feature-record/vector setup, provider count checks, image-width check, and registration bitset.
3. The **original** feature wrapper `0x126188` called at `0x11d9c8`, including native StandardRosette `+0x30` dispatch and original orientation/subobject preparation at `0x3a1da0`.
4. The CPU reaches **the original extractor entry `0x3a2560`**, where the probe records registers and stops **before executing the extractor body**. No image feature, descriptor or ray is fabricated or claimed.

## Four-case original ABI result

In all four cases the native wrapper reached `0x3a2560` with:

| Register | Observed value / source |
| --- | --- |
| `x0` | `processor + 0x10` — actual constructed extractor subobject |
| `x1` | synthetic input image object pointer from the AddImage caller |
| `w2` | `3`, loaded from original constructor's `processor + 0x134` |
| `x3` | `processor + 0x170`, native output/feature vector address |

The earlier checkpoint231 prose described `+0x134` as a feature count, but the original constructor initializes it to **3 before any image pixels or features are processed**. Treat it as a processing configuration/level-count word until its uses and semantics are verified. It must not be mistaken for a measured number of detected keypoints.

All original AddImage source-camera words were unchanged. Both original StandardRosette cameras remained distinct cloned owners with null correction pointers. Registration bitset and provider count assertions inherited from checkpoint231 passed. Original processor `+0x78` detector pointer is nonzero and extractor initialized byte equals one.

## External math and native-object limits

The constructor's imported `sincosf` is explicitly replaced with host trigonometry rounded to binary32, as in checkpoint233. The original wrapper invokes ELF PLT `0x3fbc30` whose resolved symbol is **`atan2f`**; the probe injects host `math.atan2` rounded to f32 and archives the call output. The tested zero-orientation fixtures yielded f32 zero. This does **not** prove Android Bionic's `sincosf`/`atan2f` bitwise results for general angles.

The source image descriptor, width and indexed image providers remain synthetic; `tanf` and Android diagnostics are also shims. The native AddImage, constructor, rosette, wrapper, and intermediate subobject routines otherwise execute original pinned ARM64 instructions. The processor construction and extractor entry are a verified original call boundary **not** a full native original image processing or feature-extraction oracle.

The first public run [41156719229](https://github.com/Persie0/Playground/actions/runs/41156719229) failed initially at an unresolved wrapper PLT import `0x3fbc30` after entering the original wrapper; its retried attempt 2 passed all four once the verified `atan2f` shim was added. A final run [41156899101](https://github.com/Persie0/Playground/actions/runs/41156899101) passed again with stricter `x0/x1/w2/x3` assertions, and its complete JSON was retained in this research tree. All Actions ran in the **public Playground repository**, using checkout credentials `PRIVATE_REPO_TOKEN || GH_TOKEN || GH_RELEASE_TOKEN`; neither private repository ran Actions.

## Next exact parity dependency

Reconstruct the original image-owner / pixel-buffer layout and valid feature-processor input descriptors, and execute `0x3a2560` on controlled real image bytes. Record native per-level keypoint coordinates, orientation bins, 8×8 descriptors and camera rays before replacing host detector/gray-resize assumptions. Avoid entering the original extractor on fabricated image state and claiming a 1:1 result. Native RNG state, camera correction provenance, seams, large-canvas and physical-device pixel equality remain separate open gaps.

No production Rust or Android behavior is changed in checkpoint235: the active host already uses three feature pyramid levels, but that structural similarity does not establish exact original feature ordering or output.
