# Photo Sphere checkpoint 202 — pose producer, capture parity, and gallery progress

Date: 2026-10-23
Audited build: Google Camera 8.8.225.510547499.09, version code 66251366
Native library SHA-256: 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1

This checkpoint records six parallel Luna traces plus root verification. It extends checkpoint 201; it does not establish complete 1:1 output parity.

## Newly recovered orientation producer

The JPEG orientation record's matrix producer is p000.eyi.m8046f(), documented in research/eyi.java around lines 121–135.

- When the estimator is initialized, the method copies its filtered 4x4 attitude from eas.m7015h() into a float matrix. The estimator embeds the 3x3 entries in OpenGL column-major order, with element (row i, column j) at j*4+i.
- It applies Android Matrix.rotateM with a fixed 90-degree X rotation, then Matrix.multiplyMM with a Z rotation using the display angle stored by eyi (initially 90 degrees). Under Android Matrix operation semantics, this is consistent with Rz(display) * Rfiltered * Rx(90); treat that equation as an operation-order description, not as recovered body/world frame labels.
- If the estimator is not initialized, the getter reuses its last cached estimate.
- The JPEG callback in p000.exk extracts indices 0,1,2,4,5,6,8,9,10, writes those nine floats and a sequential float32 additive checksum. The native reader validates that checksum with 0.001 tolerance.
- Gyroscope integration and accelerometer gravity correction feed the attitude estimate. Magnetometer data is handled separately for compass capture metadata.

This closes the producer-to-writer transform path more tightly than checkpoint 201. It still does not prove physical axis/sign labels, whether this callback snapshot equals the renderer's final pose snapshot, or equality with engine189's D*R*D sidecar. Do not change the app matrix convention or shutter-time pose handoff without a controlled same-pose fixture or original-render output oracle.

## Guidance selection and camera projection

- Native TargetManagerCommon chooses the nearest target across all states. GetTargetInRange returns that nearest target only inside 15 degrees; a capture hit also requires that same target to be active and inside the dynamic hit angle.
- engine189 computes both all-state nearest/in-range and nearest-active separately. GuidanceOverlay uses nearest_active_target for the highlighted active dot and corner cue. A closer captured/inactive target can therefore differ from the target that gates capture.
- The Java renderer's exact corner-arrow selection was not recovered. Existing source shows the target manager/renderer calls GetTargets and GetTargetInRange, but does not join those outputs to arrow drawing. The selection difference is a parity risk, not proof that displayed target coordinates are shifted. Keep the next-active-point cue until the original arrow contract is established.
- Rotation, display FOV swap, letterboxed preview bounds, and overlay projection are internally consistent in engine189 tests. No concrete projection error was found.
- Stock Java selects approximately 320-pixel preview and 3000-pixel still sizes, preferring 4:3, then supplies Camera.Parameters horizontal view angle to LightCycle. engine189 follows a similar size policy and records JPEG dimensions. Neither path proves that reported FOV matches the still crop on every HAL. A chart capture is needed before changing FOV.
- Stock GCam leaves Camera1 AE/AWB locks off; engine189 locks supported AE/AWB without an explicit convergence wait. No paired JPEG/EXIF measurements show this explains brightness variation. Preserve current policy pending same-scene shutter, ISO, and white-balance evidence.

## Incremental alignment boundary

engine189 rebuilds the visual-edge solve from stored sensor-pose priors when each source is added; it does not feed prior refined poses back as new source poses. Native AddImage is confirmed to retain indexed camera clones in an estimator StandardRosette, and AlignNextImage dispatches through a singleton vtable. JNI exposes GetOrientationEstimate, but no named accessor for per-image rosette poses was found. The exact native seed/update behavior remains unknown, so the engine189 strategy is a parity hypothesis, not a confirmed mismatch. A useful next experiment is an Android/JNI harness with three images and deliberately biased pose priors, sampling native orientation estimates after each AddImage/AlignNextImage call.

## Blend and seam boundary

Checkpoint 201 links mask-vector records to selector-specific plane views, mask-gated accumulation, and the same three parent records later consumed by collapse. It does not identify the planes' color semantics, final normalization, or final panorama bytes.

Root reran checkpoint189's native collapse corpus against the pinned library. All four synthetic shapes passed: 5x4 at 2 levels, 9x7 at 3 levels, 17x16 at 4 levels, and 33x34 at 4 levels. Separate checkpoint195 native interleave fixtures also match. These remain isolated arithmetic/component oracles, not an end-to-end three-plane renderer oracle. The production RGB renderer should not be changed until a runtime fixture captures all three collapse-entry records and compares final pixels.

Native seam progress is source-pass work counts, including skipped/empty passes; it is not true completed-blend percentage or an ETA. The app already reports the recovered seam stage and counts. No additional production seam change is justified by this trace.

## Gallery notification diagnostic improvement

The render worker writes panorama.jpg and metadata before MediaStore publication. Thus an image viewable from the app's local capture folder can exist while the gallery item is still being copied or made visible.

The app continuation now reports:
- Writing panorama metadata.
- Creating a gallery item when no retry receipt exists.
- Actual copied bytes and total JPEG bytes during MediaStore copy, with callbacks at 1 MiB intervals and at completion.
- Finishing gallery publication while IS_PENDING is cleared.

Progress callbacks are best-effort and cannot abort a successful copy if notification posting fails. The existing terminal notification guard remains in place. This gives the user an exact stage and byte count; it does not put a timeout around a resolver call that blocks inside the platform provider. The lifecycle regression test now decodes the published image instead of accepting an empty stream.

Implementation is committed locally as engine189 commit c298907 on continuation/189. The full Android build and instrumentation did not run: the Gradle 8.9 wrapper distribution was absent and network access blocked download. A standalone Kotlin 2.0.21 harness compiled production GalleryPublisher.kt against minimal Android API stubs and exercised 2,097,275 bytes: it observed three increasing byte checkpoints, exact payload copy, and retry URI reuse. This validates the copy/progress algorithm only, not Android MediaStore, service notification behavior, or provider stalls. XML parsing and git diff checks passed. Do not call the gallery-hang issue fully resolved until it is tested on-device, especially if the provider stalls before copy begins.

## Verification and remaining parity work

- ELF hash pinned to the audited library above.
- Checkpoint 201's 56-instruction mask-to-plane probe and earlier checkpoint187/195/197 probes remain the static/native evidence base.
- Root reran checkpoint189 native collapse corpus successfully on 2026-10-23.
- engine189 Android changes were reviewed with git diff --check. Full Android build/instrumentation could not run because Gradle 8.9 could not be downloaded.
- A standalone Kotlin harness compiled the real GalleryPublisher.kt against minimal API stubs and passed a 2,097,275-byte copy, three increasing progress checkpoints, exact byte equality, and receipt reuse. This does not validate a real MediaStore provider.
- No camera exposure, pose convention, FOV, native guidance selection, or production RGB blend policy was changed based on unresolved hypotheses.

Remaining high-value steps:
1. Build a controlled native pose fixture that compares the recovered eyi transform with the actual renderer-consumed pose.
2. Recover the Java target-arrow selector or instrument original UI to establish its all-state versus nearest-active contract.
3. Capture a HAL chart fixture comparing preview FOV to still JPEG crop at the supported sizes.
4. Expose the native incremental pose/rosette after each alignment step through an Android/JNI test harness.
5. Capture all three native collapse-entry planes and final output for an end-to-end image oracle.
6. Test gallery publication stages on a device with large JPEGs and a deliberately slow or failing MediaStore provider.
