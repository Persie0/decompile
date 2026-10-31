# Checkpoint 240 — original level+2 orientation and patch provenance

## Scope and pinned original binary

Google Camera 8.8.225.510547499.09 ARM64 `liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

The prior checkpoint239 original native detector `0x39f0d8` and feature converter `0x3a2020` yielded nine real 64-byte descriptors on deterministic noise. Rust's old orientation/patch path differed in 9/9 vectors and **572/576 descriptor bytes** at the same original XY positions. This checkpoint isolates the **original** native image source and rotated pattern selection using real ARM64 instructions and VM memory from the original converter.

- [Original native converter and sampler disassembly](native_feature_converter_disassembly.py), [public pinned disassembly run #41216725544](https://github.com/Persie0/Playground/actions/runs/41216725544).
- [Dynamic original converter pattern-selection probe](native_converter_selected_pattern_probe.py), [exact gradients, 16 selector vectors, nine selected bins, nine patch-source image records](native-orientation-and-patch-selection.json), [public original run #41217095345](https://github.com/Persie0/Playground/actions/runs/41217095345).

## Root cause 1 — orientation and descriptor use image level+2

The original converter receives a vector of **six image holders** from `0x3a2e18` and a detector-level index `L`. The original instruction sequence `0x3a20a8..0x3a20d8` loads the extractor's integer mode `[x20+0x10]=2`, computes `L+2` and selects image holder `pyramid[L+2]` into `x21`. Separately, `pyramid[L]` is used to check original image-scale feature bounds and output base coordinates.

At original `0x3a220c` and `0x3a2210`, the feature's floating source coordinates are integer shifted right by 2: `orientation_x = source_x >> 2`, `orientation_y = source_y >> 2`, under the observed positive-coordinate inputs. At original `0x3a2220`, the Sobel 3×3 gradient reads the **`pyramid[L+2]`** pixel pointer; original `0x3a2368..0x3a23b0` normalizes that gradient into record fields `+0x10/+0x14`.

At original `0x3a218c..0x3a21a0`, the output patch sampler `0x3a1f18` is explicitly called with **`x2=x21`** (again `pyramid[L+2]`) and the selected native rotated pattern. The original sampler's 64-byte normalization and image byte stores were already traced in checkpoint42, but earlier host `oriented_patch` had sampled `pyramid[L]` instead.

For nine native features in a controlled 96×72 noise input at detector level 0, the actual native sampler source was **25×19 = pyramid[2]**, and its centers were:
`(8,8),(12,10),(11,8),(9,7),(15,9),(8,9),(12,8),(14,9),(9,10)`. Each equals the corresponding original feature XY divided by 4 using integer truncation. Original Sobel integer gradient pairs and original normalized f32 vectors from this image are recorded in the JSON fixture.

## Root cause 2 — native selector vectors have a different bin convention

The original `0x125998` constructor's selector at `extractor+0x50` points to **16 ordered signed 32-bit pairs**. The original `0x3a2250..0x3a2364` selector computes `score = gx * pair_x + gy * pair_y` and retains the winning pattern index. The actual original selector table starts **`(0,255)`**, not the balanced host's approximate cosine table starting `(255,0)`.

Observed original ordered selector pairs:

```text
(0,255), (97,235), (180,180), (235,97),
(255,0), (235,-97), (180,-180), (97,-235),
(0,-255), (-97,-235), (-180,-180), (-235,-97),
(-255,0), (-235,97), (-180,180), (-97,235)
```

For the nine original features the actual native winning rotated-patch indices were exactly **[14,13,8,6,14,1,10,11,14]**. The probe independently recorded each signed Sobel pair from original `0x3a2368`, the selected index, `pyramid[2]` dimensions, and sampled coordinates before invoking the original `0x3a1f18` sampler.

## Ported behavior and exact verification boundary

The GCam matcher-width opt-in path now constructs all six native binomial pyramid images (previously only three host matching images), still runs the detector only on slots 0..2, but uses `pyramid[L+2]` to calculate direction and the rotated descriptor. It uses the original 16-selector integer table to select an existing checkpoint233 native oriented-offset bank. The balanced/default orientation and 3-image profile remain untouched.

When using **original native winning bins and level+2 image**, the Rust oriented 64-byte patch formula already reproduces the original **all 576/576 descriptor bytes** across nine real native features. The Rust regression additionally computes the native selector index itself, validates exact signed gradients and normalized direction, and compares those complete bytes from the source fixture. It should also verify the actual opt-in detector-generated descriptor at each native XY location, without claiming that Rust chooses those nine points with original score/rank/NMS.

### Still unverified

- Native detector `0x39f0d8` scoring, nonmaximum suppression, threshold retry, feature count and rank/order; raw Rust candidate coverage is **not** candidate-set parity.
- Original converter results for *all three detector levels*, alternate extractor config values, zero-gradient tie branches and real-camera format/pixel lifetimes.
- Camera rays, calibration/correction, RANSAC/refit, seam provenance and device-level output. Synthetic source bytes, VM-provided image allocation and emulated external libm remain limitations.
- Full 1:1 panorama parity is **not** claimed. Public-only Playground Action validation is required before merging.

## Final public Rust verification

[Public Playground app validation #41217847365](https://github.com/Persie0/Playground/actions/runs/41217847365) passed on exact `PhotosphereCleanroom` source `308e8df3b267375aa22113ed5b9200a55bf80e06`: original gradient, selector/bin, orientation and complete 576 byte fixture targeted test passed; subsequent **full `cargo test --locked` passed 428 tests, zero failures, one ignored**. The original source is still `0x3a2020` pinned ARM64; full keypoint/NMS and physical-device parity remain open.

## Merge record

Companion [PhotosphereCleanroom PR #85](https://github.com/Persie0/PhotosphereCleanroom/pull/85) was squash-merged into app `main` as `85f3d6cd222845633fc3a061b70c963cb5895989` following public original-code oracle #41217095345 and final full Rust #41217847365 (428 passing, 0 failing, 1 ignored; targeted native oracle separately passed). The opt-in native-mode orientation/descriptor source is now production code, while native detector score/rank/NMS and device output fidelity remain unresolved.
