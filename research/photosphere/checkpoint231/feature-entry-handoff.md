# Checkpoint 231 — bounded original AddImage feature-wrapper handoff

## Purpose

The original 8.8.225 GCam `AlignmentEstimator::AddImage` calls wrapper
`0x126188` at `0x11d9c8`; prior research traces this wrapper to the
native feature extractor at `0x3a2560` and the original matching path.
Checkpoint230 is reconstructing the native image/rosette consistency
checks and the registration bitset setup before this call.

The controlled original-code experiment
`native_feature_entry_probe.py` attempts execution of the actual
ARM64 `AddImage` **up to but excluding** `0x11d9c8` for four synthetic
first-image geometries. It preserves the two original
`StandardRosette::+0x60` camera and pose insertions, C++ feature record
ownership and count checks. It supplies a synthetic first-image
descriptor with `[image+0x08]` pointing to a descriptor whose
`+0x08` width equals the *already normalized* camera width, so that
the original branch to the resizing bridge at `0x11f3c4` is not
triggered.

The estimator is zero-initialized with at least `0x200` bytes,
including the potentially observed `+0x1bc` flag and timing fields.
The two image providers, `tanf` and Android diagnostic logging
remain explicit test shims; no claim is made that a native image
accessor was constructed or pixels were decoded.

The probe captures the precise registers `x0–x4` at the would-be
wrapper call, the native feature-record pointer, original camera
and rosette states, post-append counts, per-image registration bitset
and consistency of the fake image descriptor width.

## Validation

Run only through public
[Playground checkpoint231](https://github.com/Persie0/Playground/actions/workflows/photosphere-addimage-feature-entry-231.yml).
An original-code **pass must be observed before interpreting the
captured parameters**. This test does **not call `0x126188` or
`0x3a2560`**, so it cannot establish feature keypoint, ray,
descriptor or original-image parity.

The next original-extractor milestone requires reconstructing real
image-buffer objects, the feature wrapper's parent state and point
ownership, then executing `0x126188` on controlled image content.
Do not replace those with fabricated features when claiming 1:1.
