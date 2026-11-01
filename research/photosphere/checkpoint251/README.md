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

Original ARM64 execution and both controlled cases passed. The next
step is to add a Rust fixture regression for exactly the recorded
9-/47-feature permutations and all 30 bin boundaries, while
separately tracking Bionic libm and actual camera calibration.
Matching/RANSAC/refit, seams and rendered panorama output remain open.


## Original ARM64 result — validated

[Public Playground native run #41342678849](https://github.com/Persie0/Playground/actions/runs/41342678849)
**PASSED** exact original APK/ELF checks, the original native feature
extractor/converter, the new caller-owned native matcher output
inspection, the independent vector/hash/ownership validator, and
checkpoint249 descriptor/world-ray/pose replay.
The first run #41342482170 also passed the original parser and emitted
the same exact native permutations/boundaries, but failed a **CI-only**
marker parser that still looked for `CHECKPOINT250`; that script was
fixed for the successful run. Source commit
`4df5f68a0385906cb39ad498d83e723849e31da9`.

Both native output vectors contain **three caller-owned 48-byte level
records**. For 96×72 source, native level 0 retains 9 × 64-byte
records (576 bytes); for 128×96, 47 × 64 bytes (3008 bytes).
Level 1/2 feature vectors are empty. Every level has exactly
**30 signed int32 inclusive bin-boundary entries**, with all -1 for
empty levels. Every retained level-0 descriptor and f32 coordinate
reorders an existing original converter record with full exact match;
no records are added, lost, or substituted.

The 9-feature conversion-index permutation is:
`[3,6,0,2,7,4,5,8,1]`.
The 47-feature permutation and all 30 boundaries are archived in
`native-matcher-output-compact.json`. They also match an independent
reconstruction using the original imported `atan2f` output f32 words,
statically recovered double-precision latitude key expression, and
the original strict ascending threshold-bin arithmetic. Since the
imported libm is an explicit host shim, this does not prove native
**Bionic** rounding parity.

The unabridged native JSON SHA256 is
`26a3c606a95ba19f44a56fa74c2f4e1f9d6a199fd7bed01b94e13282710c9f12`,
saved in the public run artifact
`checkpoint251-native-retained-vectors` (14-day retention).
The compact fixture preserves original observed permutations and
boundaries separately from *reconstructed* key bits.

This checkpoint establishes original feature output ordering and bins
on the controlled source images, not multi-frame matching, refit,
correction, seams or device-level output.
