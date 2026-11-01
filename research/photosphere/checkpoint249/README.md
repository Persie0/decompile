# Checkpoint 249 — original feature extractor returns to original AddImage

## Source identity and prior verified boundary

GCam 8.8.225.510547499.09, original `liblightcycle.so` SHA-256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Checkpoint 248 [PR #56](https://github.com/Persie0/decompile/pull/56)
merged after executing the *original* `AlignmentEstimator::AddImage
0x11d570` into the original three-level detector and native descriptor
converter in one ARM64 execution. All 56 converted feature XY, direction
and descriptor records matched independently executed native checkpoint
244 outputs **bit for bit**.

## New boundary

Checkpoint 248 stopped by redirecting `0x3a2784` to the emulation
sentinel, **before** the feature extraction function and original
`0x126188` wrapper returned. The new
`native_addimage_extractor_return.py` leaves the original extractor's
post-processing unmodified and targets the original `AddImage` return
callsite `0x11d9cc`. It records the native feature vector,
original feature-state owner, and returned W0 **before** running the
later matcher/registration instructions.

The initial probe failed with `UC_ERR_EXCEPTION` after reaching the
original feature mapper's `0x125c00` call through original
StandardRosette `+0xa0`, then unresolved import `0x3fbc60` to
address 0. Original checkpoint220 research independently traced
`0x125bf4..0x125c3c`: `hypotf(world_x,-world_z)`, followed by
`atan2f(world_y,horizontal)`, then the native vertical spherical key
used to sort features.

The probe now explicitly supplies the original **imported hypotf**
`0x3fbc60` using host `math.hypot` rounded to f32, recording all
input/output bit patterns; this is a **host-libm shim**, not verified
Android/Bionic float-bit parity. The prior imported `atan2f` remains
an explicit host shim. Original feature detector, converter, selected
rosette camera and world-vector calculations are **not stubbed**.

## Controlled inputs and validation

Two deterministic synthetic grayscale images, 96×72 and 128×96,
same as checkpoint 248; null-correction camera with explicit 62°
FOV and identity pose. The original image provider and image-holder
are deliberately synthetic. The original detector/converter
should continue yielding 9/0/0 and 47/0/0 features across levels
and matching all saved checkpoint 248 feature records, while
successfully returning to original `AddImage`.

[Public Playground native workflow](https://github.com/Persie0/Playground/actions/workflows/photosphere-checkpoint249-addimage-extractor-return.yml)
executes the exact original APK/ELF through a pinned research revision
and checks these counts and the saved checkpoint 248 oracle. Native
run success is **not claimed until this workflow passes**.

GitHub Actions are restricted to **public `Persie0/Playground`** with
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`,
and never run in either private research or app repository.

## Still unverified

Returning to `0x11d9cc` does not prove matching, final feature-to-camera
association, native RANSAC/refit, calibration/correction or seam
provenance. The next native boundary must capture the feature vectors
actually retained by the original estimator, without substituting
synthetic matches. Real device photo/JPEG pixel equality is also open.
