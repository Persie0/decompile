# Checkpoint 313 — Android 13/14 Bionic fmodf source and native multi-bin replay

## New source-level result

The original Google Camera 8.8.225 `liblightcycle.so`
(SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`)
imports `fmodf` through the ARM64 PLT at `0x3fbf70`; the
angular-bin helper calls that symbol at `0x31468c`.

Android 13 and Android 14 AOSP Bionic source trees both select the
FreeBSD-derived `libm/upstream-freebsd/lib/msun/src/e_fmodf.c`
file. The exact file is identical in both branches, Git blob SHA
`1b6bf36f9cba5eeb45bb61943c288310b21248e8`.

Original upstream file:
[Android Bionic fmodf](https://github.com/aosp-mirror/platform_bionic/blob/android14-release/libm/upstream-freebsd/lib/msun/src/e_fmodf.c).

The reference implements finite binary32 remainder using integer
significand normalization followed by exact shift/subtract, and
restores the remaining exponent. This differs from trusting the
host language's floating-point remainder syntax or double-precision
reduction. The scoped original angular input is a nonnegative finite
`f32`; the modulus is the precise original 2π word
`0x40c90fdb`. Exceptional/negative dividend and alternate moduli
are out of the verified scope.

## Reference validation

`build_aosp_fmodf_oracle.py` operates on the exact downloaded AOSP
source with Git blob verification. The source's math arithmetic is
preserved; FreeBSD-specific include macros are replaced by small
portable bit-cast shims so the **same AOSP C algorithm** can compile
and execute on the public Linux runner. This is a C source reference
compiled for x86_64, **not an original Android ARM64 libm binary**.

The reference oracle covers over **41,000** positive finite binary32
dividends, including subnormal numbers, exact and adjacent multiples
of the 2π modulus, large magnitudes, thousands of dense modulus
neighbors, and deterministic pseudo-random float-bit patterns.
All outputs are compared bitwise with the companion Rust port of
the same finite-domain algorithm. The public workflow emits
the source SHA, exact test count and full deterministic oracle.

## Re-executing the actual GCam ARM64 helper

`native_original_multibin_aosp_fmodf.py` extends the
source-executed checkpoint312 helper:
the **entire original 0x3145c8..0x314864 ARM64 loop**, the original
affine callee at `0x313524` and the original vector appends run
with their actual machine code. At each original imported `BL fmodf`,
the test-only PLT RET stub supplies a value computed from the
**actual original S0 dividend and S1 modulus by the pinned AOSP C
source** rather than an arbitrary synthetic remainder. The result
contains both original native bin and mapped-index vectors.

In the 12 synthetic native scenarios, using **AOSP-source-derived**
remainder values produces **52 fmodf calls but only one qualifying
affine lookup**; the checkpoint312 synthetic injection intentionally
selected values yielding 30 affine lookups. These corpora serve
different purposes and must not be compared as capture-quality scores.

The same 12 original preallocated-vector scenarios are reused,
covering empty input, multiple bins, phase wrap-around and
strict tolerance boundaries. Each original pre-import f32 dividend,
source C remainder, accepted/rejected bin and actual original affine
result is checked against the Rust implementation.

## Boundaries that remain

The Google Camera APK imports `fmodf`; it does **not** bundle
the device's actual `libm.so`. AOSP source identity does not prove
that every device uses the same compiled binary or floating-point
environment. No physical Android device, original Android Bionic
binary, allocation/reallocation path, process-global
`rand/srand` stream or final image-pixel path was exercised.

The Rust functionality remains isolated. It does not automatically
change production stitching or prove full 1:1 Photo Sphere parity.

All Actions run exclusively in **public `Persie0/Playground`**,
with private source read-only checkout via
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
