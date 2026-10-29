# Checkpoint 225 — Android instrumentation regression investigation

Date: 2026-10-29. This follows **checkpoint223**'s public Android
validation [Playground run 40810886636](https://github.com/Persie0/Playground/actions/runs/40810886636).
The full log is retained privately in
`PhotosphereCleanroom` branch `ci/capture223-40810886636`,
`docs/validation/runs/40810886636/capture223-emulator.txt`.

## Reproduced results

The Android build successfully completed both release JNI ABIs,
JVM regression tests, lint, debug APK/instrumentation package builds,
and 16 KiB native ELF load alignment checks. API35 x86_64 emulator
instrumentation ran **35 tests with 2 failures**.

1. `CaptureCoverageTest.portraitTargetsCoverTheSphereInRawImageAxes`
   required `existingRawAxisLayout.uncovered > 0`, expecting the old
   raw-axis layout to leave holes. The original test framework measured
   `Coverage(uncovered=0, uncoveredWithMargin=0)` instead. With the
   present target lattice, a test may **not require holes as evidence
   that orientation-aware targets improve coverage**. The patched
   test checks zero actual uncovered cells for both layouts and a
   non-worse 3.5° margin instead of a strictly better margin.
2. `GuidanceOverlayTest.nativeGuidanceMarksInactiveInRangeTargetWhileNextScanStaysOnActiveTarget`
   expected the white marker ring at a position projected using
   display rotation `90`, but `CameraCapture.Info(640,480,70,55,90,640,480,0)`
   gives the renderer `camera.displayRotation=0`. The producer
   `GuidanceOverlay.onDraw` calls
   `ScreenGuidance.project(raw,hfov,vfov,camera.displayRotation,...)`.
   `sensorOrientation=90` must not be used as the display rotation.
   The patched assertion projects with `overlay.info!!.displayRotation`,
   consistent with the same drawing path.

## Implementation boundary

[App PR #73](https://github.com/Persie0/PhotosphereCleanroom/pull/73)
adjusts only the two instrumentation tests. It does not change
native capture or rendering algorithms. The branch was recreated
from main after merging checkpoint224 to validate the combined source.

Public CI is [Playground checkpoint225](https://github.com/Persie0/Playground/actions/workflows/photosphere-android-guidance-225.yml),
which checks JNI, JVM, lint, APK, alignment and API35 instrumentation.
No passing instrumentation result is asserted until that run finishes.

## Future parity limits

Neither test correction establishes equality with original GCam's
physical camera display rotation, sensor-orientation adaptation,
target activation order or full 360-degree per-device capture geometry.
The original Android Photo Sphere binary and live handset traces are
still needed for complete 1:1 parity.
