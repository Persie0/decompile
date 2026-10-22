# Exposure investigation

## Finding

The capture host leaves Camera1 auto exposure and auto white balance active for every still. `CameraCapture.open()` selects size, focus, FPS, JPEG quality and rotation, then starts preview without setting either lock. Each `capture()` calls `takePicture()` with the existing parameters; after the JPEG callback, `complete()` restarts preview. Since the camera remains unlocked, the preview AE/AWB routines can meter the next view before the next still. A room with unchanged lamps can therefore produce JPEGs with different brightness or white balance as the phone turns between bright walls, a dark window, and other content.

This is a concrete capture-policy weakness, though not a mismatch with the recovered Google Camera default. The user's uploaded 2048×1024 panorama visibly has uneven regions, but the original source JPEGs were not supplied, so their EXIF exposure values and pixel-level overlap consistency cannot be checked. The panorama alone cannot prove that every visible brightness change came from auto metering; its large coverage holes and misaligned regions are separate issues.

## Source evidence

- In `engine/android/app/src/main/java/at/persie0/photosphere/CameraCapture.kt`, `open()` applies capture parameters and starts preview without `autoExposureLock` or `autoWhiteBalanceLock`. `capture()` reaches `takePicture()` without locking; its `complete()` callback unconditionally calls `startPreview()`.
- The restored GCam archive is `research/google-camera-8.8.225.510547499.09.zip`, SHA-256 `e3893733c41acc88442424bd6649a51f62f6ad0fcc176b78c155500ccbfd0b65`.
- GCam checks device support for both controls in `p000/bni.java:169-174` and passes its two state flags into `Camera.Parameters` in `p000/bnc.java:199-205`. The flags (`p000/boi.java:73-76`) are booleans initialized without assignments in the default constructor (`:84-88`); a whole-archive reference search finds no writes to either flag except copying them in the copy constructor (`:183-184`). GCam therefore leaves both controls off by default in the inspected path. It calls `takePicture()` independently at `p000/bnc.java:289-293`.
- The app's own recovery flow closes the Camera on pause (`CaptureActivity.onPause()`), then opens a new Camera when resumed. Camera session files preserve accepted source JPEGs and poses, plus only the prior JPEG's exposure duration for the motion gate (`CaptureStore.recordExposure()`); they do not persist a lock state or camera exposure settings.
- The Rust high-quality profile enables the gamma photometric solve. `pipeline.rs` chooses either gamma exponents or overlap gains, not both; gamma mode supplies identity exposure gains and its gamma exponents to seam analysis and final rendering. The seam pass uses the transform to select seams, and the final render applies it to original source pixels once. This path does not appear to apply gamma/exposure twice. The solve has valid pairwise overlap sampling and returns `None` when there are no usable observations; the uploaded output does not include source files to validate that its capture overlap graph was sufficiently connected.

## Behavioral reproduction and limits

The relevant behavior is deterministic from the app call path: every successful still is followed by preview restart while auto metering remains enabled, and the next still is taken without a lock. Rotating from a bright wall toward a dark window changes the camera's metering input even if room lighting is fixed. This reproduces the condition that allows per-frame exposure drift, but the workspace has no attached Android device or original session JPEGs to measure the device's actual response. The uploaded panorama is an outcome example, not a controlled capture fixture.

## Policy decision

A lock-on-first-shutter policy addresses this weakness: allow preview AE/AWB to converge on the first target, lock each control only when supported, and hold it through subsequent stills. `CameraCapture.close()` releases the camera and resets the policy, so a resumed or new capture meters its reopened preview and makes a fresh lock decision at its first shutter. If a driver rejects the parameter update, the capture proceeds with automatic metering and retries the decision on the next shutter. This is an intentional improvement over the inspected GCam default, not a recovered GCam behavior. It cannot change exposure for sources already in a recovered session or compensate for motion blur and missing coverage.

Android's `Camera.Parameters` reference requires checking support before setting either lock. It states that locks survive `takePicture()` and autofocus, reset after `release()`, and warns against locking before the first preview because AE may not run. Source: [Camera.Parameters API](https://developer.android.com/reference/android/hardware/Camera.Parameters).

## Verification

The pure `ExposureLockPolicy` JVM tests pass (3 tests), covering independent AE/AWB support, no-supported-lock fallback, retry after a rejected update, and a fresh decision after camera release. The full Android Gradle test task could not run because Gradle 8.9 is not cached and the environment cannot reach `services.gradle.org`.
