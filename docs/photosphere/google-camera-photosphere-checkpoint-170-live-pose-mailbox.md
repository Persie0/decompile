# Live Photo Sphere tracker: mapped contract and next port increment

Target build: Google Camera 8.8.225.510547499.09 (version code 66251366), ARM64 `liblightcycle.so` SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

This note is research for the independent Rust/Android port. It contains behavioral contracts and evidence pointers, not Google function bodies or a proposed binary dependency.

## Current gap

The Android host currently has a continuous sensor attitude and a Camera1 display preview, but it does not hand preview frames to a visual tracker or apply visual pose corrections. `CaptureActivity` advances targets from the sensor-derived pose; `CameraCapture` configures the preview but has no preview callback. This is a materially smaller system than GCam's live path. The parity table records the same boundary: Android gravity/gyro filtering is implemented, while native calibration and live visual tracking are open (`engine/docs/PARITY.md`, “Current coverage” and “Android host continuation”).

## Recovered live dataflow

The source and native mapping establish this sequence:

1. `p000.eyi.m8046f()` obtains the estimator's 3×3 attitude, expands it to a 4×4 OpenGL matrix, applies the fixed 90° X correction, then the display-rotation Z correction. The Java implementation is in `research/eyi.java`; its field `f20974k` is the current display correction angle, and the final matrix multiply is at lines 120–135. `p000.exp` supplies that filtered matrix to `LightCycleNative.SetFilteredRotation()` continuously (`research/implementation-map.md`, §§5 and 8).
2. The GL render/update method `p000.exp.m8012h` passes each Camera1 preview callback byte array plus width, height, and `gyroCalibrationCompleted && captureIsActive` to `ProcessFrame`. It then consults the native capture flags and only requests a still when tracking is valid, `TakeNewPhoto` is set, no still is already in progress, and the module allows capture (`research/implementation-map.md`, §§8–9, 1405–1529).
3. JNI `ProcessFrame` is at raw ELF `0x0eeef4`. It sends the frame to the global frame processor's vtable `+0x20`; that implementation is raw `0x0f24b4`. Its selector-1 branch invokes raw `0x3a779c`, which converts Y plus interleaved VU to RGB using limited-range BT.601-like fixed-point math. The input is NV21-compatible; the camera's exact runtime preview format is not proven because Java does not pass the format ID. See `research/implementation-map.md` §8 and checkpoint 41 summary in §25.
4. After processing, JNI gets the current tracker pose and calls CaptureSessionBuilderImpl. Its recovered vtable roles include `+0x48` target-hit evaluation, `+0x78` device-orientation gate, and `+0x70` dynamic hit angle (`research/implementation-map.md` §§8, 26 and vtable table at §1611). JNI state bytes are `TargetHit 0x4170d8`, `TakeNewPhoto 0x4170d9`, `MovingTooFast 0x4170da`, `PhotoSkippedTooFast 0x4170db` (§1392 onward).
5. On a hit, a still is accepted only if the Java allow-capture argument is true and the sensor movement flag plus native orientation-status gate both pass. On acceptance, `AddImage(pose)` reserves the native path; the still callback persists JPEG and the corresponding pose row; a worker later calls `AlignNextImage()` once for each queued file (§§9–10, 1508–1541).

The continuous image tracker is therefore upstream of target/capture decisions. `MovingTooFast` is not a second native visual-motion detector: Java derives it from bias-corrected gyroscope speed and prior JPEG exposure, then writes it with `SetSensorMovementTooFast(boolean)` (§§26–27). The native target manager performs angular nearest-target selection on the pose returned by the frame/tracker path.

## Sensor correction and calibration boundaries

The Java estimator in `research/eas.java` is a gravity-corrected 3-DOF multiplicative attitude filter. Its input gyro is bias-corrected by `eyi.f20971h`, but the inspected Photo Sphere path only zeroes this external vector; native `EndGyroCalibration` returns a bias for logging and no Java assignment back to `f20971h` was found. Native calibration may keep its own state, but its estimator and whether it updates the visual tracker are unresolved. These conclusions, frame equations, and caveats are recorded in [checkpoint 166](../google-camera-photosphere-checkpoint-166-sensor-ekf.md), especially “Separate gyro calibration”. Do not route the returned calibration vector into the Rust/Android gyro stream as though that handoff were proven.

