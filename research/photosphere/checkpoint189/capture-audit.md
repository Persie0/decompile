# Checkpoint 189: capture and guidance correctness audit

## Scope and source

Read-only source review used files fetched directly from `Persie0/PhotosphereCleanroom` app ref `47ff8006ec2d8fa33f6a54afde9b796f4d0f3782`; no remote-restored files were copied into the workspace. Reviewed file Git blob hashes: `CaptureActivity.kt` b3a2966b1a612318ff45f313b6c0dfb2d4b6c2c3, `CameraCapture.kt` 7d5186edff635fa21de7513d3e2dea6fef3d8eb3, `CaptureGeometry.kt` de7381414b5307bb8ccdeb4d1c2f6584d7eece0c, `GuidanceOverlay.kt` ccafb0d36635d6c4abf02df98c7f677c3da6765b, `ScreenGuidance.kt` d35af393176978460ae3fc4118dd67ffd4d84ba2, `CaptureStore.kt` 57acc616b321e24cd56d8fad5b7c2bb599b46b79, and `ExposureLockPolicy.kt` 7a3ce7eab32d4a5dc2cc77a9cff9c49ef07a0f4b. Earlier orientation and notification checkpoints were read as context. The initially recorded local JUnit result used stale `engine189` files at old 0.3 snapshot HEAD `4b40cfd30c11b777521b4c5787f61161db6883ff`; it is explicitly superseded below. Root then confirmed hydration ready at `engine189` HEAD `2a144d780723aadc49fa9a8a666f4975570e2abe`. Current local Git blob hashes for the audited app and test files match the authoritative 47ff app ref, including both focused geometry test files.

## Finding

No reproducible target-projection, capture-gate bypass, header/corner layout, progress-state synchronization, or persistent terminal-Saving defect was found in the inspected call paths.

For rear Camera1, `CameraCapture.open()` passes `CameraInfo.orientation - physicalDisplayRotation` to `setDisplayOrientation()` and stores that resulting preview rotation. The overlay passes the same rotation into `ScreenGuidance.project()`. `CaptureGeometry.displayDirection()` maps raw right/up into screen right/down for 0°, 90°, 180°, and 270°; `ScreenGuidance.project()` swaps the raw horizontal/vertical FOV axes for quarter-turns. The `AspectPreview` uses the same quarter-turn to invert preview aspect. This agrees across the preview transform, projection, and target display calculations. `setRotation(0)` intentionally keeps JPEG pixels in raw sensor axes, while `SensorPose`/`CaptureGeometry.rawCameraToWorld()` apply the camera sensor orientation to the pose. The camera opener selects only the rear camera, so there is no unreviewed front-camera mirror path in this flow.

`CaptureActivity.guidance()` is shared by live guidance and the `beforeShutter` callback. `CameraCapture.capture()` invokes it once before `takePicture()` and again in `Camera.ShutterCallback`; the second result is what accepts the returned JPEG. `CaptureActivity.capture()` records that shutter-time pose, and no separate direct image callback path was found. Thus the host orientation policy is not bypassed between the visible reticle and a saved source in the inspected flow.

The header status TextView is fixed to two lines, and the preview plus overlay share the viewport; preview bounds are copied from the laid-out SurfaceView. Selected-target edge guidance is clamped to the overlay's safe bounds with a 24 dp inset. Existing `ScreenGuidanceTest` checks direct/edge projection, letterboxing, all four rotations, swapped FOV axes, behind-camera bearings, and invalid inputs. A live small-screen/font-scale device run was unavailable, so the source and focused tests do not establish every physical layout.

## User-facing progress and terminal notification

`CaptureActivity.updateControls()` reads the durable capture status and the service progress for the same capture ID; it only shows “Waiting to stitch…” when no live progress record exists, and polls the durable store every 500 ms while idle. `RenderService.progressText()` maps known native stages to localized labels, uses indeterminate progress when totals are unavailable, and displays the native `completed/total` counts and floored percentage when present. `RenderProgress.percent` clamps completion into `[0,total]`, avoiding out-of-range bars. The UI does not estimate remaining time.

For a successful render, the service writes the complete session and publishes the terminal Complete state under the same synchronized publish path before teardown. `publish()` rejects later same-ID nonterminal updates once Complete/Failed is stored. Final cleanup removes foreground notification 42, then posts the captured terminal state as ordinary notification 43 if the queue is empty. This confirms the checkpoint187 conclusion: a brief Activity-open-before-notification-publish interleaving is possible, but it does not establish persistent “Saving to gallery” after successful cleanup.

The native high-loop trace in the checkpoint189 progress report shows that one progress callback may advance when `WillItBlend` skips a source. The Android layer displays those native `completed/total` values verbatim under the “Blending” label. Thus that count is a stage/source-loop counter, not proof that each counted source produced a blend operation or a fraction of total wall-clock work. The host does not call it a time estimate; this audit did not find a separate Android progress calculation defect.

## Exposure lifecycle risk, not confirmed as a defect

A pause/reopen path can re-meter during a panorama: `CaptureActivity.onPause()` closes Camera1; `CameraCapture.close()` resets `ExposureLockPolicy`; on resume, `open()` starts preview, and the next shutter locks whatever AE/AWB values that new preview has reached. The previous source's EXIF exposure time is recorded in the session and supplied to native guidance as `previous_exposure_ms`, but this is a motion-threshold input, not a request to restore the prior exposure. Therefore a changed scene after backgrounding can produce a different exposure on the next source.

This is a reachable code-level opportunity for exposure drift, not a measured capture-quality failure. No camera hardware trace or changed-exposure JPEG pair was available, and re-metering on camera reopen is explicitly documented in the policy. Do not treat it as an observed bug or make a fix based on this audit alone. A meaningful confirmation would capture a first source, pause the app, resume while aimed at a substantially different luminance, capture the next source, and compare EXIF shutter time, ISO (when available), and normalized overlap brightness against a no-pause control.

## Notification context

Checkpoint 187's narrow `store complete -> Activity can open -> service publishes Complete` ordering remains only a brief static interleaving. It is not evidence of a persistent Saving notification after successful cleanup. This audit found no reason to reclassify that window as a current notification defect.

## Checks

- Superseding current Kotlin/JUnit run: compiled all eight pure production files and all eight corresponding pure JVM test files from `engine189` HEAD `2a144d780723aadc49fa9a8a666f4975570e2abe`; JUnit reported **OK (58 tests)**. Relevant current local blob hashes match the app ref: `CaptureGeometry.kt` de7381414b5307bb8ccdeb4d1c2f6584d7eece0c; `ScreenGuidance.kt` d35af393176978460ae3fc4118dd67ffd4d84ba2; `CaptureGeometryTest.kt` 81b55c891686092a183e684d0127a6d31111f6a0; `ScreenGuidanceTest.kt` c15bc93900a9c0c1201453cf9e6c07b3e6ab6288. Other compiled production/test source files and hashes are recorded in the JSON.
- The authoritative wrapper JAR is present and hash-matches blob `2c3521197d7c4586c843d1d3e9090525f1898cde`. `bash gradlew :app:testDebugUnitTest --offline` reached the wrapper but could not download Gradle 8.9 because network access is unavailable. The Gradle task remains unverified for this environment reason.
- No RED check exists because no source defect was isolated; no application change was made.
- Physical device capture, AE/AWB convergence, notification shade behavior, and live layout across OEM/font-scale combinations were not tested here.
