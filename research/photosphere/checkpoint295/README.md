# Checkpoint 295 — original GlobalFocalLength quaternion-to-matrix bit parity

## Original branch, ownership and numerical contract

GCam 8.8.225 original `liblightcycle.so` SHA256:
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Checkpoint294 proved original `AlignmentEstimator+0x48 → 0x11ec84 →
0x122fcc → BundleAdjusterGlobalFocalLength 0x1287c0` passes the
estimator-owned `StandardRosette` at `[estimator+0x70]` as the fourth
adjuster argument. The original post-solve loop reloads it as `x23`
at `0x129764` and calls `StandardRosette+0x88 → 0x34565c` at
`0x12980c` to replace pose matrix at **loop index w21**.

This checkpoint executes the original **quaternion-to-matrix arithmetic
immediately before that setter**, not just the setter itself.

```asm
0x129868   ldp d0, d1, [x22, #-0x10]
0x12986c   ldp d2, d3, [x22]
0x129870   fcvt s0, d0
0x129874   fcvt s1, d1
0x129878   fcvt s2, d2
0x12987c   fcvt s3, d3
0x129880   fmul s4, s0, s0
0x129884   fmul s5, s1, s1
0x129888   fadd s4, s4, s5
0x12988c   fmul s5, s2, s2
0x129890   fadd s4, s4, s5
0x129894   fmul s5, s3, s3
0x129898   fadd s4, s4, s5
0x12989c   fsqrt s4, s4
0x1298a0   fcmp s4, #0.0
0x1298a4   b.eq #0x129784
0x1298a8   fdiv s4, s8, s4
0x1298ac   fmul s0, s4, s0
...
0x1298b8   fmul s3, s4, s3
0x1298bc   b #0x129784
```

The original takes four **binary64 quaternion components** and converts
each independently to **binary32 before normalization**. It computes
the norm in binary32 using four squares with sequential additions,
takes a binary32 square root and, if nonzero, multiplies each component
by one computed reciprocal. The zero norm branch **skips the
normalization**, resulting in an identity matrix for all-zero input
under the original matrix formula. No NaN/Inf contract was established.

## Same-index camera intrinsic handoff after pose writeback

The original post-solve loop does **not** stop with the pose matrix.
Immediately after the `+0x88` pose setter at `0x12980c`, it
reuses the **same `w21` index** to dispatch the estimator
`StandardRosette+0x20 → 0x344828` camera-pointer getter. That
method bounds-checks `w21` and returns the camera at the same
ordered pointer array `rosette+0x28` used for rendering.

The caller then converts the shared optimized focal value
`[sp+0x4a8]` to binary32, duplicates it as `[f32,f32]`, and
passes that pair to the returned camera object's virtual `+0x58`.
It next passes the stored center pair `[sp+0x98]` to that **same
camera** through virtual `+0x60`. Original instruction identity:

```asm
0x12981c  mov w1, w21
0x129820  ldr x8, [x8, #0x20]   // StandardRosette indexed camera getter
0x129828  blr x8
0x12982c  stp s9, s9, [sp, #0x68]
0x129838  mov x20, x0          // returned indexed camera
0x12983c  ldr x8, [x8, #0x58]
0x129840  blr x8               // shared focal pair
0x129848  add x1, sp, #0x98
0x129850  ldr x8, [x8, #0x60]
0x129854  blr x8               // center pair
```

This proves **native pose-slot and camera-slot index agreement in the
post-solve loop**, but it does not prove every actual camera's subtype,
`+0x58/+0x60` numerical effects, original capture JPEG identity or
per-frame correction state. Therefore no automatic Rust runtime
intrinsics replacement is justified by this call ordering alone.

The matrix-construction block `0x129784..0x129808` performs
individual binary32 multiply/add/sub instructions, not fused operations,
and stores nine binary32 words in **row-major** order to `[sp+0x70]`:

```text
R00 = 1 - 2*(y*y + z*z)
R01 = 2*(x*y - w*z)
R02 = 2*(w*y + x*z)
R10 = 2*(x*y + w*z)
R11 = 1 - 2*(x*x + z*z)
R12 = 2*(y*z - w*x)
R20 = 2*(x*z - w*y)
R21 = 2*(w*x + y*z)
R22 = 1 - 2*(x*x + y*y)
```

The equations express the orientation convention; **evaluation order**
is specified by the exact code, not by simplifying these expressions.
In particular, normalizing in binary64 before converting to f32 changes
the output for some fixtures. Original `0x12980c` dispatches the result
into `StandardRosette+0x88` at the unchanged index.

## Native execution oracle

Original 0x129868 through the 0x12980c indexed virtual dispatch were
executed by `native_original_quaternion_writeback.py` inside the
SHA-pinned ARM64 Unicorn VM with **16 synthetic finite f64 quaternion
inputs**. The VM stops at original `0x129810` after the actual
`0x34565c` setter returns. Eight identity/axis/90° cases and
additional zero, signed-zero, nonunit, mixed-sign, tiny and
rounding-sensitive inputs exercise original f32 normalization and
row-major matrix writeback.

Exact original binary32 bitwords and full before/after rosette
pose vectors are preserved in
`original-native-quaternion-matrix-fixtures.json`. The test
also asserts that no other pose record or C++ vector metadata
changes, and that the source quaternion buffer stays unchanged.

The native VM substitutes host allocation/free/memmove imports, but
executes the **actual original ARM64 quaternion arithmetic, virtual
dispatcher and indexed setter**. It does not run a complete Ceres
solve, the original session, or Android camera correction.

`verify_original_quaternion_writeback.py` independently pins
original instruction words and ELF `R_AARCH64_RELATIVE` method slots.
Public Playground is the sole Actions runner; private repos are
read-only checkouts from the workflow:
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

## Index provenance boundary

The solver converts its own contiguous per-image `quat<double>[4]`
parameter blocks at 0x20-byte stride and writes them at zero-based
`w21` loop order to the aligned estimator rosette. The rosette
constructor verifies pose count matches camera-provider and image
accessor counts, but the discovered code does **not** prove that this
native slot `i` identifies the same physical image as `i.jpg` or
an `orientations.txt` record, nor that each index has unique lens
calibration. Do not silently apply the new Rust helper to production
`SourceImage` without establishing that capture identity.

The corresponding `PhotosphereCleanroom` helper reproduces the exact
finite-input matrix word conversion in a private, opt-in module with
original execution-based tests. No pipeline selector is changed.

Remaining: actual Ceres optimized quaternion values, real native
multi-image execution, dynamic per-camera calibration/correction,
source/JPEG order joins, original libc RNG, seam provenance and device
pixel parity.