The mapped native architecture names sensor rosettes, image rosettes, sensor constraints and `GetOrientationEstimate`; so the sensor matrix is a pose prior to visual alignment, not simply an overlay input (`research/implementation-map.md` §11.1). However, the specific live `ProcessFrame` visual correction equation, fusion gain, tracker reset/loss rules, and calibration-to-tracker feedback are not recovered. Offline `AlignmentEstimator::AddImage` feature matching, optical flow, and robust solves are mapped, but those constants describe still-image alignment and must not be copied into the preview tracker by assumption.

## Rosette distinction

The finalized native session builds `preview_rosette_` separately from the live tracker. `SessionImpl` stores the constructed rosette at `+0x60`. Its constructor helper raw `0x3440ec` collects ordered per-image camera-model pointers through provider vtable `+0x10`, allocates a 64-byte rosette, and constructs it through raw `0x343e74`; this is an image-camera/pose collection, not a visual-preview pose filter. Mapping establishes ordered collection and count invariants, but not camera-model pointer to source JPEG identity (`research/implementation-map.md` §§32–33 and §900). Preserve this separation in a port: live tracking updates a current pose estimate; accepted full-resolution stills extend the source-image rosette; final session rosette derives from aligned still cameras.

## Native pass: no live visual pose feedback

I inspected the audited ELF locally (SHA-256 matches the target above) with Capstone and pyelftools. Read-only probes and captured disassembly are in `research/live_tracker/probe_native.py`, `initial-probe.txt`, `probe-jni.txt`, `processor-probe.txt`, `frameprocessor-detail.txt`, and `vtables.txt`.

### Sensor setter/getter is a raw matrix mailbox

The frame processor is allocated as a `0x2e8`-byte object by raw `0x0f214c` and its vptr is the relocated table at raw `0x3fd248`. Relative relocations in that table establish these entries:

| Vtable byte offset | Raw target | Observed behavior |
| ---: | ---: | --- |
| `+0x20` | `0x0f24b4` | Process preview frame |
| `+0x30` | `0x0f25a4` | Store nine matrix floats |
| `+0x38` | `0x0f25b8` | Copy those nine matrix floats out |
| `+0x40` | `0x0f25cc` | Return reset-pending byte at object `+0x2e4` |
| `+0x48` | `0x0f25d4` | Reset nested preview geometry and set reset-pending byte |

JNI `SetFilteredRotation` at `0x0ef848` reads the Android 4×4 matrix at float indices **0, 1, 2, 4, 5, 6, 8, 9, 10**; it deliberately extracts the upper-left 3×3 from the column-major 4×4 array, without a further transform or scale. It calls processor vtable `+0x30`. Raw `0x0f25a4` copies exactly 36 bytes to object `+0x2c0..+0x2e0`. `GetOrientationEstimate` at `0x0eee78` calls `+0x38`; raw `0x0f25b8` copies the same 36 bytes back. The setter/getter pair is an unfiltered matrix mailbox.

### ProcessFrame does not correct or gate the returned pose visually

JNI `ProcessFrame` at `0x0eeef4` passes preview bytes, width, height, and literal selector `1` to processor vtable `+0x20`. It then releases the Java byte-array elements, calls processor `+0x38` to copy the stored sensor matrix, and passes that matrix to CaptureSessionBuilder vtable `+0x48` for target-hit evaluation. JNI returns the same nine-float matrix as a Java `float[]`. The processor's return value is not inspected in this wrapper. Therefore the matrix returned to Java and supplied to native target evaluation is the matrix previously sent through `SetFilteredRotation`; no visual pose correction is applied on this path.

A complete `.text` operand scan found that processor member `+0x2c0..+0x2e0` is only initialized by the constructor, written by `0x0f25a4`, and read by `0x0f25b8`. `0x0f24b4` never reads or writes it. This is direct negative evidence for pose feedback in the observed live preview/capture path. It does not establish that every preview-side helper is a no-op: the processor also constructs per-frame geometry and manages preview textures.

