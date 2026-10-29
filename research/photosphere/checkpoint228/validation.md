# Checkpoint 228 native AddImage feature-state / rosette verification

Original binary: GCam 8.8.225.510547499.09,
APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`,
ARM64 `liblightcycle.so` SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Independently run original entry tests

- [40913585447](https://github.com/Persie0/Playground/actions/runs/40913585447): **passed**, four first-image cases. Original `AlignmentEstimator::AddImage` ran from `0x11d570` to `0x11d728` with real native camera, allocator and C++ vector housekeeping.
- [40914560473](https://github.com/Persie0/Playground/actions/runs/40914560473): **passed**, four first-image cases with native 48-byte record layout, vptr `0x3fdd80`, and original feature-record vector observation. Both records in `native-addimage-preflight*.json`.
- [40915050968](https://github.com/Persie0/Playground/actions/runs/40915050968): **failed** after entering actual `StandardRosette::+0x60`. Synthetic child lacks required `+0x08` provider interface.
- [40916129140](https://github.com/Persie0/Playground/actions/runs/40916129140): **failed at the same access**, but furnished original disassembly/registers. `0x3452f8–0x345304` calls `[rosette+0x08]` virtual count slot `+0x20`.
- [40916580506](https://github.com/Persie0/Playground/actions/runs/40916580506): **passed**, controlled first-image case through `0x11d7d8` using *original* StandardRosette add-camera and clone logic in **two** rosette children, plus two explicit synthetic image-count/append providers. The original method's per-child camera/pose count checks completed.
- [40917777851](https://github.com/Persie0/Playground/actions/runs/40917777851): **passed**, expanded four original AddImage first-frame cases through `0x11d7d8`. Real native `StandardRosette +0x60` cloned, inserted and counted both camera/pose records in each original child; synthetic image-provider insert/count callbacks are declared. Saved the two rosette clones per case and each record in `native-addimage-rosette.json`.

Important numeric counterexample: portrait decoded 3024×4032 was normalized to 1600×2133, with estimator `fx/fy` word `1150521223` but **both rosette camera clones** reconstruct to `1150521222` (one ULP lower in binary32). Treat native clone as reconstruction, not a struct copy.

Feature record lifecycle finding: `malloc(0x30)` allocates a native record whose first word is vptr `0x3fdd80`; a one-element vector of record pointers is maintained at estimator `+0x98/+0xa0/+0xa8` and does not use `+0x90` as its first-element pointer. The later original rosette probe explicitly checked `*vector.begin == allocated_record`, and the assertion succeeded even in the run that subsequently failed at the missing provider.

Camera/pose rosette layout: `+0x08` holds a count source, `+0x10/+0x18/+0x20` are the orientation vector (36-byte elements), and `+0x28/+0x30/+0x38` are camera model pointers (8-byte elements). The original native insertion clones a camera, appends pose and camera, and checks both lengths against the provider's current count. This was dynamically executed, not merely inferred from static disassembly.

## Rust verification

[Public Playground 40916347385](https://github.com/Persie0/Playground/actions/runs/40916347385): full Rust **414 passed, 0 failed, 1 ignored**, source `6a70f2f5507584737101f224684b34da29b094b4`. App [PR #76](https://github.com/Persie0/PhotosphereCleanroom/pull/76) merged as `a069200b7da6edbc5c394ba30af5da1f1a78a384`. No default production renderer or camera selection change.

**Remaining:** comparison of the four-case native rosette words against Rust, actual image providers and feature extraction, iterative second/third AddImage objects with valid native previous-frame state, camera-correction provenance, seam/canvas and physical-device pixel equivalence. None can be inferred from synthetic image-provider mocks.
