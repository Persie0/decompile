# Checkpoint 296 — native AddImage path versus JPEG callback orientation row

## Target and evidence

Original GCam 8.8.225.510547499.09 ARM64 `liblightcycle.so`
SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
Original APK SHA256:
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

The original **Java** capture sequence was already decompiled and reported
in checkpoints 102–103, 152 and 183. This checkpoint independently
rechecks its **native ARM64** half, then tests the app's missing
precision/ownership boundary. It is not a claim that Android's async
JPEG callback is synchronized to a particular native optimizer pose.

## Two separate matrix snapshots in the original app

**A. Accepted preview / registration.** Original `exp.java`
lines 1000–1043 clones the nine-float matrix returned by
`ProcessFrame` and calls `LightCycleNative.AddImage(clone)`
**before** beginning the still capture worker. Original JNI `0xef720`
reads that nine-float input (`0xef754`, `0xef760`), copies its
36 bytes to `sp+0x20` (`0xef76c`, `0xef770`) and passes the
stack pointer to the Reset-owned session object's virtual `+0x18`
call (`0xef790`, `0xef798`). Original ELF
`R_AARCH64_RELATIVE` resolves vptr `0x3fd478+0x18 → 0x10f6c8`.
That wrapper forwards the same matrix pointer to already-owned
session children at `0x10f730–0x10f740` and `0x10f780–0x10f790`.
The wrapper also returns a path string used by Java to save the still.
`AlignmentEstimator::AddImage 0x11d570` receives the indexed pose
and appends it to its estimator rosettes as mapped in checkpoint180.

**B. JPEG callback / persisted sidecar.** Original `exk.java`
lines 29–48 runs later, after autofocus/shutter and JPEG delivery.
It calls `eyi.m8046f()` again and extracts 4×4 float indices
`[0,1,2,4,5,6,8,9,10]`. It writes those **nine sampled float32
matrix values**, a float32 running sum, and a newline to
`orientations.txt`. The callback also enqueues the camera's JPEG
bytes for native-chosen path persistence. The original callback does
**not** reconstruct a quaternion from the accepted preview matrix;
it samples the live filter again and does not carry an accepted-frame
matrix pointer or explicit shutter timestamp.

It is therefore **incorrect** to assert that `AddImage` matrix
`A_i` equals saved `orientations.txt` row `B_i`; the capture
is asynchronous and the original source provides two separate reads.
Their equality or difference on an actual moving device has not been
measured.

## What the native image index does establish

Original `0x12152c` loads an integer index into `w1` and
`0x121544` passes it to the C++ default decimal stream insert.
The downstream filename builder appends literal `.jpg`; its
source code/ARM64 was previously established in checkpoint93.
The loader maps orientation row `i` to the exact unpadded
`i.jpg` name, not sorted directory enumeration. Checkpoint180
established that the original `AlignmentEstimator` append receives
the accepted AddImage pose at the same indexed input, and
checkpoints294–295 established that optimization writes into
that rosette using a zero-based increasing index.

**Boundary:** These facts prove positional ordering and filename
spelling at each endpoint. They do **not** prove that an actual
asynchronously captured JPEG raster is exposure-time aligned to
either sensor snapshot, or that errors/undo always leave the
original Java sidecar and JPEG queue with equal counts. The original
Java writer catches an `IOException` and still enqueues JPEG
persistence (checkpoint103); failures can leave gaps. No authentic
multi-image Google Camera session was provided to execute this join.

## App parity increment (not an invented estimator rewrite)

The cleanroom already saves the **accepted-preview quaternion**
for registration and a **later callback quaternion** for the
orientation sidecar. However, its orientation writer previously
reconstructed a float32 3×3 matrix through a quaternion round-trip
instead of persisting the sampled callback matrix words directly.

Checkpoint296 changes the **GCam-native capture path only**:

- Convert the callback-time raw-camera-to-world 3×3 into the existing
  Google-native frame convention `D·R·D` with
  `D=diag(1,1,-1)`, storing each transformed double as `f32`
  **before** serial work or quaternion reconstruction.
- Save nine `Float.toRawBits()` integers under an optional
  `orientation_native_bits` field in committed `session.json`.
  This retains binary32 signed-zero and final rounding exactly across
  persistence/reload/undo.
- Emit `orientations.txt` from those nine original callback words
  when present. Legacy sessions still use the previous
  callback-quaternion reconstruction fallback.
- Keep the accepted registration quaternion and native `SourceImage`
  pose unchanged; do **not** replace it with callback-only sidecar
  orientation or register phantom images before successful JPEG save.
- Continue using crash-safe atomic JSON/sidecar and contiguous
  `i.jpg` indices; this intentionally does not reproduce GCam's
  partial-write/error behavior.

Original Java `eyi.m8046f()` returns its own float matrix based on
a particular native sensor/display transform. The cleanroom's
`D·R·D` host conversion is **not independently proven bitwise equal**
to that Java matrix for real device sensor data. The improvement
removes one **known avoidable** quaternion round-trip, but not the
sensor-pose-model or device-capture timing gap.

## Reproduction and remaining blockers

The binary source verifier `verify_original_capture_index_handoff.py`
asserts original instruction bytes and the original Reset vptr
relocation and refuses non-pinned `liblightcycle.so`.
All original binary and Android unit validation happens in
**public `Persie0/Playground`** via
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

To establish final per-image parity, collect a real original session
with `orientations.txt`, `session.meta`, numbered JPEGs and
timestamps alongside actual AddImage pose traces, optimizer
quaternions and the rendered panorama; compare pixel outputs
and per-frame camera intrinsics. Dynamic camera corrections,
sample order under failures, seams and physical-device pixel
parity remain unresolved.
