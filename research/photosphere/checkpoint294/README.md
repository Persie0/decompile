# Checkpoint 294 — original GlobalFocalLength per-index rosette pose writeback

## Source and scope

Target original Google Camera 8.8.225 `liblightcycle.so` SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
Original APK SHA256 is
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

This is a **new source/receiver join** after checkpoint293's original preview pose
setter `StandardRosette+0x90` and checkpoint292's 36-byte vector assignment.
It does not claim full Ceres numerical parity or production device output.

## Original ownership and per-index producer chain

The optimizer path within `AlignmentEstimator+0x48 → 0x11ec84`
constructs `BundleAdjusterGlobalFocalLength` at `0x128780` and calls
`0x122fcc`. That wrapper passes **`[estimator+0x70]` as its fourth
adjuster argument** at `0x123008`:

```asm
0x122fe4   mov  x22, x0
0x123008   ldr  x4, [x22, #0x70]
0x123018   ldr  x8, [x8, #0x18]
0x123020   blr  x8
```

The original adjuster implementation `0x1287c0` preserves `x4`
as `x24` and stores it to `[sp+0x20]` at `0x128abc`. After
post-solve status, focal/center and model-scalar gates, the quaternion
writeback loop reloads `x23` from this same stack slot:

```asm
0x1287f8   mov  x24, x4
0x128abc   str  x24, [sp, #0x20]
0x129764   ldp  x9, x23, [sp, #0x18]
0x129790   ldr  x8, [x23]
0x12979c   mov  w1, w21
0x1297ec   ldr  x8, [x8, #0x88]
0x12980c   blr  x8
0x129858   add  x21, x21, #1
0x129860   cmp  x19, x21
```

**Original ELF relative relocation `StandardRosette vptr 0x40dc10+0x88`
resolves to `0x34565c`.** This is the actual, not guessed, receiver
method for the ordinary constructed `StandardRosette` child. It consumes
the current **zero-based loop index**, which increases by one without
re-sorting, and a pointer to a computed 9×f32 matrix. It is not the
estimator eligibility `0x11ef24`.

The method `0x34565c` performs a bounds check against the current
rosette pose-vector length and, for a valid nonnegative index, writes
exactly 36 original source bytes into `pose_begin+index×36`:

```asm
0x345664   ldp  x8, x10, [x0, #0x10]
0x345688   cmp  w9, w1
0x34568c   b.le #0x3456b8
0x345690   mov  w9, #0x24
0x345698   ldp  q1, q0, [x2]
0x3456a0   madd x8, x0, x9, x8
0x3456a4   ldr  w9, [x2, #0x20]
0x3456a8   stp  q1, q0, [x8]
0x3456ac   str  w9, [x8, #0x20]
```

The original caller passes a nonnegative loop counter. Negative indices
were not exercised and the safe Rust port never accepts a signed index.
The original out-of-bounds path `0x3456b8` leads into error handling.

## Cardinality versus per-file identity

The original `StandardRosette` constructor `0x343e74` independently
checks three **counts**: orientation poses, ordered camera-model pointer
entries, and image accessor items. The original `0x3440ec` helper clones
a single source-0 camera prototype for each accessor item (checkpoint187),
rather than retrieving an individually calibrated camera per index.

Thus the original writeback loop's index **addresses the same rosette pose
position used by the constructor**. The count validations do **not**
establish that item `i` corresponds to capture JPEG `i.jpg`, a known
sensor orientation file, or the exact same calibration as another pipeline
path. No index reordering was observed in the scoped original writeback
loop, but full image-identity provenance is still open.

## Original native execution and Rust scope

[Public Playground initial original disassembly #41678655983](https://github.com/Persie0/Playground/actions/runs/41678655983)
and follow-up original indexed setter validation `checkpoint294` establish
the specific machine-code path and independently execute the original
`0x34565c` with synthetic pose records. In native invalid-index cases,
the harness intercepts the known native error branch **before** Android
exception handling; the exception message or process termination is not
measured.

Companion `PhotosphereCleanroom` helper
`set_native_rosette_pose_words_at` mirrors only exact 36-byte word
replacement and an out-of-range **recoverable Rust error**. This is a
bounded original-behavior parity contract; it does **not** replace Ceres,
rewire the current Rust optimizer, establish dynamic camera correction
provenance or prove real source-to-pose image-index identity.

Open gaps: native optimizer numerical output / real session fixtures, image
index to JPEG/pose mapping, estimator eligibility production caller, camera
calibration/correction, Android RNG, seams and final device output.

No private GitHub Actions were executed. Original binary and app validation
run only in public `Persie0/Playground`, using
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`
for private source checkout.