`ProcessFrame` also updates the preview RGB buffer ring when selector bit 0 is set: it converts the callback's Y/VU planes into the selected RGB buffer, clears the processor's pending-reset byte at `+0x2e4`, and advances the index modulo the buffer count. The JNI wrapper does not use a frame-derived camera pose or tracker status returned by this work to replace the sensor pose.

On reset, the frame processor calls its nested geometry reset (`0x0f25d4` → `0x0f2b3c`) and sets byte `+0x2e4`; successful preview processing clears that byte. The accessor at `+0x40` exposes it to JNI `UpdateFrameTexture` (`0x0ef0c4`), which returns early while it is set. Once cleared, that JNI path fetches the last-written ring-buffer image via processor `+0x28` and uploads it to GL. Constructor initialization also sets the byte. This is a first-frame-after-reset texture guard, not evidence of pose loss, recovery, or visual relocalization. Do not implement it as tracker confidence.

### Native gyro calibration does not feed the live sensor matrix

The `StartGyroCalibration` JNI wrapper (`0x0efe10`) starts native calibration through the session builder and frame processor. `EndGyroCalibration` (`0x0efe60`) copies the three integrated-gyro floats from Java, releases the array, then calls frame-processor vtable `+0x18` (`0x0f2488`) with that vector, the elapsed-time argument, and a three-float output buffer. The incoming third JNI argument after the array (sample count in the decompiled Java signature) is not read by the wrapper; the following integer argument is forwarded. The wrapper creates a Java three-float result from the output vector.

Raw `0x0f2488` calls the processor's nested calibration object (`processor+0x30`) through `0x0f2fac`, clears processor byte `+0x29`, then runs nested reset `0x0f2b3c`. The calibration implementation uses stored matrix/vector state and has a final small-vector gate at roughly `0.008` (immediate `0x3c03126f`); exact semantic units/branch meaning beyond the observed output guard still need validation. Crucially, this route does not call the `+0x30` sensor-matrix setter, does not write the sensor matrix member `+0x2c0`, and does not alter what `GetOrientationEstimate` copies. Java source inspection also found no assignment of the returned vector into `eyi.f20971h`. Therefore the native calibration result is returned for the Java caller/logging but is not shown to bias-correct the live EKF or its pose mailbox.

### Where image-based correction belongs

The recovered `sensor rosette`, `image rosette`, and `sensor constraints` evidence belongs to still-image alignment/final optimization. Captured JPEGs are queued to `AlignNextImage`, registered by `AlignmentEstimator::AddImage`, and participate in an aligned image rosette. The GlobalFocalLength path has separate visual match residuals and sensor-prior residuals (see `research/implementation-map.md` §§10–11.1 and the listed checkpoints 20/23/24). The string `Sensor and image rosettes have different numbers of images.` at ELF VA `0x00059a60` confirms a consistency check between those two per-image collections. This is the correction stage: after source images exist, optimize their rosette against image evidence while sensor poses act as priors. It is not feedback into the high-rate Android attitude estimate or preview target pose.

## Recommended bounded port increment

Implement **the exact live sensor-pose bridge and preview frame boundary**, not a live visual correction loop. The binary shows that GCam's capture target pose is sensor-only. A low-risk parity increment is to expose the same 4×4-to-3×3 extraction in a tiny pure helper and make Android's capture/guidance pose conversion explicit at that boundary, while preserving preview rendering separately. The current `CameraCapture` configures a preview format but has no callback; add an explicit callback only if needed to reproduce the native low-res RGB preview/texture path or to collect differential fixtures. The upstream converter is NV21-compatible, while the actual camera format used on a particular phone remains unproven.

For the first independently verifiable slice, implement a portable helper with the exact ABI: given a column-major 16-float Android matrix, extract indices `[0,1,2,4,5,6,8,9,10]` without transposition, scaling, smoothing, or changing frames. Test that sending then getting preserves all 9 values exactly, and separately validate the host's native-to-Rust frame conversion against known cardinal rotations. Keep accepted still poses immutable after shutter; the visual optimizer only updates per-image rosette state during incremental alignment/rendering. Do not feed visual corrections back into the running sensor filter.

