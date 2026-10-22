# Checkpoint 186: planned-axis coverage orientation policy

## Result

The v2 coverage guidance path now keeps its roll class anchored to the immutable capture plan and applies the recovered ±20° roll rule at every nonpolar target. The host check also runs above the native `abs(pitch) > 40°` exemption. Only a raw `target_hit` whose ID maps to an explicit generated `latitude_rad` of +π/2 or −π/2 is exempt. Version 1 display-rotation behavior remains unchanged.

This is an orientation safety rule for the recovered capture behavior. It does not establish a continuous coverage proof, account for sensor error, or guarantee a real panorama has no gaps.

## Changed app files

- `android/app/src/main/java/at/persie0/photosphere/CaptureGeometry.kt` — v2 `orientationShift90` now selects the saved planned pose first, then falls back to the first source for older manifests that lack plan metadata, then the current pose. Version 1 remains display-based.
- `android/app/src/main/java/at/persie0/photosphere/CoverageOrientationPolicy.kt` — new pure Kotlin host rule. It compares current roll against the plan's axis class and permits the recovered classes within ±20° of 0° or 180°; missing v2 plan data fails closed. It provides explicit-pole detection using target ID and latitude.
- `android/app/src/main/java/at/persie0/photosphere/CaptureActivity.kt` — reads target IDs and `latitude_rad` from the actual target layout JSON, evaluates the host policy from the raw `target_hit`, preserves that hit while forcing `capture_allowed=false` on rejection, and routes the existing “Rotate device” status to host rejections.
- `android/app/src/test/java/at/persie0/photosphere/CaptureGeometryTest.kt` — tests immutable planned-axis preference and keeps the legacy expectations.
- `android/app/src/test/java/at/persie0/photosphere/CoverageOrientationPolicyTest.kt` — pure JVM tests for the witness, thresholds, plan orientations, explicit pole exemption, archived pose set, and v1/noncoverage behavior.

The independent Rust changes in this shared checkout are owned by root and are not part of this policy report.

## RED/GREEN evidence

The immutable-plan regression test was added before changing the v2 preference. The focused `CaptureGeometryTest` run failed at that new expectation because the old code selected the first saved source's rolled axis. That is the relevant pre-change RED. A separate earlier `orientation-red.log` is for a different orientation-filter task and is not evidence for this change.

After the policy and integration changes, the focused pure JVM suite passed: `OK (30 tests)`. It includes the changed geometry tests, new coverage policy tests, and `ScreenGuidanceTest`. The policy suite checks the actual +50° pitch quarter-turn witness; both ±20° boundaries; 21°, 45°, and 90° rejection at both pitch signs; portrait and landscape plans; explicit north/south poles and a near-pole nonpole; every source in the 31-pose archived witness; and unchanged v1/noncoverage behavior.

The repository Gradle task could not be run in this environment because the wrapper needs Gradle 8.9 and the distribution was unavailable offline. The following equivalent focused compilation and JUnit run used the local Kotlin compiler and JUnit jars from the workspace root:

```sh
cd /workspace/scratch/a2ee55373e22
kotlin/kotlinc/bin/kotlinc \
  engine186/android/app/src/main/java/at/persie0/photosphere/CaptureGeometry.kt \
  engine186/android/app/src/main/java/at/persie0/photosphere/CoverageOrientationPolicy.kt \
  engine186/android/app/src/main/java/at/persie0/photosphere/ScreenGuidance.kt \
  engine186/android/app/src/test/java/at/persie0/photosphere/CaptureGeometryTest.kt \
  engine186/android/app/src/test/java/at/persie0/photosphere/CoverageOrientationPolicyTest.kt \
  engine186/android/app/src/test/java/at/persie0/photosphere/ScreenGuidanceTest.kt \
  -cp junit.jar -d /tmp/coverage-orientation-tests.jar
java -cp /tmp/coverage-orientation-tests.jar:junit.jar:hamcrest.jar:kotlin/kotlinc/lib/kotlin-stdlib.jar \
  org.junit.runner.JUnitCore \
  at.persie0.photosphere.CaptureGeometryTest \
  at.persie0.photosphere.CoverageOrientationPolicyTest \
  at.persie0.photosphere.ScreenGuidanceTest
```

Root also reports the full 277-test Rust suite green. No broad Android suite result is claimed here.

## Integration review

The actual target layout uses integer `id` and `latitude_rad`; `configureTargets()` builds the ID-to-latitude lookup from those fields. `guidance()` extracts the native `target_hit` before applying the host rule. In the native evaluation path, the nearest target hit is computed independently from the gate-open decision, so the target ID remains available when another gate rejects capture. This allows the policy to exempt only a genuinely selected explicit pole target.

A host orientation rejection sets `capture_allowed=false` and `host_orientation_rejected=true`, while preserving `target_hit`. `updateGuidance()` uses the existing “Rotate device” string when either the native orientation status or host rejection is active. The same `guidance()` method runs during live guidance before automatic capture and inside `CaptureActivity.capture()`'s `beforeShutter` validator. `CameraCapture` calls that validator before requesting the image and again at the shutter callback; the second result controls whether the image is accepted. I found no alternate shutter path in this flow that bypasses the policy.

Pole exemption is keyed to the actually hit target ID and its generated latitude, not merely to camera pitch. Thus a high-pitch nonpole retains the ±20° rule, while explicit +90° and −90° targets remain capturable through arbitrary roll.

## Intentional native-policy difference and limits

The native device orientation status deliberately exempts roll whenever `abs(pitch) > 40°`. The host v2 coverage rule intentionally does not inherit that exemption for nonpole targets because the checkpoint186 accepted-pose witness uses it to change the source axis and creates nominal frustum gaps. Explicit poles remain exempt because world-up roll has no stable meaning there.

The preserved counterexample and its bounded assumptions are in [`accepted-pose-coverage.md`](accepted-pose-coverage.md), with deterministic inputs/results in [`accepted-pose-coverage.json`](accepted-pose-coverage.json) and its generator in [`accepted-pose-coverage.py`](accepted-pose-coverage.py). Root reviewed the witness as a nominal pinhole-frustum miss on a 1° ray-center raster after a reachable 31-target traversal. The exact witness has three 2.74° accepted offsets under a 2.75° native hit radius, with zero modeled movement speed. It is not a continuous-sphere proof, a device measurement, or a photographed-panorama result. The new ±20° host check constrains this recorded set; the tests do not prove all continuous poses or sensor-noise margins.
