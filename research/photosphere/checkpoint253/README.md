# Checkpoint 253 — execute original native matcher on identical feature sets

## Purpose and source

Checkpoint251 proved the original native ARM64 `AddImage` extractor,
descriptor converter, feature sorting and 30 latitude-bin boundaries
on two synthetic grayscale images (9 and 47 converted features).
Checkpoint252 [research PR #60](https://github.com/Persie0/decompile/pull/60)
recovered the exact `0x1263f0` original multilevel matcher ABI.

This experiment runs the original `0x1263f0` after the completed
original `AddImage` first-frame extraction at `0x11d9cc`,
feeding **the same untouched original caller-owned 3-level feature
vector** as both source and target, with native StandardRosette
image index 0 on each side and native `processor+0x134=3` configuration.

This is a bounded **identical-first-frame input** test; it is NOT
evidence of matching two genuinely distinct camera frames or the
estimator's higher-level RANSAC/refit.

## Implementation

`native_identical_feature_matcher.py` derives from the validated
checkpoint251 original entry probe. It retains all native stages and
original detector/descriptor/rosette instructions, then calls:

```
native 0x1263f0(
  x0 = original processor,
  x1 = original native caller-owned level vector,
  x2 = same native level vector,
  x3 = original StandardRosette,
  w4 = 0, w5 = 0,
  x6 = 24-byte output match vector
)
```

It bounds the output allocation to 65,536 bytes, checks the original
20-byte match-record stride, and preserves the raw record words without
inventing their semantics. Unexpected exceptions are captured with the
fault PC and VM trace rather than being reported as successful native
matching. The independent validator rechecks all checkpoint251 source
features and output memory, then the native self-match record vector.

Controlled input: synthetic grayscale 96×72 or 128×96,
62° no-distortion FOV, identity pose. Imported `tanf`, `sincosf`,
`hypotf` and `atan2f` are explicitly host-libm shims, **not**
Android/Bionic float-bit oracle results.

Run any CI **only** through public `Persie0/Playground` using
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
Never invoke private-repository GitHub Actions.

## Next step

If the original matching function returns a valid deterministic
record vector, archive its exact result, reconstruct 20-byte match
record semantics against native instructions, and create a Rust
fixture replay. For actual two-frame parity, independently construct
two original native outputs and correct rosette/camera image-index
state; do not substitute fabricated descriptor records. After that,
run native RANSAC/random sampler/refit and verify seam/calibration.
