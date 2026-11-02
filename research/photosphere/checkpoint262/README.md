# Checkpoint 262 — original RANSAC first pair with controlled rand()

## Original native experiment

Checkpoint261 [research PR #69](https://github.com/Persie0/decompile/pull/69)
executed the original ARM64 rotation estimator `0x30f860` from a real
second `AlignmentEstimator::AddImage` and stopped at the first sample
instruction `0x30fd54` before consuming any random values.

This checkpoint uses the same **25 original native source/target
world-ray pairs**, prepared by original `0x127bac` and retained in the
actual high-level matching stack. It continues through the original
native ARM64 two-index sampling loop and controls *only* the imported
libc `rand()` return values at original PLT `0x3fbf30`:

`[0, 24]` — first and second choices for 25 matches.

Those indices were selected as a well-separated input pair
(approximately 20° apart) to exercise native acceptance rather
than repeated parallel-ray rejection. The native binary32 gate
and its threshold are executed unchanged, including original
index modulo, duplicate handling and cross-source direction check.
Capture at original `0x30fde8` records the native chosen
indices `W23,W8` and exact controlled draw history.

**This injected sequence is NOT Android/Bionic `rand()`.**
The process-global seed, Bionic library version, shared RNG
consumers, mutex behavior and concurrent capture timing
are still not reproduced. The host synchronization no-op and
declared math imports are limited to the single-threaded
original-ELF emulator.

This probe **stops at `0x30fde8` before native candidate
SVD `0x31082c`, RANSAC score, model selection, mask,
full refit or graph registration acceptance**.
The 5-original-match input still follows the original
insufficient-match branch `0x12070c` and must not enter RANSAC.

## Validation

Original GCam 8.8.225.510547499.09 APK SHA256
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`;
original liblightcycle.so SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Single-shot CI only through public `Persie0/Playground`,
token fallback `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
No private repository Actions.


## Verified original pinned ARM64 execution — PASSED

[Public Playground run #41366151062](https://github.com/Persie0/Playground/actions/runs/41366151062)
**PASSED** original GCam APK/ELF pins, real two-source
AddImage, original overlap acceptance, original configured
high-level matcher `0x120600`, original native ray
preprocessing `0x127bac`, and actual native robust
estimator `0x30f860`.

For the **25-raw-match** 128×96 source/shifted pair,
the exact test-only original libc `rand` PLT stream
was `[0,24]`. The original ARM64 sampler consumed
**exactly two draws**, performed the genuine binary32
cross-source pair gate, and reached `0x30fde8` with
`W23=0` and `W8=24`. This is original native
sampling/acceptance, not an invented selected pair.
The 96×72 five-match input followed original
minimum-seven shortfall and never reached RANSAC.

The compact original fixture
`native-controlled-first-pair-compact.json` archives
the draw stream, original sampler entry and output PC,
both selected indices, match counts, and explicit
RNG/model limitations. Complete original native JSON
and validation logs are archived in public artifact
`checkpoint262-original-controlled-pair`.

The source pairs' ~20° cross-source separation is a
deterministic controlled gate exercise, but the actual
uncontrolled Android/Bionic `rand/srand` state, global
concurrent draws, mutex behavior and camera captures
are **not** reproduced. This probe STOPS at
`0x30fde8` before native 3×3 covariance/SVD,
support scan or refit.
