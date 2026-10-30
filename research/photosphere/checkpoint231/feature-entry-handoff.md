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

## Observed original caller execution

[Public original ARM64 run 40990155485](https://github.com/Persie0/Playground/actions/runs/40990155485)
**passed all four geometries**, running the original `AddImage` entry
through `0x11d9c8` (exclusive). The original code completed the
feature-record/rosette count checks, registration bitset allocation,
synthetic image descriptor width comparison, native per-image vector
initialization and handed off the following registers:

- `x0 = 0`: **missing feature processing parent**, because the
  synthetic estimator `+0x08` was intentionally zero-initialized.
  It is not safe to invoke wrapper `0x126188` with this pointer.
- `x1`: supplied synthetic image object pointer
- `x2`: actual native StandardRosette child pointer
- `x3 = 0`: first-image index
- `x4`: original native per-image vector/output record pointer

All four original image width checks took the matching-width path.
No call to `0x11f3c4` was needed for the deliberately normalized
synthetic descriptor. The four-case values and native 48-byte
feature-record/rosette camera state are preserved in
`native-feature-wrapper-args.json`.

This identifies a specific next dependency: reconstruct the
estimator's `+0x08` feature-processing object and valid original
image buffer/descriptor ownership before calling wrapper
`0x126188`. For now no original feature keypoint or ray output
was produced.

## Validation

Run only through public
[Playground checkpoint231](https://github.com/Persie0/Playground/actions/workflows/photosphere-addimage-feature-entry-231.yml).
The four-case original call-boundary run passed; the wrapper was never entered. This test does **not call `0x126188` or
`0x3a2560`**, so it cannot establish feature keypoint, ray,
descriptor or original-image parity.

The next original-extractor milestone requires reconstructing real
image-buffer objects, the feature wrapper's parent state and point
ownership, then executing `0x126188` on controlled image content.
Do not replace those with fabricated features when claiming 1:1.

## Original wrapper and extractor disassembly

The separately verified [public disassembly/execution run 40990779462](https://github.com/Persie0/Playground/actions/runs/40990779462)
passed the four controlled AddImage entries and disassembled the
**pinned original ARM64 instructions** at `0x126188` and `0x3a2560`.

The original wrapper first calls StandardRosette virtual `+0x30`
(`0x1261a0–0x1261c8`) to obtain pose/matrix data, then uses the
processing parent at `x0` to initialize/update the extractor
subobject at parent `+0x10` (`0x1261d0–0x126220`).
It reads a feature count at parent `+0x134`, passes image and
a feature-vector address at parent `+0x170` to original extractor
`0x3a2560` (`0x126224–0x126234`), resizes the caller's
feature records via `0x126308`, then performs matching and
other row handling if the feature count is positive.

Original extractor entry `0x3a2560` first reads byte
`[extractor+0xd9]`, branching to `0x3a2824` if zero.
This supports a **bounded empty-feature control-flow experiment**,
but interpreting all-zero synthetic memory as a genuinely configured
feature extractor would be incorrect. On the nonzero branch the
extractor accesses original image state and builds per-feature
records; no live source image and no feature pixels were executed
or compared in this checkpoint.

These are recovered call dependencies and guard branches from
actual original instructions, not a completed full native
feature-extraction or matching run.
