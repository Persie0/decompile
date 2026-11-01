# Checkpoint 250 — original AddImage retained feature-vector inspection (instrumentation)

## Verified baseline

Checkpoint 249 finished the original `AlignmentEstimator::AddImage` feature
wrapper, stopped at ARM64 `0x11d9cc`, and confirmed the original detector,
converter and nonzero world rays from two controlled 62° FOV, identity-pose
synthetic images. Its original result contained 9 and 47 converted feature
records respectively. The merged app regression compared all 56 original
pre-libm ray operands against Rust bit-for-bit. This checkpoint does **not**
reinterpret imported host `hypotf`, `atan2f` or `tanf` as Bionic parity.

## New instrumentation

`native_addimage_retained_vectors.py` is derived from the checkpoint249
probe and executes the **same original ARM64 routine**, stopping at the same
callsite *after the original extractor wrapper returned*. In addition to the
previous native descriptor/pose/camera probes, it:

1. Inspects the original output vector at `processor+0x170` as a
   bounded vector of 72-byte level records; the checkpoint249 saved
   begin/end pointers differ by **72 bytes** in both cases.
2. Captures all 72 original bytes of each level record and its nine u64
   words. Each of the three 24-byte regions is treated as an **opaque
   candidate vector**, not prematurely assigned a feature/key/bin type.
3. For credible, bounded nested vectors (≤128 KiB), captures exact bytes
   and SHA256. Invalid/unknown layouts are recorded without dereferencing
   arbitrary pointers. The outer record and owner slots fail closed.
4. Verifies the estimator's first-image owner vector `+0x98` still points
   to the original allocated feature record from `0x11d5fc` and
   `0x11d628`.
5. Prints new `CHECKPOINT250_NATIVE_ADDIMAGE_FEATURE_BEGIN/END` JSON
   markers for a reproducible oracle.

`validate_native_state.py` verifies original checksum, two native
feature counts, first-image ownership, output record size, raw-record
roundtrip and nested payload hashes. It reports where original 16-byte
XY+direction f32 patterns occur in retained payloads **without assuming a
record stride**. Those hits are **diagnostics**, not proof of original
matcher input ordering.

## How to execute

Run on the original ARM64 emulation environment established for
checkpoint249. The original APK SHA-256 is
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`;
ELF SHA-256 is
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

```bash
python3 research/photosphere/checkpoint250/native_addimage_retained_vectors.py > checkpoint250-original.log 2> checkpoint250-original.stderr
python3 research/photosphere/checkpoint250/validate_native_state.py checkpoint250-original.log
```

**Execution must use only public `Persie0/Playground` GitHub Actions**, if
remote CI is required. Never run Actions in the two private repositories;
use `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
A manual-only `workflow_dispatch` should be used to avoid unexpected
fan-out.

## What remains pending

This checkpoint adds an experiment; **the new probe has not yet been
executed against the original ELF and no new runtime parity result is
claimed here**. Do not merge or port opaque nested-vector layouts as
production behavior until their element sizes and original identities
are verified. The next step is to execute this probe, confirm which
nested vector contains sorted features and 30 latitude-bin boundaries,
and compare full native matcher inputs/selection order against Rust.
Camera calibration/correction, actual multi-image matching/refit, seam
provenance, real device pixels and output encoder still require separate
verification.
