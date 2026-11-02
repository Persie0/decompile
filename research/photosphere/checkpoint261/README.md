# Checkpoint 261 — original native robust-estimator entry to first RNG boundary

## Native execution objective

Checkpoint260 [research PR #68](https://github.com/Persie0/decompile/pull/68)
reached the native rotation RANSAC callsite `0x120914` from two original
`AlignmentEstimator::AddImage` sources with **25 original 20-byte raw matches**.
It executed original `0x127bac` world-ray preprocessing and preserved two
independent 300-byte native vectors (25 XYZ float triplets each) but stopped
before the actual native robust estimator `0x30f860`.

This experiment continues with the **unmodified ARM64 BL 0x30f860**,
preserving all live argument registers and stack pointers from the genuine
original higher-level matcher. It records original robust estimator
`x0,x1,x2,w3,x4,x5,x6`, the first and second 300-byte input vectors,
and stops at **the first original `rand()` draw**:
`0x30fd54` inside the sampler, or its imported PLT `0x3fbf30`.

Stopping before the draw deliberately avoids inventing Android Bionic's
process-global `rand()` seed and intervening RNG state. It does not claim
any sampled pair, rotation candidate, RANSAC support mask, refit, or edge
acceptance. The 5-match synthetic case follows the original shortfall
`0x12070c` branch and must never enter the estimator.

The existing exact original source/shifted 64-byte descriptors and all
native preprocessed ray bytes are retained in the full output. The
two-image first-frame post-extractor graph is still incomplete; these
controlled identity-pose sources are not device captures.

## CI

Execute only in public `Persie0/Playground`, using
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
Pin the original GCam 8.8.225.510547499.09 APK
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`
and original liblightcycle.so
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
No private-repo Actions, nor true Bionic libm/RNG parity assumptions.


## Verified original ARM64 execution — PASSED

[Public Playground run #41365491722](https://github.com/Persie0/Playground/actions/runs/41365491722)
**PASSED** exact APK/ELF identity and the complete bounded original
native chain. The 128×96 25-raw-match case entered actual original
`0x30f860` from original high-level matcher's `0x120914`
callsite with **all x0,x1,x2,w3,x4,x5,x6 exactly equal**
to the checkpoint260 verified input ABI. Its two native
world-ray vectors remain 300 bytes each.

The original estimator then reached **`0x30fd54`**, the real
first `rand()` draw instruction identified in the prior
original native sampler studies. At this boundary, native
`rand()` has **not** returned any value, so this does not
establish source pair, sampler retries, candidate SVD,
support mask, accepted rotation or refit. The 96×72
five-match case correctly remained below minimum seven.

### Emulated host synchronization limitation

The initial [public run 41364685651](https://github.com/Persie0/Playground/actions/runs/41364685651)
entered the real estimator but encountered an unresolved
native thread-lock import path
`0x3f45ec..0x3f4610` → `0x3fc6a0` →
ELF PLT resolver `0x3fbb00`. The second run
[41365189177](https://github.com/Persie0/Playground/actions/runs/41365189177)
mistakenly treated the PLT resolver as a normal per-symbol
relocation and failed **a probe assertion**, not original ARM64.
The passing probe uses a declared **single-thread host lock no-op**
at native dispatcher `0x3fc6a0`, consistent with historical
checkpoint206 emulator research. The actual RANSAC
instructions, pointers and first rand callsite remain original.
This emulator shim does **not** establish Android Bionic
mutex locking, RNG seeding/state or concurrent behavior parity.

The full native original JSON and stderr/validator are
archived under public artifact
`checkpoint261-original-robust-first-rng`.
The compact run/ABI digest is in
`native-original-ransac-rng-entry-compact.json`.

For the next checkpoint, inject a **declared deterministic
rand stream** only as a controlled experiment through original
libc `rand` PLT `0x3fbf30`, capture sampled pair indices
and native f32 pair gate at `0x30fde8`. Such a probe
tests original pair-selection arithmetic, not the actual
uncontrolled device RNG stream.