This is the useful first port because it replaces a previously assumed-but-false live tracker architecture with the actual native contract. It also closes the preview adapter boundary without fabricating camera calibration, gyro bias, correction gains, or pose-loss rules. The next meaningful parity increment after this is an original-fixture comparison of each saved capture pose and the resulting native sensor/image rosette optimization, not a frame-to-frame camera tracker.

## Regression and acceptance checks

- **Preview adapter:** synthetic NV21 Y/VU planes of small known images convert to the expected RGB/grayscale values; assert byte-count/stride checks and explicit behavior for unsupported preview formats. Include odd dimensions only if the Android camera can produce them; otherwise validate rejection.
- **Sensor prior handoff:** with identity and known rotations, frame-to-tracker conversion preserves the agreed native frame and is stable at zero image motion. Verify no implicit +Z/−Z reflection or display rotation is applied twice; use `CaptureGeometry`/native frame helpers as the oracle.
- **Matrix bridge:** feed identity plus the Android 90°/180°/270° matrices through the extraction helper; verify each row/column ordering exactly matches the native nine-float matrix and never double-applies the display rotation.
- **Sensor-only gate:** with a fixed sensor matrix, vary preview pixels while holding target and gate inputs fixed; ProcessFrame's returned pose/target input must not change. Vary the sensor matrix with fixed pixels and verify the returned matrix changes only to the supplied matrix.
- **Frame adapter:** synthetic Y/VU planes convert to the expected RGB values; assert byte-count/stride validation and explicit handling for unsupported formats. Test modulo ring-index advancement, reset-pending set/clear behavior, and malformed-frame rejection as host behavior; do not copy undocumented Camera1 status semantics.
- **Integration boundary:** a callback's pose/time pair is immutable through processing, tracker work runs off the UI thread, and preview guidance can be switched back to sensor-only without changing any persisted session bytes or source JPEGs.
- **Later differential harness:** record same-device synchronized preview bytes, sensor events, accepted still timestamps, `orientations.txt`, and target/status transitions for GCam and port. Compare pose residuals and gate events per frame; only then decide whether to port calibration feedback and enable corrected poses for still capture.

## Open evidence needed for 1:1

Open for full 1:1 are the per-device preview format/geometry values, exact semantics of the preview-side geometry methods, full native EndGyroCalibration estimator equations and the Java caller's runtime state, and differential capture-time pose/rendered-output behavior. The native wrapper ignores the sample-count argument and forwards elapsed time; this should be independently checked against the captured Java call values on-device. The sensor-to-target pose handoff itself is mapped: there is no visual feedback into that live pose in the observed native path. Do not create a guessed preview-camera rotation tracker to imitate that behavior.

## Follow-up audit: aliases and the still-pose handoff

### Alias-aware scope of the sensor-only conclusion

I checked all code references that load the global frame-processor pointer cell at raw VA `0x417100` through its GOT reference at `0x412038`. An ARM64 ADRP/LDR scan found seven use sites: `0x0ed950`, `0x0edb48`, `0x0eee84`, `0x0ef0d0`, `0x0ef874`, `0x0efebc`, and `0x0f0df4`. The direct dispatches are lifecycle replacement/cleanup, `GetOrientationEstimate` (`+0x38` copy-out), `UpdateFrameTexture` (`+0x40` reset-byte and `+0x28` image-buffer reads), `SetFilteredRotation` (`+0x30` copy-in), `EndGyroCalibration` (`+0x18` calibration), and cleanup/logging. I found no additional call site through the global object that writes the sensor matrix.

This strengthens the narrowly stated result: on the live JNI `ProcessFrame` path, the nine-float pose returned to Java and passed to target evaluation is the last matrix sent to `SetFilteredRotation`. The full `.text` scan for object-relative accesses to `+0x2c0..+0x2e0` found the matrix mailbox initialized in the constructor, written by `0x0f25a4`, and read by `0x0f25b8`; `ProcessFrame` at `0x0f24b4` does not access it. No indirect callback from this processor can silently change the mailbox without a write to those offsets or a different aliasing path, and no such path is exposed by the global-pointer call sites above. **Confidence: high for absence of visual feedback into the returned/capture-gate pose; medium for the broader architecture.** This does not prove that preview-side helpers perform no image analysis or internal geometry updates; the port claim must remain about the published pose.

### Preview pose versus JPEG callback pose

