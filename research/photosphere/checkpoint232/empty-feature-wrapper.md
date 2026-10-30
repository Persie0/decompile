# Checkpoint232 — execute original native feature wrapper with disabled synthetic extractor

## Narrow executable hypothesis

Original GCam `AlignmentEstimator::AddImage` at `0x11d570`
calls feature-processing wrapper `0x126188` at `0x11d9c8`,
and that wrapper calls native extractor `0x3a2560`.

Checkpoint231's original ARM64 call-boundary evidence proved the
estimator's feature-processing parent at `+0x08` was **null in the
synthetic estimator**. Its reconstructed original wrapper disassembly
shows:

- `0x1261a0–0x1261c8`: read source pose/matrix through the
  actual StandardRosette child's virtual `+0x30` method.
- `0x1261d0–0x126220`: configure an embedded extractor at
  `processor+0x10`.
- `0x126224–0x126234`: load feature-count
  `[processor+0x134]`, pass the image and vector
  `processor+0x170` to real extractor `0x3a2560`.
- `0x3a257c–0x3a2580`: check `[extractor+0xd9]` and
  branch to `0x3a2824` when zero; the nonzero path
  performs actual feature extraction.
- `0x126238–0x126304`: resize and optionally process
  collected feature records before returning to AddImage.

## Controlled experiment

The reproducible
`research/photosphere/checkpoint232/native_empty_feature_wrapper_probe.py`
installs an **explicitly synthetic zero-initialized 0x240-byte
processing parent** at estimator `+0x08`. Its embedded
`[processor+0x10+0xd9]` flag is zero (verified by the harness).
It reuses the original first-image camera/StandardRosette,
native feature-record vector, registration bitset, image-width
comparison and two mock image-provider append/count callbacks.

The experiment attempts actual original ARM64 execution of the
wrapper and extractor's **disabled** branch, stopping immediately
after return to original AddImage at `0x11d9cc`. It records
visitation of `0x126188`, `0x3a2560`, disabled exit
`0x3a2824`, and wrapper return `0x126304`.
If it cannot reach those sites, the failure disassembly/invalid
memory state must be retained; never silently bypass any original
feature-processing instructions.

[Public Playground run](https://github.com/Persie0/Playground/actions/workflows/photosphere-addimage-empty-feature-232.yml)
verifies the pinned APK/ELF hashes. **At documentation creation
the result is not yet known.**

Even a passing run only proves the original wrapper's
zero-feature/no-detector branch on a synthetic processor.
It does **not** prove a configured detector, keypoint coordinates,
descriptors, camera-ray mappings, multi-image matching, sensor
calibration or full pixel equality.
