# Checkpoint 298 — original optional CameraModel correction ownership and executable ABI

## Original verified source and concrete class ownership

Original Google Camera 8.8.225 `liblightcycle.so` SHA256:
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
APK SHA256:
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

The successful [public original ARM64 inventory #41703191031](https://github.com/Persie0/Playground/actions/runs/41703191031)
rechecked the original `LinearCamera` vptr `0x40d540`,
`+0x10→0x3315f8`, `+0x80→0x331b54`,
`+0x88→0x331c38`, and `FisheyeCamera` vptr
`0x40d480`, `+0x10→0x330acc`. These are actual
`R_AARCH64_RELATIVE` entries, not inference from virtual-offset
numbers alone.

A word-by-word native scan of `0x330000..0x333000` found
**eleven** direct, non-stack instructions storing to `[base+0x30]`:

| Address | Actual opcode | Ownership or limitation |
|---|---|---|
| `0x3309a0`, `0x330af0`, `0x330e48`, `0x330e7c`, `0x33134c`, `0x331630`, `0x331af8`, `0x331b2c`, `0x331d80` | `str xzr,[...,#0x30]` | clear/initialize an offset; `0x33134c` is proven `LinearCamera` constructor |
| `0x33166c` | `str x8,[x19,#0x30]` | `LinearCamera+0x10` conditional **clone of an already non-null source correction** |
| `0x330b2c` | `str x0,[x19,#0x30]` | `FisheyeCamera+0x10` conditional clone of already non-null source correction |

This independently reproduces and refines the earlier checkpoint
148–154 camera-region store taxonomy. Neither non-null store is a
first correction-creation path. It would be incorrect to describe this
11-site scan as exhaustive for all binary encodings, data-flow aliases,
session modes or other libraries. No actual original-device capture
has demonstrated a non-null correction or its subtype.

In the ordinary fresh source pipeline, `0x331344` initializes
`LinearCamera+0x30 = nullptr`; normal clone `0x3315f8`
reconstructs and retains null, as also executed in checkpoints
218/226/286. No automatic default lens correction should be introduced
without evidence that a producer installed one.

## Executed original optional correction ABI

The [original ARM64 execution #41703626286](https://github.com/Persie0/Playground/actions/runs/41703626286)
runs the original constructor `0x331344`, projection
`0x331b54` and unprojection `0x331c38` with 12 synthetic
cases and the existing bounded Unicorn runtime. The injected
`camera+0x30` object has **declared synthetic virtual +0x20/+0x28
callbacks**; the caller's actual native arithmetic, branches,
vtable dispatch and return handling are **unmodified**. The supplied
callback behavior (identity, offset, forced outside, signed zero,
explicit failure) is deliberately **not** claimed to represent
Google's distortion implementation. Its C++ dynamic subtype,
focal model and coefficients remain unknown.

The original `LinearCamera` projection:

1. Computes preliminary float32 pixel coordinates from `fx,fy,cx,cy`
   and camera ray `x,y,z`, writing both **before** checking ray Z
   and before invoking optional correction.
2. Rejects a ray with **positive Z** before correction callback.
3. If `camera+0x30` is non-null, dispatches correction virtual
   **`+0x20`**, passing the already-computed pixel pair and a
   separate eight-byte output buffer.
4. If callback returns false, returns false **without replacing the
   preliminary output**; if true, copies corrected output into
   the caller's pixel buffer, including exact signed-zero bits.
5. Performs its inclusive `0..width-1`, `0..height-1` pixel
   bounds gate **after** the corrected output is copied. A
   successful correction returning an out-of-bounds pixel causes
   camera projection to return false **while leaving the out-of-bounds
   output words in the buffer**.

The original `LinearCamera` unprojection:

1. If `camera+0x30` is non-null, invokes correction virtual
   **`+0x28`** with the original pixel pair and separate
   eight-byte result buffer **before** applying camera intrinsics.
2. If callback returns false, returns false **without changing**
   the caller's 12-byte ray output buffer (the original synthetic
   test initializes it to sentinel bytes).
3. If callback returns true, applies
   `(pixel_x-cx)*inv_fx`,
   `-(pixel_y-cy)*inv_fy` in original binary32 instruction order,
   writes an unnormalized ray whose `z=-1.0f32`, and returns true.
4. Without correction, uses the original pixel pair directly.

These are observable original **parent-method control-flow
semantics**, not a recovered real lens distortion function.
`original-native-camera-correction-abi-fixtures.json` freezes
every case's raw source words, callback input/output words,
invocation count, result flag and **actual original output-buffer
words, including failure and signed-zero cases**.

The original constructor's imported `tanf` is a host
`math.tan` rounded to binary32 in the VM, not Android Bionic
bit parity. However the project/unproject methods and correction
dispatch decisions are original ARM64 instructions.

## Safe corresponding Rust work

The private `PhotosphereCleanroom` checkpoint298 module
`src/native_camera_correction_abi.rs` reproduces the parent camera
operations with an **optional, explicitly supplied correction
callback** whose numerical mapping remains an external dependency.
It verifies entire original output buffers even on failed calls and
does not activate any synthetic correction in production capture or
rendering. Production null-correction projection stays unchanged.

The first runtime-correction creator, actual class and coefficients,
real capture-time calibration and pixel/device parity **remain open**.
Native random sampler/refit, original Ceres output, seam provenance,
and temporal image index identity are also unresolved.

Only public `Persie0/Playground` GitHub Actions are used. All
private source checkouts use pinned commits and
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
No private repository Actions.
