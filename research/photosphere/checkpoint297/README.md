# Checkpoint 297 — original GlobalFocalLength indexed camera intrinsics writeback

## Original ABI, concrete methods and execution scope

Pinned GCam 8.8.225 `liblightcycle.so` SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`;
original APK SHA256
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

Checkpoint295 recovered the source-owned writeback from native
`BundleAdjusterGlobalFocalLength`: after updating indexed pose `i`
through `StandardRosette+0x88`, the same `i` is passed to rosette
indexed camera getter `StandardRosette+0x20 → 0x344828`. The returned
camera model gets focal `[f32,f32]` and center `[f32,f32]` via virtual
`+0x58` and `+0x60` at original
`0x129810..0x129854`. The camera methods are conditioned on the
postsolve focal/center and cloned-FOV gate; this is **not** a blanket
mutation of all cameras in all capture paths.

Actual original ELF `R_AARCH64_RELATIVE` entries:

| Camera class | vptr | focal setter +0x58 | center setter +0x60 | resize +0x70 |
|---|---|---|---|---|
| `LinearCamera` | `0x40d540` | **`0x331368`** | **`0x330a8c`** | `0x3317bc` |
| `FisheyeCamera` | `0x40d480` | `0x3309e4` | `0x330a8c` | `0x330c24` |
| `EquirectCamera` | `0x40d3c8` | `0x3305d0` | `0x330604` | `0x33070c` |
| `RotatedVerticalEquirectCamera` | `0x40cdb8` | `0x31b1c8` | `0x31b1fc` | `0x31b2f0` |

These are **different concrete methods** despite common virtual offsets.
The ordinary fresh source camera is original `LinearCamera` constructed by
`0x331344` with vptr `0x40d540` (checkpoints217/218/226/286),
and cloned `LinearCamera` retains that vptr.
Other source classes exist; neither this trace nor a vtable table proves
they cannot appear in a different session mode or imported output.

### `LinearCamera+0x58` updates five fields including cached FOV

Original method `0x331368` reads two binary32 focal values.
Its observed normal positive branch copies the exact eight-byte pair
to camera offsets `+0x0c,+0x10`, computes one binary32 reciprocal
for each at `+0x14,+0x18`, then calls helper `0x3314b4`.

That helper recalculates the **stored horizontal FOV** at `camera+0x08`:

```asm
0x33151c  ldr   s0, [x19,#0x24]  // width as signed int
0x331520  ldr   s1, [x20]        // fx from incoming focal pair
0x331524  scvtf s0, s0
0x331528  fadd  s1, s1, s1      // 2*fx, binary32
0x33152c  fdiv  s0, s0, s1      // width/(2*fx), binary32
0x331530  bl    #0x3fbc70      // Android imported atanf
0x331534  fadd  s0, s0, s0      // 2*atanf(input), binary32
0x331540  str   s0, [x19,#8]   // updated horizontal FOV
```

This is **not** the initializer's original FOV retained unmodified, and it
is not necessarily the average of FOVs obtained from fx and fy.
The native method validates that both focal inputs are nonnegative.
Only finite-positive pairs were exercised in the normal-path corpus;
zero, negative, NaN/Inf and native exception handling have not been
validated as supported production inputs.

### `LinearCamera+0x60` stores center and notifies optional correction

`0x330a8c` copies the exact eight-byte principal point pair from
the provided `x1` pointer to `camera+0x1c,+0x20`.

```asm
0x330a90  ldr   x9,[x1]
0x330a9c  str   x9,[x0,#0x1c]!
0x330aa0  ldur  x0,[x2,#0x14]  // camera+0x30 correction pointer
0x330aa4  cbz   x0,#0x330ac4
0x330aa8  ldur  d0,[x8,#0x24]  // two signed int width/height values
0x330ab4  scvtf v0.2s,v0.2s  // binary32 dimensions
0x330ab8  ldr   x8,[x8,#0x18] // correction virtual +0x18
0x330abc  str   d0,[sp,#8]
0x330ac0  blr   x8
```

Thus the original setter has an **optional further camera-correction
dependency**. Existing constructor `0x331344` initializes
`camera+0x30` to null. A cloned native `LinearCamera` also preserves
the absence of correction on the checkpoint218/286 normal path.
The correction method's actual dynamic class and numerical effect
remain unverified for real source captures.

## Executed original ARM64 results

The public Playground [original ABI/disassembly #41691560165](https://github.com/Persie0/Playground/actions/runs/41691560165)
passed. The [native focal/center execution #41692473970](https://github.com/Persie0/Playground/actions/runs/41692473970)
also passed, running actual original `0x331344` constructor,
`0x331368` focal setter, `0x3314b4` cached-FOV helper and
`0x330a8c` center setter on **12 synthetic, bounded cases**.

Cases include equal/asymmetric focal lengths, portrait and landscape
image sizes, fractional/negative/signed-zero centers and wide/tiny
positive focals. Two cases install a synthetic optional correction object
whose virtual `+0x18` callback receives the original dimensions
converted to `f32`. The native dispatch, branch and invocation execute,
but that callback is a **controlled harness** and not a real Google
lens-distortion implementation.

`original-native-camera-intrinsics-fixtures.json` pins all **nine
original native 32-bit camera words** before and after the two methods
along with the exact binary32 argument and return of the imported
`atanf` function. The caller can thus compare internal
floating-point precision separately from Android's external libm
implementation.

The original constructor imports `tanf` and cached-FOV helper imports
`atanf`. Both were replaced with host Python `math.tan/math.atan`,
each rounded to binary32. They are **not Bionic libm parity oracles**.
All remaining native instructions were executed without modification.

## Rust parity boundary

The isolated private `PhotosphereCleanroom` helpers
`native_linear_camera_set_focal_with_atanf` and
`native_linear_camera_set_center_words` reproduce the original raw
nine-word camera state, using an injected `atanf` result and reporting
the optional correction's two-float dimension callback payload.
Their original-oracle regressions require exact equality of all nine
camera words in 12 cases.

These helpers are not automatically wired to the normal Rust
`SourceImage` calibration or stitching output. The native solver
still does not provide a real optimized focal/center fixture, and
the dynamic non-null correction subtype is not known. It is unsafe to
replace production source lens parameters or invent a corrected model
based only on this isolated virtual-call execution.

Remaining work: original Ceres solve outputs and solver success gates,
real source-camera types, optional correction installation, accurate
device libm, seam/pixel output, and per-JPEG identity under asynchronous
capture and errors.

All GitHub Actions use **only** public `Persie0/Playground` with
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`
for source read-only checkouts; no private-repo Actions.
