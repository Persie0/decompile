# Checkpoint 246 — original AddImage-owned StandardRosette world-ray integration

## Exact original boundary under test

GCam 8.8.225.510547499.09 native ARM64 `liblightcycle.so` SHA-256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Previous checkpoint 229 already ran `AlignmentEstimator::AddImage` from
`0x11d570` through both **unmodified** `StandardRosette::+0x60` camera/
orientation insertions, terminating just before `0x11d7d8`.
Checkpoints 230/231/235/236 subsequently executed count/bitset initialization
and the feature-processor wrapper through original extractor entry
`0x3a2560`. Do **not** claim that a new static map repeats this as a new
completed feature-extraction experiment. Checkpoints 238–244 independently
executed the extractor and original converter against synthetic pixels.

Checkpoint 245 separately cross-joined native detector/converter feature XY
with standalone native LinearCamera `0x331c38` unprojection for explicit
synthetic FOV and null lens correction. That establishes camera numeric
behavior but not a rosette or AddImage-owned **world** ray.

## New execution experiment

`native_addimage_rosette_world_rays.py` begins with checkpoint229's
already proven native AddImage and real StandardRosette camera insertions,
but fills the supplied 36-byte pose matrix with an **explicit identity**
so camera->world-ray equivalence can be observed without confounding pose.
For three synthetic first-frame geometries, each native rosette receives
its own original cloned camera, checked by original count callbacks.

After the original AddImage reaches the established `0x11d7d8` boundary,
the probe obtains each inserted camera directly from its native pointer
vector, invokes **original** `0x331c38` on synthetic pixel coordinates,
then calls original `StandardRosette::+0xa0 = 0x34587c` on exactly the same
points. For identity matrix it asserts finite 3D output and numerical equality
within `1e-6`; the goal is a complete executable original-code proof of the
same-camera owner relation and selected native world-ray transformation.

**This probe is experimental and must not be treated as validated until its
public Playground run completes successfully.**

- [Public-only original rosette ray job](https://github.com/Persie0/Playground/actions/runs/41241478057)
- [Public-only source disassembly job](https://github.com/Persie0/Playground/actions/runs/41241196127)
- [Draft research PR #54](https://github.com/Persie0/decompile/pull/54)

No CI runs in either private repository. Public Playground workflows use the
token fallback `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

## Strict limitations

The input image provider is synthetic; no original detector is run inside
this AddImage instance, and the synthetic pose is identity. The test does
**not** establish dynamic real captured-photo FOV, non-null correction,
non-identity native pose equivalence, original source-image selection,
RANSAC random/refit, seam blending, large panorama encoding, or original
Android-device output. A successful result should become a retained binary32
oracle and targeted Rust regression before merging a production code change.

If the original rosette ABI or matrix source does not match the probe's
initial interpretation, inspect actual instruction disassembly and native
register handoff, correct the fixture, and preserve failures as diagnostic
evidence. Never bypass the native ray method and report parity.
