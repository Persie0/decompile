# Checkpoint 258 — execute original higher-level matcher with original native configuration

## Original dynamic path

Checkpoint257 ([research PR #65](https://github.com/Persie0/decompile/pull/65))
ran original second `AlignmentEstimator::AddImage` past native
feature extraction into original overlap gate `0x316a40`,
which accepted (w0=1) for 96×72 and 128×96 synthetic grayscale
sources. The first valid original `bl 0x120600` callsite
`0x11db88` was reached with current image index1, previous
image index0 and both native feature records, but the synthetic
estimator contained a *null* matcher config at `+0x28` and
the probe stopped without calling the high-level matcher.

This checkpoint uses the **original** native factory/constructor
lineage established in checkpoint220:
- Native factory `0x11c8f0` allocates **0xc8 bytes**.
- Factory `0x11c8f4` passes **35** point-row cap to
  original config constructor `0x11d0f0`.
- Factory `0x11c904` assigns the constructed config pointer
  into estimator field `+0x28`.

The native probe calls **original `0x11d0f0`** on a freshly
allocated 0xc8-byte object with x1=35 and inserts that original
object pointer in the synthetic estimator before AddImage runs.
It must verify the original config's point-row cap and preserve
the actual native default fields (not hand-write fake weights,
thresholds or sampler state).

Then it executes the original second image AddImage through
the accepted native overlap gate and into **actual ARM64
`0x120600`**. At `0x1206e4`, just after the original wrapper
has called original native multilevel descriptor matcher
`0x1263f0`, the probe captures the native local 20-byte
match-record vector from the actual stack at `SP+0x1d8`.
It compares *every* original binary32 source/target XY and
SSD bitword to a separate original 0x1263f0 checkpoint254
run on the same native-generated descriptors.

## Strict experiment boundary

**STOP at `0x1206e4`:** this explicitly tests original high-level
matcher entry, its real construction/config handoff, and native
raw descriptor match production. It does **NOT** execute the
subsequent robust model/ransac sampler, refit, support selection,
reprojection, edge registration, or camera adjustment.

The first AddImage's own post-extraction registration graph was
bounded at `0x11d9cc` in the reused fixture. This means the
initial graph state is incomplete relative to real GCam, and
further RANSAC tests must repair that setup rather than claim
the original production registration is now complete.
Synthetic grayscale, camera identity/no correction and
host `acosf`/Bionic libm shims still prevent device parity.

## Validation

Pin original GCam 8.8.225.510547499.09 APK SHA256
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`
and original liblightcycle.so SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Public CI ONLY in `Persie0/Playground` with
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`,
single-shot workflow; no private GitHub Actions.
