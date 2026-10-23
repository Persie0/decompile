# Native InitTargets start-pose and FOV-axis probe

Binary: `research/native/liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` (the verified Pixel Camera 8.8 ARM64 fixture). Analysis used pyelftools and Capstone 5.0.7; addresses below are raw ELF virtual addresses, equal to file offsets for the first RX PT_LOAD segment.

## JNI entry and matrix bytes

The exported `Java_com_google_android_apps_lightcycle_panorama_LightCycleNative_InitTargets` is at `0x0efb78`, size `0x120`. It reads the Java float array through JNI (`0xefb94–0xefbb0`), copies the nine floats to stack offsets `0x18..0x3c` without transposition (`0xefbbc–0xefbf8`), and passes the copied matrix to the current global session builder's vtable slot `+0x10` (`0xefc00–0xefc10`). It then obtains target records and marshals them to Java (`0xefc14–0xefc34`).

## Effective camera FOV axes

Target-generator base method `FUN_002158fc` at `0x1158fc` is referenced from the target-generator vtable relocation at `.rela.dyn 0x3fd9b8`; that vtable's RTTI names `cityblock::portable::target_generator::TargetGenerator` (rodata `0x62ce6`). The function calls the camera model at object `+8`, virtual slots `+0x18`, `+0x20`, and `+0x28` (`0x11591c–0x11594c`) to obtain image width, height, and the two focal values. It computes width and height angles independently as `2 * atan((dimension/2) / focal)` (`0x115950–0x115988`).

It then reads matrix floats at byte offsets `+0x0c` and `+0x10`, takes their absolute values, and compares them (`0x115990–0x1159c0`). If `abs(R[1,0]) > abs(R[1,1])`, the first returned scalar is the width-derived FOV and the second is height-derived; otherwise the order is height-derived then width-derived (`0x1159c0–0x1159e4`). The Photo Sphere ring helper consumes the first scalar as vertical FOV and the second as horizontal FOV: raw `0x1147c4` saves input `s1` as the value used for pole cutoff and latitude step, and `s2` as the denominator for the `2π / HFOV` ring count (`0x1147f4–0x114810`, `0x1148a0–0x1148d8`). Therefore it swaps effective axes only when the first camera axis is more vertical in the supplied matrix than the second, a dominant-axis decision with a 45° boundary for a pure in-plane rotation.

## Start-pose latitude

The Photo Sphere generator method at `0x1159fc` loads the incoming matrix float at byte offset `+0x14` (`0x115a2c`) and calls PLT stub `0x3fbc20`, whose GOT relocation `0x414fa8` resolves to `asinf`. It passes the resulting scalar to `FUN_001147c4` as that helper's `s0` (`0x115a5c–0x115a70`). The helper applies `cosf(s0)` for pole checks and uses `s0` as the initial latitude for the ring (`0x114804–0x114818`; `0x114a58–0x114a80`). The first longitude in the first ring is zero. Thus the generated Photo Sphere target lattice consumes the start matrix's `R[1,2]` pitch component plus the two axis-selection terms above; this call path does not pass the full 3×3 matrix to the ring generator or multiply generated target rays by the full start rotation. This is consistent with Java's heading reset and `StartAtIdentity` strategy, but clarifies that the native behavior is a pitch-offset ring rather than a general rigid rotation of the lattice.

## Numerical fixtures

Assume raw horizontal/vertical FOV 70°/55°, Photo Sphere overlap `(0.40, 0.325, 0.40)`, and the host's `CaptureGeometry` +Y-up, +Z-forward convention.

| Start pose | `R[1,2]` / native center latitude | First native target direction | First target in current host layout | Result |
| --- | ---: | --- | --- | --- |
| Upright identity | 0 / 0° | `[0, 0, 1]` | `[0, 0, 1]` | Match |
| +30° camera pitch, `[[1,0,0],[0,cos30,sin30],[0,-sin30,cos30]]` | 0.5 / +30° | `[0, 0.5, 0.8660254]` | `[0, 0, 1]` | 30° error; initial target cannot hit at the native 2.75–3.5° tolerance |

For this 70° HFOV, the equator count is `trunc((360/70)/0.60) = 8` and the first ring's target azimuth step is 45°. Vertical step remains `55° × (1−0.40) = 33°`; the initial ring latitude is shifted by the start pitch. The host's coverage policy should retain its conservative FOV inset and explicit poles while shifting the sphere's target latitudes around the start pitch; the source JPEG pose/FOV must remain in its raw optical axes.

For FOV-axis selection, a pure matrix roll has `R[1,0]=sin(roll)` and `R[1,1]=cos(roll)`. At 30° roll, `0.5 < 0.866`, so no swap; at 60°, `0.866 > 0.5`, so native swaps. A parity flag from display rotation alone does not reproduce this for arbitrary starting roll.

## DeviceOrientationStatus optional quarter-turn audit

The native orientation-gate `+90°` adjustment uses the dominant raw-camera axis from an accepted image pose, not Android display rotation. The same strict comparison as target FOV selection controls it, but the lifecycle differs at session start.

The global object loaded by `LightCycleNative.DeviceOrientationStatus` at `0xefd80` is the CaptureSessionBuilder. The wrapper dispatches its vtable slot `+0x78` (`0xefdb4–0xefdcc`). In the CaptureSessionBuilderImpl vtable installed by factory `0x10f310`, address point `0x3fd478`, slot `+0x78` resolves to raw `0x10fc60`. This classifier reads the builder byte at object `+8` (`0x10fd1c–0x10fd24`) and adds 90° to the computed roll only if that byte is nonzero (`0x10fd64`). The builder factory initializes that byte to zero (`strb wzr,[x19,#8]` at `0x10f378`).

