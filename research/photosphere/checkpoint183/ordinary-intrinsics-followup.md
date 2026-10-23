# Ordinary PhotoSphere FOV → native Reset trace

This note traces Java arguments. The [native follow-up](ordinary-source-camera-followup.md) establishes that this ELF's `Init` JNI entry does not read the incoming integer dimension arguments before overwriting them. Dimensions are concretely consumed through `ProcessFrame`; a Java Init signature alone does not establish native dimension use.

Source: restored GCam 8.8.225.510547499.09 Java archive at `research/google-camera-8.8.225.510547499.09.zip`. Scoped source extracts with original line numbers are alongside this note under `p000/` and `com/google/android/apps/lightcycle/panorama/`.

## Ordinary capture path

1. `p000/foc.java:251` initializes `f22838Q = 1`, the PhotoSphere orientation/mode. `foc.java:493-501` keeps the `pano_orientation_photosphere` selection at value 1 and asks the controller to reset when changing into that mode.
2. `p000/foc.java:647-654` sets up the camera preview and stores the selected preview width and height in the rendering controller. `foc.java:656-667` passes mode `i` to `exm.m8010h(i)`; when the field-of-view parameter is non-positive, it substitutes mode 6, which takes `m8010h`'s default PhotoSphere branch.
3. The native reset join is `p000/exm.java:388-395` → `p000/exh.java:36-41` → `com/google/android/apps/lightcycle/panorama/LightCycleNative.java:58`. For PhotoSphere, the Java arguments are the local session directory path and `m8003a()`'s scalar FOV in degrees. The JNI declaration is `ResetForPhotoSphereCapture(String, float)`: no width, height, rotation, or orientation argument is passed to Reset.
4. `exm.java:383-385` populates the ordinary FOV input from legacy `Camera.Parameters.getHorizontalViewAngle()`. `p000/bni.java:22-35` shows that the camera capability wrapper records both `getHorizontalViewAngle()` (`f3975u`) and `getVerticalViewAngle()` (`f3976v`); Reset's `exm` path uses only the horizontal angle.
5. `exm.java:199-223` resolves the actual scalar: use dynamic setting `field_of_view_millidegrees` divided by 1000 when positive; otherwise pass the camera horizontal view angle through `exd.m7977a`. `exd.java:20-47,51-60` supplies model overrides (HTC M7 family 56.69°, Motorola ghost 53°; default -1 means use the camera value) and falls back to 55° only when reported FOV exceeds 160°. `m8003a` has another >75°→55° fallback only if its resolver returns non-positive (`exm.java:200-209`).
6. The separate native initialization is `foc.java:723-745`: it selects dimensions from the camera stream configuration and calls `LightCycleNative.Init(width, height, fov, callback)`. Its FOV input comes from camera capability `bnqVar.mo2720e().f3975u` passed through `exd.m7977a` (`foc.java:734-744`); this `Init` call does not read the `field_of_view_millidegrees` setting. Consequently, a positive dynamic override can make the later ordinary Reset scalar differ from the earlier Init FOV. Frame processing later passes byte buffer plus width/height (`exp.java:978-986`). Rotation is a separate ongoing input: `exp.java:435-437` sends the sensor-filtered matrix with `LightCycleNative.SetFilteredRotation`; the JNI declaration is at `LightCycleNative.java:68`. Thus dimensions and physical rotation reach other native calls, not `ResetForPhotoSphereCapture`.

## Calibration preference is a write-only key here

`p000/eym.java:28-41` is the sole archive-wide occurrence of the literal `photoSphereCalibratedFieldOfView`: after `LightCycleNative.CalibrateFieldOfViewDeg(sessionPath)` returns a positive value, it stores it via default SharedPreferences `putFloat`. The worker runs after `FinishCapture` in `p000/foa.java:34-53`; the calibration flag is set from `m8004b() <= 0` in `p000/fnr.java:45-48`, and `eym.java:30-34` bypasses calibration when that flag is false.

A scan of every ZIP member found no reader of `photoSphereCalibratedFieldOfView` (only the `eym.java:40` writer). The ordinary Reset reader is the `field_of_view_millidegrees` dynamic config lookup in `exm.java:217-222`, not SharedPreferences. Do not treat the calibration write as an input to ordinary Reset based on this archive.

## Sweep distinction

The product Java API has the single native calibration declaration `LightCycleNative.java:16` and its single caller `eym.java:38`. There are no Java declarations or callers named `CalibrateFieldOfViewDeg55`, `...65`, or `...45` in this archive; those sweep names belong to a separate native investigation/harness and are not the ordinary PhotoSphere Reset path described above.

## Evidence extracts

- `p000/exm.java` — ordinary FOV resolution and mode-to-Reset dispatch.
- `p000/exh.java` — synchronized PhotoSphere JNI wrapper.
- `p000/exd.java` — device-specific defaults / outlier handling.
- `p000/din.java` — the `field_of_view_millidegrees` key name.
- `p000/bni.java` — legacy camera horizontal and vertical view-angle acquisition.
- `p000/foc.java` — selected dimensions, `Init`, session mode, and camera setup.
- `p000/exp.java` — per-frame dimensions and filtered rotation handoff.
- `p000/fnr.java`, `p000/foa.java`, `p000/eym.java` — calibration condition, post-capture worker, and preference writer.
- `com/google/android/apps/lightcycle/panorama/LightCycleNative.java` — native API signatures.
