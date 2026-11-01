# Checkpoint 248 — original AddImage-owned detector and descriptor conversion

## Goal

Eliminate the **separate-execution boundary** between checkpoint235 (original
`AlignmentEstimator::AddImage` through extractor entry) and checkpoint244
(original original three-level extractor/FAST detector/converter invoked
independently). The code in
`native_addimage_full_extractor.py` executes the real pinned original
ARM64 `0x11d570` AddImage and original `0x125998` processor constructor,
original `0x126188` native wrapper, original `0x3a2560` extractor,
native detector virtual `+0x20`, and original `0x3a2020` orientation/descriptor
converter in **a single native AddImage call**, to the original
`0x3a2784` feature-scheduler boundary.

Original APK SHA256:
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.
Original ARM64 `liblightcycle.so` SHA256:
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Bounded controlled experiment

Two deterministic **grayscale byte images** use the exact deterministic
noise formula of checkpoint244 at 96×72 and 128×96, with five extra bytes
per source row initialized to 0xee. No detector or converter is replaced
by a stub. The original feature converter output is read from its original
64-byte-record vector at `0x3a270c` after each level (raw f32 XY/direction
bits, all 64 descriptor bytes).

The entire native call uses original fresh null-correction linear camera
construction, native AddImage camera clones, original two StandardRosette
camera/pose insertion calls, original feature-record vector, three
image-count checks, original registration bitset, original image-width
check, original feature wrapper, and the actual feature processor
constructor before native extraction.

**Explicit stubs**: image-provider count/append callbacks, Android
diagnostic logger, host `tanf`/`sincosf`/`atan2f` rounded to float32,
allocation emulator and synthetic decoded image-holder + descriptor.
Input source pose is identity, camera FOV is 62°, and the image bytes
are synthetic. No actual Android JPEG decode is claimed.

The intended bound is checkpoint244 independent oracle:
- 96×72: native detector per-level scores 138/31/3; converter 9/0/0.
- 128×96: native detector per-level scores 233/55/6; converter 47/0/0.

These are **expected values**, not new validated checkpoint248 results until
the original live integrated run completes. A mismatch is useful as a
real source/calling-convention difference and **must not be silently
patched into the expected output** without reasoning.

## Validation

[Public Playground original ARM64 workflow #41334280528](https://github.com/Persie0/Playground/actions/runs/41334280528) runs the exact original APK/ELF SHA verification and
the native AddImage feature detector/converter in that single emulated
call, preserving complete f32 feature and descriptor output if successful.

Run remains **unverified** until the workflow finishes. Only the
**public `Persie0/Playground`** repository runs GitHub Actions, with
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

## Remaining boundaries even after a successful run

The probe intentionally stops at original `0x3a2784`, *before* the
feature-wrapper returns to AddImage. Thus native feature association with
the original camera record and full pose/matcher provenance is **not**
yet established. Captured real-device distortion/correction, matching,
native random sampler/RANSAC/refit, seam provenance, final canvas,
JPEG and physical-device pixels are also not established.
