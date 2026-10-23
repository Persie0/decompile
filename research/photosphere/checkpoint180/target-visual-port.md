# Checkpoint 180 — Android target-dot fade port

Implemented the recovered normal-dot alpha fade in Android guidance. Scope was limited to `ScreenGuidance.kt`, `ScreenGuidanceTest.kt`, `GuidanceOverlay.kt`, and `GuidanceOverlayTest.kt`; the four requested files are the only implementation/test files touched. No engine, version, docs, or GitHub/CI files were changed.

`ScreenGuidance.normalTargetAlpha(rawDirection)` accepts a raw-camera vector in right/up/forward coordinates, safely normalizes after scaling by its largest absolute component, and computes the angle to camera-forward `+Z` using `acos(clamp(z/norm,-1,1))`. It returns full alpha through 12°, linear fade to zero at 22°, and zero for malformed, non-finite, or zero rays. Max-component scaling avoids overflow for large finite vectors. The overlay applies this scalar only to the blue normal-dot fill and restores alpha to 255 before the selected white ring. Center reticle, selected ring, persistent badge and icon, accessibility cue, and edge arrow remain full-opacity; the badge background keeps its designed alpha of 220.

## Test-first record

Added pure unit cases first for 0°/12°/17°/22°/40°, scale invariance, and invalid inputs. Compiling then failed with 11 unresolved-reference errors for the missing `normalTargetAlpha` API (RED). Implemented the scalar and overlay wiring, then compiled the six existing pure Kotlin components and all local JVM test sources and ran JUnit (GREEN): 47 tests passed.

Command used from workspace root:

```sh
bash kotlin/kotlinc/bin/kotlinc \
  engine/android/app/src/main/java/at/persie0/photosphere/ScreenGuidance.kt \
  engine/android/app/src/main/java/at/persie0/photosphere/CaptureGeometry.kt \
  engine/android/app/src/main/java/at/persie0/photosphere/OrientationFilter.kt \
  engine/android/app/src/main/java/at/persie0/photosphere/SensorPoseEstimator.kt \
  engine/android/app/src/main/java/at/persie0/photosphere/CaptureSequence.kt \
  engine/android/app/src/main/java/at/persie0/photosphere/RenderProgress.kt \
  engine/android/app/src/test/java/at/persie0/photosphere/*.kt \
  -cp junit.jar:hamcrest.jar -include-runtime -d /tmp/android-unit.jar
java -cp /tmp/android-unit.jar:junit.jar:hamcrest.jar org.junit.runner.JUnitCore \
  at.persie0.photosphere.ScreenGuidanceTest \
  at.persie0.photosphere.CaptureGeometryTest \
  at.persie0.photosphere.OrientationFilterTest \
  at.persie0.photosphere.SensorPoseEstimatorTest \
  at.persie0.photosphere.CaptureSequenceTest \
  at.persie0.photosphere.RenderProgressTest
```

Added instrumentation bitmap coverage with density-aware target coordinates: a non-selected 17° blue point is asserted to have alpha in a tolerance around half, while the selected 13° white ring and its corner arrow remain opaque. The selected normal blue fill also fades; the ring is sampled at its16dp radius. Root review corrected the initial test, which incorrectly sampled the faded13° dot center and expected opacity255. Existing center, behind-camera arrow, and RTL narrow-badge instrumentation tests are unchanged. Per task instruction, instrumentation was not run locally because there is no local Android SDK; root-owned CI/native checks should run it.

