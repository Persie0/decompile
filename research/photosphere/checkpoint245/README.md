# Checkpoint 245 — Original feature pixels joined to null-correction camera rays

Pinned Google Camera 8.8.225.510547499.09 ARM64 `liblightcycle.so`
SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Original ARM64 execution

[Original native camera + feature-ray execution in public Playground #41233946179](https://github.com/Persie0/Playground/actions/runs/41233946179) passed. The probe first reads original feature coordinates from merged checkpoint244's original `0x3a2020` converter and native post-converter `1×/2×/4×` scaler.

It then executes **unmodified GCam camera methods** from the pinned ELF, starting from explicitly chosen synthetic field of view. Native constructor `0x331344` creates the 1600×1200 camera. Original reconstructing clone `0x3315f8` runs twice (builder and factory), original two-dimensional resize `0x3317bc` maps that camera to the supplied synthetic decoded image geometry, original pixel unprojection `0x331c38` produces binary32 3D rays at every captured feature XY, then the original estimator-like camera clone and native width-only normalization `0x331690` run. Every intermediate 9-word camera state is retained, plus all imported tangent argument/result bits.

| Synthetic camera geometry | Explicit FOV | Feature XY sources | Original unprojected rays |
| --- | --- | --- | ---: |
| 256×256 | 62° | 9 checkpoint244 converter features, including 2 native converted level2 results from detector-only injection | **9** |
| 192×144 | 68.25° | 19 selected original detector+converter features, including all nine naturally detected native level1 converted features | **19** |
| **Total** | | | **28** |

Both paths recorded **six** original native camera states each, 12 total. Every pixel input and every native ray component is stored as IEEE754 binary32 bit representation in [native-feature-camera-rays.json](native-feature-camera-rays.json). Original camera correction pointer `+0x30` stayed null in all recorded states. Imported `tanf` uses Python host `math.tan` rounded to binary32; its exact inputs/outputs were recorded, so Rust can replay those f32 values and check the rest of native arithmetic byte-for-byte without relying on its own libm.

## What the test does and does not establish

This **cross-joins separately observed original methods** with original converter feature XY; it does not execute the full native `AlignmentEstimator::AddImage` or claim a live session really chooses this particular camera. The original feature extractor may be attached to a calibrated camera or correction model in a real device. The selected FOVs, feature images and camera geometry here are synthetic.

The original camera uses a negative-Z forward axis, with rays of the form `((x-cx)*inv_fx, -(y-cy)*inv_fy, -1)`. Rust's public alignment ray has positive-Z forward. Reflecting the original Z coordinate before normalizing permits a bounded comparison to the cleanroom camera-frame function **only for explicit square-pixel, null-correction, synthetic camera FOVs**. It is not evidence for all native rosette camera poses and lens variants.

Companion [PhotosphereCleanroom PR #90](https://github.com/Persie0/PhotosphereCleanroom/pull/90) adds two original-oracle regressions: one compares all original camera words and **28 rays bit-exactly** against `NativeLinearCamera`, injecting the measured native `tanf` results; the other checks the public-frame mapped and normalized 3D feature rays with a declared f64 tolerance. No runtime camera selection is changed without real calibrated-session provenance.

## Still unverified

Real Android JPEG source dimensions and correction objects, rosette pose and complete live feature-to-camera association, refit/random sampling, seam selection/graphcut, final panorama pixels and original handset output. Original `tanf` execution here is a host shim, not Android Bionic. All CI is restricted to public `Persie0/Playground` with the existing token-secret fallback, not Actions in either private repository.
