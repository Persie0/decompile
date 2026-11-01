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
and supplies both **identity and a 90-degree quarter-turn** 36-byte pose
matrix. The quarter-turn ensures the matrix order cannot pass on identity alone.
For three synthetic first-frame geometries, each native rosette receives
its own original cloned camera, checked by original count callbacks.

After the original AddImage reaches the established `0x11d7d8` boundary,
the probe obtains each inserted camera directly from its native pointer
vector, invokes **original** `0x331c38` on synthetic pixel coordinates,
then calls original `StandardRosette::+0xa0 = 0x34587c` on exactly the same
points. It reads the original 36-byte rosette pose vector and asserts its
native-stored f32 bits equal the supplied controlled matrix. It compares
world rays against the **row dot products from that actual stored matrix**
with error below `1e-6`, and requires quarter-turn rays to differ from raw
camera rays. This tests original AddImage camera ownership and the native
non-identity rosette transform rather than identity-only arithmetic.

**This probe is experimental and must not be treated as validated until its
public Playground run completes successfully.**

- [Public-only original rosette ray job](https://github.com/Persie0/Playground/actions/runs/41241478057)
- [Public-only source disassembly job](https://github.com/Persie0/Playground/actions/runs/41241196127)
- [Draft research PR #54](https://github.com/Persie0/decompile/pull/54)

No CI runs in either private repository. Public Playground workflows use the
token fallback `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

## Original rosette ABI cross-check (checkpoint186 ELF disassembly)

Before executing the new probe, the original ARM64 instruction stream in
`research/photosphere/checkpoint186/render-mapper-live-join.json` was audited
at `0x34587c..0x345938`. Original `0x345888` reads the rosette camera
vector from `[x0,#0x28]`; `0x34588c` sign-extends `w2` as the **image index**.
It reads the selected camera pointer using that index, sets
`x2=sp+0x10` for the temporary camera-ray buffer, and preserves
`x1` as the source-pixel pointer for the native camera virtual `+0x88`
unprojection. The returned 3-vector is transformed using the 36-byte
rosette orientation matrix and written through `x3`.

Thus the verified method ABI is **`x0=rosette, x1=source_xy,
w2=image_index, x3=world_ray_out`**, not `w1=image_index, x2=xy`.
The initial unrun draft used the latter and was corrected *before*
retaining any original numerical results. The corrected ABI is preserved in research, and the **nonidentity source revision**
`0f6e0a87cc9372a4fa2066709b689e620363d887` is pinned by the
[public rosette-quarter-turn run #41242297227](https://github.com/Persie0/Playground/actions/runs/41242297227). Earlier queued runs used identity only or the obsolete argument order and do not replace this test. The still-queued older workflow
[#41241478057](https://github.com/Persie0/Playground/actions/runs/41241478057)
has the obsolete argument order and must **not** be used as a parity verdict.

## Original native quarter-turn run: completed

[Public Playground run #41242297227](https://github.com/Persie0/Playground/actions/runs/41242297227) completed **successfully** against exact original-source probe revision `0f6e0a87cc9372a4fa2066709b689e620363d887`, after correcting the original ABI and strengthening the pose case.

The retained `native-addimage-rosette-world-rays.json` records **three original first-frame AddImage executions**, each with **two original StandardRosette camera insertions** and **three test pixels per rosette**, giving **18 original native world rays**. The cases are:

- `first_match_identity`: 1600×1200 camera, 62° synthetic FOV, identity pose, six world rays identical to native camera unprojections.
- `first_1280_normalize_quarter_turn`: 1280×960 camera, 62° synthetic FOV, native width normalization to 1600, original stored row-major pose `[0,-1,0,1,0,0,0,0,1]`; all six world rays **change** from their native camera ray and match row multiplication by that **actually stored** matrix, not its transpose.
- `first_portrait_normalize_identity`: 3024×4032 camera, 68.25° synthetic FOV, native normalization and separate rosette clones, six identity world rays.

In all 18 records, original native camera `0x331c38` and original rosette `0x34587c` returned success. The native world-ray f32 bits agree with expected raw matrix arithmetic with **maximum numerical error 0** in these controlled examples. The two rosette instances in each case store the **exact original-supplied pose words**, and all original camera correction pointers remain null. The original code's multiply/add order is separately retained in checkpoint186 disassembly.

This strengthens checkpoint245's *independent* camera/converter cross-join to an **original AddImage-owned camera-to-rosette** ray calculation. It does not execute original feature extraction within the same AddImage process, and it does not prove the captured lens model, actual tracking state, arbitrary pose precision, or device pixels.

[Companion app PR #91](https://github.com/Persie0/PhotosphereCleanroom/pull/91) fixes the raw matrix multiplication order in the public cleanroom projection helpers and retains the 18 native records as an independently reviewed regression. The integration regression is validated exclusively in public Playground.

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