The byte is set in the AddImage vtable method at slot `+0x18`, raw `0x10f6c8`, after its child/session operations. When the child vtable `+0x50` return saved in `w23` is zero, the method loads matrix elements at input offsets `+0x0c` and `+0x10` (indices 3 and 4), takes their absolute values, and stores the strict comparison `abs(R[1,0]) > abs(R[1,1])` to builder byte `+8` (`0x10f744–0x10f77c`). This is exactly the same dominant-axis rule used by the FOV generator at `0x115990–0x1159e4`.

The child `+0x50` result is the session's current source-image count. SessionImpl's vtable address point is `0x3fdb10` (installed at raw `0x11a204`), so `+0x50` resolves to `0x11bd38`. That method takes the session mutex at `+0x68`, sums count fields at `+0x80`, byte `+0x78`, and `+0x40`, and returns the total (`0x11bd38–0x11bd78`). Thus the flag is latched from the first accepted image pose when the prior source count is zero. AddImage uses this same count before adding the incoming record.

The target initializer, builder slot `+0x10` at raw `0x10f6a0`, passes the supplied start matrix through its child initializer and inserts the resulting targets. The traced method itself does not write the builder `+8` orientation byte. JNI `InitTargets` copies the supplied nine floats without transposition before this call (`0xefbbc–0xefbf8`). JNI `AddImage` likewise copies the nine-float pose and dispatches through builder slot `+0x18` (`0xef754–0xef770`, `0xef78c–0xef798`). The builder byte begins at zero and is set from the first accepted image's matrix. The JNI classifier takes no display-rotation argument. Java's `exy.m8035e(int)` sets a different Java-side `f20922p` UI/render flag for mode values 3 and 4; it is not the native builder byte.

The `0x10fc60` control flow makes the initial-image rule explicit. It calls child/session `+0x50` with the computed angle and branches on whether source count is zero (`0x10fd1c–0x10fd6c`). If count is nonzero, it normalizes the angle and conditionally adds 90° using cached builder byte `+8` (`0x10fd50–0x10fd64`). If count is zero, it bypasses that cached byte and derives the offset live from the current input pose's `abs(R[1,0]) > abs(R[1,1])` (`0x10fd6c–0x10fddc`). Both paths enter the same strict roll bands (`0x10fddc–0x10fe50`).

This reveals a concrete parity risk in the host's current `orientation_shift_90 = capture_display_rotation % 180 != 0`: native orientation guidance is selected by the live pose's raw-axis dominance while there are no sources, and by the first accepted source pose's cached dominance after source count becomes nonzero. The host uses display parity throughout. For a pure in-plane roll, native applies the offset above 45° (strict tie means no offset); display parity can disagree at any roll that crosses that threshold independently of the display. To match this stateful native policy, use the live pose's dominant axis while the committed source list is empty, then derive and persist/recover the flag from source 0's pose. No engine code was changed in this audit.

## Host v2 port contract

The Android v2 capture path now uses the same strict dominant-axis test for orientation guidance: while the committed source list is empty, evaluate the current raw-camera-to-world pose; after source 0 is committed, evaluate and retain that source's saved quaternion pose for the rest of the session. Undoing the final source returns the gate to the current-pose rule. The helper validates the chosen rotation matrix and preserves the native strict tie behavior at 45°. Version 1 recovery continues to use its saved display-rotation parity, with the current display rotation as an explicit fallback when old metadata omitted it.

Version 2 creation requires a valid initial display rotation and persists the portrait/landscape UI choice alongside the initial pose. Recovery validates that UI metadata and recomputes initial FOV axes and pitch from the saved initial quaternion. The gate's first-source pose comes from the existing committed source record, so restart and undo use the same state as source history. Local pure Kotlin tests cover 30°, 60°, the 45° tie, live-pose changes before the first source, source-0 retention across changes/recovery, undo-to-zero, legacy v1 display parity, and rejection of a v2 pose without display/UI metadata. Android instrumentation tests were added for persisted source pose and the null-display rejection; Gradle execution remains unavailable in this checkout because `gradle-wrapper.jar` is absent.

The v2 start pose is now canonicalized exactly once: creation computes `q0 = quaternion(input)`, uses `R0 = fromQuaternion(q0)` for pitch and FOV-axis selection, and persists that same `q0`. Recovery reconstructs `R0` from the stored quaternion before validating those values. This keeps the strict axis decision stable at exact floating-point ties without adding an epsilon to native's `abs(R[1,0]) > abs(R[1,1])` comparison. A deterministic near-general exact-tie fixture exercises the prior failure: re-encoding `R0` as a second quaternion can move the decision by one ulp. The unit test verifies the single canonical quaternion preserves its class; Android recovery coverage also asserts saved FOVs and target IDs.

## Scope / remaining confidence

The exported JNI byte handoff and FOV/start-pitch math are direct instruction evidence. The generator call agrees with the previously mapped Photo Sphere constructor/strategy stack. This probe did not execute the proprietary binary; it reconstructs the straight-line computation from ARM64. Device-specific source-camera type/intrinsics and any lens-correction object remain separate unknowns.