The original Java code has two pose timestamps around an accepted still:

| Event | Original behavior | Source evidence |
| --- | --- | --- |
| Live capture decision | `exp.m8012h` receives the 9-float result from `ProcessFrame`, checks `TakeNewPhoto`, clones that array, expands it into a 4×4 matrix for the preview capture overlay, and passes the original nine floats to `AddImage` before requesting the still. | `research/original-java/google-camera/8.8.225.510547499.09/sources/p000/exp.java`, lines 970–1045; especially 986, 1003–1035. |
| Persisted orientation row | Asynchronous Camera1 JPEG callback `exk.mo2774a` calls `eyi.m8046f()` again, extracts matrix entries `[0,1,2,4,5,6,8,9,10]`, and appends that fresh matrix plus its checksum to `orientations.txt`. | `.../sources/p000/exk.java`, lines 20–43; extraction/write at 33–43. |
| Still callback | `exi.doInBackground` also reads `m8046f()[6]` for pitch-related capture state while processing camera callbacks. | `.../sources/p000/exi.java`, lines 19–24. |

`AddImage` therefore receives the sensor pose at the target-hit frame, while `orientations.txt` records the sensor estimate at JPEG callback time. Camera autofocus and shutter/callback latency can make these differ during motion. Java keeps the earlier array in `exm.f20747D` until the JPEG worker removes it (`exp.java` 1043; `ewo.java` around 200), but the observed worker only removes that array; it does not use it to replace the orientation-file row. The native AddImage builder receives the earlier nine-float pose (`JNI 0x0ef720` → CaptureSessionBuilderImpl `0x10f6c8` → session queue), and the callback writes the later row independently. Whether native incremental alignment ultimately prefers the queued pose or the persisted row for every workflow is still open; this must be checked against the completed Ghidra exports or a fixture trace before describing one as the sole optimization prior. **Confidence: high for two distinct matrices/timestamps and for their Java consumers; medium for downstream precedence.**

The current Android host samples and revalidates pose inside `Camera.ShutterCallback` and persists that pose with the returned JPEG (`engine/android/app/src/main/java/at/persie0/photosphere/CameraCapture.kt`, lines 93–104; `CaptureActivity.kt`, around `capture()` at lines 286–323). This is a useful deterministic contract for a port: carry an explicit timestamped pose snapshot with every JPEG and state whether it represents target acceptance, shutter, or JPEG completion. A regression test should inject controlled rotation between those three events and assert that the session's source pose is consistently the selected event's snapshot. A differential fixture can separately compare GCam's `AddImage` pose and `orientations.txt` pose delta during autofocus and while moving.

### Coordinate normalization at the capture boundary

Original `eyi.m8046f()` obtains the filter's current 4×4 matrix (or its cached last matrix), applies a fixed +90° X rotation via `Matrix.rotateM`, then left-multiplies a display-angle Z rotation (`research/original-java/google-camera/8.8.225.510547499.09/sources/p000/eyi.java`, lines 121–135). Both `SetFilteredRotation` and `orientations.txt` extract the same upper-left 3×3 column-major entries. `AddImage` receives the 3×3 returned by `ProcessFrame`, which is the same extracted mailbox matrix. `InitTargets` separately copies nine floats without transposition at JNI `0x0efb78`; native target generation uses the start matrix's pitch term `R[1,2]` and a dominant-axis FOV swap (see `research/capture_modes/start-pose-probe.md`).

The host's capture path intentionally turns Android device-to-ENU into raw-JPEG-camera-to-world, applies an anchor-yaw transform for guidance, and serializes a quaternion for each source (`CaptureGeometry.kt`; `CaptureActivity.currentPose()` / `capture()`). Those matrices are not byte-compatible with GCam's display-corrected OpenGL matrix by inspection: they are different declared frames and carry different 90°/display corrections. The host code has an explicit conversion path, but exact 1:1 parity still requires a cardinal-orientation table comparing GCam's 3×3 mailbox, its saved `orientations.txt` row, and host raw-JPEG-to-world pose for all sensor orientations and display rotations. Do not compare the raw nine floats without first aligning those frame conventions. **Confidence: high on the distinct operations and frames; medium on exact sign/order equivalence until a same-device fixture is available.**
