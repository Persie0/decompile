# Checkpoint 300 — original GCam RANSAC RNG linkage and two-pair full-loop replay

## SHA-pinned target and established baseline

Original Google Camera 8.8.225.510547499.09 APK:
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.
Original ARM64 `liblightcycle.so`:
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Checkpoints 262–271 already executed the **original** 25-ray robust
rotation estimator `0x30f860`, all 550 RANSAC trials, full-inlier
refit SVD `0x31082c`, returned 3×3 matrix, and the outer RANSAC
return to its high-level caller `0x120918`. However those
experiments injected the **same** `rand()=[0,24]` pair in every
trial, and did not execute Android's process-global Bionic RNG.

This checkpoint adds an original ELF import/seed-callsite audit and
a genuinely different **alternating pair** full-loop execution.

## Actual imported RNG and entropy/time callsites

`verify_original_rng_linkage.py` traverses original `.text` and
the dynamic `.rela.plt` symbol-to-PLT mapping. The original imports
`rand`, `srand`, `time`, `clock_gettime`, `gettimeofday`.
The exact native `rand()` PLT address is `0x3fbf30`.
All **five** direct `BL` callsites are:

| Original direct `rand` callsite | Observation |
|---|---|
| `0x2d80e0`, `0x2d80e8` | Two back-to-back 31-bit random draws combined into an integer-like 64-bit result |
| `0x30fd60`, `0x30fd6c` | **Original robust RANSAC** two independently reduced sample-index draws |
| `0x31394c` | Additional direct `rand` consumption inside another original sampling/shuffle routine |

The original `srand` import has PLT address `0x3fbf20`.
There are **zero direct `BL` calls to that PLT entry**, but
original `0x2d80d8` uses a **direct unconditional branch**
`b #0x3fbf20` as a tail-call trampoline. Thus stating that the
original binary has no `srand` use at all would be **incorrect**.
The verifier records incoming direct BL/B references to this
wrapper; whether a stock Photo Sphere session reaches the seed
thunk, and what seed it would receive, remains an independent
control-flow/data-flow question.

For context, Android Bionic's `rand()` calls its process-global
`random()` and `srand(seed)` calls `srandom(seed)` in upstream
AOSP `libc/bionic/rand.cpp`. Reproducing that generator with an
arbitrary default seed is **not enough**: the actual process state
and interleaved calls by other native libraries, JNI and app code
are unknown. A direct-branch callsite scan of a single `.so`
is not a complete process-wide source-dataflow audit.

The import audit also found **8** direct `time` calls,
**24** direct `clock_gettime` calls and **2**
`gettimeofday` calls. These are not assumed to feed the RNG
without a typed caller or seed argument trace.

## New executed original 550-trial sampler and refit path

`native_original_alternating_ransac.py` reuses the already
source-backed checkpoint271 two-AddImage original binary harness.
It changes only the **test-controlled libc `rand` PLT return
stream** from repeated `[0,24]` to alternating
`[0,24], [24,0]` for 550 trials. All original ARM64 sampler,
cross-array acceptance gates, two-pair SVD, score loops, best-model
updates, full-inlier refit, matrix assembly and the robust caller
return execute without modification. The test intercepts the
original native accepted-pair PC `0x30fde8` and records **all**
550 original index pairs, not just the first pair.

Pinned original execution via public
[Playground run #41727637038](https://github.com/Persie0/Playground/actions/runs/41727637038)
**passed**:

- Genuine original accepted pairs alternate `[0,24]` and `[24,0]`
  for all 550 trials.
- Exactly **1,100** test-injected `rand()` results were consumed;
  no hidden retry or duplicate-index call occurred in these cases.
- The native loop completed 550 trials, retained **25/25 best
  inliers**, returned original robust **W0=1** at `0x120918`.
- The original full-inlier refit returned the same nine binary32
  matrix words as checkpoint270:
  `[1065352526,3095659008,1007991760,948164096,1065353217,
  925615104,3155475410,3072467968,1065352527]`.

`native-original-alternating-ransac-fixture.json` freezes the
exact accepted 550 native sampled index pairs, 1,100 declared
rand values, refit matrix and native return status. The public
workflow reruns the *real* original ARM64 test from the
SHA-pinned source, compares fresh results to the frozen research
and app fixtures, and runs the full Rust library regressions.

**Limitations:** the two source images are controlled synthetic
byte-backed inputs passed through genuine original native feature
extraction and matching, not user-captured images. Imported
Bionic `rand`, libm and single-thread synchronization remain
declared harness inputs. Nothing here establishes the process's
true seed, actual runtime pairing sequence, Java/JNI interleaving,
real capture calibration, seam provenance, or device output pixels.

## Rust integration boundary

The companion app introduces
`rotation_ransac_with_draws(matches, callback)`, reusing the **same
production** sampler, native binary32 model support scoring and
refit while supplying the original test-only random returns in
a regression. The normal production entrypoint retains its
existing local XorShift source; replacing that with an unverified
Bionic seed/state would make results *less*, not more, predictable.

No private-repository GitHub Actions are used. All original ELF
execution and Rust regression runs occur through
**public `Persie0/Playground`**. Private read-only checkouts use
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

Remaining: type the original `0x2d80d8` seed wrapper's incoming
caller and seed argument, measure real `rand/srand` calls on an
original compatible device (with JNI/library interleaving), and
compare actual capture-time pose/model output before any production
RNG replacement.
