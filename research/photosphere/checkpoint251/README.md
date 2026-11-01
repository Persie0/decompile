# Checkpoint 251 — original caller-owned AddImage matcher output

## Original reason for this checkpoint

[Checkpoint 250, public ARM64 run 41341862284](https://github.com/Persie0/Playground/actions/runs/41341862284)
found that the feature processor's temporary vector at `processor+0x170`
contained one 72-byte record with three empty 24-byte slots after the
original `AlignmentEstimator::AddImage` feature wrapper returned at
`0x11d9cc`. Native extraction, conversion, descriptors and world
ray operands for 9 + 47 features still exactly agreed with
checkpoint249. No feature-loss conclusion follows from the empty temp.

Original `0x126188` wrapper ARM64 instructions explain where the data
goes: `0x126238–0x126240` resizes the caller's `x4` vector to three
48-byte output records; `0x126278–0x1262b0` **swaps each
24-byte extractor feature vector** into the first 24 bytes of the
corresponding caller record; `0x1262b4` produces spherical-key floats,
`0x1262c0` sorts the moved feature records, and `0x1262d0`
constructs 30 latitude-bin boundaries in the second 24 bytes of
each caller record.

## New bounded original-code experiment

`native_addimage_caller_matcher_output.py` repeats checkpoint250's
original ARM64 call, no stubs for extraction, conversion, original
camera ray or sorting. It additionally captures at `0x11d9cc`:

- Original caller `x4` output vector (expected three 48-byte records);
- Each record's two 24-byte vector headers, exact payload bytes and SHA256;
- Candidate 64-byte original converted-feature records, including exact
  original f32 XY/direction and pointed-to 64-byte descriptors;
- A diagnostic conversion-order permutation for feature tuples
  matching the previous original native converter output;
- Original signed-32-bit candidate bin boundaries and final temporary
  `processor+0x158` key-vector state.

All candidate types are tagged as **candidates** until original runtime
confirms element counts/strides. No synthetic records or bins are injected.
`validate_original_matcher_output.py` checks output ownership, raw-byte
integrity, original converter replay and optional candidate permutations.

## Controlled inputs and parity scope

Two native synthetic grayscale sources (96×72 and 128×96), 62° FOV,
actual nine-word identity pose, null-distortion camera and original
Google Camera 8.8.225.510547499.09 ARM64
`liblightcycle.so`, SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
Android/Bionic imported `tanf`, `sincosf`, `hypotf`, `atan2f`
remain declared host shims; their numerical outputs are **not**
asserted bit-exact against Bionic.

CI must run **only** in public `Persie0/Playground` using
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`,
on a dedicated single-run branch. Never dispatch GitHub Actions in
private `PhotosphereCleanroom` or `decompile` repositories.

## Status and next work

Probe and validator are implemented; **the checkpoint251 ARM64 probe
has not yet been executed**. Once native output fixtures are verified,
compare actual sorted feature permutations and all 30 bin boundaries
with Rust's `native_latitude_sort` and `latitude_bin_ranges`, keeping
Bionic libm results and device-specific camera correction as separate
parity boundaries. Final matching/RANSAC/refit, seams and rendered
panorama output remain open.
