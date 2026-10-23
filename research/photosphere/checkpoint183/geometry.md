# Geometry and source-axis trace

This report describes the pre-fix0.6 behavior. Source `54a26a2f` wires the persisted plan pose into the Activity gate; see [fix](geometry-fix.md) and [final review](geometry-final-review.md). The characterization probe was moved from the temporary engine test target to [axis_mismatch_probe.rs](axis_mismatch_probe.rs) in this private research directory.

## Conclusion

There is a deterministic v2 target/source axis mismatch path. `CaptureStore.create()` freezes the target FOV axis from the begin-time pose, but before the first source `CaptureActivity.guidance()` derives the orientation gate from the live pose. A user can begin in landscape, rotate to portrait before the first accepted shutter, and commit portrait-quaternion sources under a landscape target plan. Once committed, the first source pose controls the roll gate, but the target plan stays frozen. The reverse transition is also allowed. The source raster/FOV/quaternion passed to stitching remain internally consistent; it is the target lattice that can describe a different orientation than the actual saved source frusta.

A dedicated integration probe quantified the mismatch for 70×55° raw source FOVs. With a landscape plan and portrait source frusta (raw axes rotated 90°), the 1° full-sphere sample finds 852 uncovered rays out of 64,800 for start pitch ±30°, despite a 3.5° frustum-edge margin. The same crossed setup has no sampled holes at pitch 0; the opposite portrait-plan→landscape-source direction remains covered because the portrait plan is denser. Matching landscape and portrait plans have zero uncovered samples at all tested pitches. This proves a concrete coverage defect in the transition path, but its measured size alone does not explain the upload’s roughly 11% near-black pixels.

The supplied panorama cannot establish which quaternions or source FOV values produced its black wedges. It is a 2048×1024 rendered JPEG with no EXIF or XMP; no `session.json`, `orientations.txt`, or source JPEGs accompany it. So there is no saved quaternion in this artifact to compare against its pixels. Image inspection confirms hard-edged black areas, but attributing those exact areas to a per-frame pose mismatch would exceed the evidence.

## Argument trace

1. `CameraCapture.open()` selects a still size, sets `jpegRotation=0`, and returns the still `pictureSize.width/height` plus `horizontalViewAngle/verticalViewAngle`. The preview display rotation is calculated separately. Thus saved dimensions and FOV are for the unrotated source JPEG raster.
2. `SensorPose.sample(sensorOrientation)` computes `rawCameraToWorld(deviceToEnu, sensorOrientation)`. This produces a proper rotation from raw JPEG axes into world coordinates; camera sensor orientation is incorporated here, not by rotating the JPEG.
3. `CaptureActivity.begin()` passes those raw `width`, `height`, `h/v FOV`, and initial raw-to-world pose to `CaptureStore.create()`.
4. For v2, `CaptureStore.create()` canonicalizes the **begin-time** pose and uses it to compute the target-only FOV pair. `guidanceFov(rawH, rawV, pose)` swaps H/V exactly when `abs(pose[3]) > abs(pose[4])`, i.e. raw camera X has greater world-up projection than raw Y. It also passes `pitch(pose)` to the full-sphere target planner. The original session `horizontal_fov_deg`/`vertical_fov_deg` remain raw-axis values.
5. Before any source is retained, `CaptureActivity.guidance()` sets `firstSourcePose=null`, so `orientationShift90()` classifies the **current live pose**. Once the first source is retained, it switches to that source's pose. There is no check that the first source's dominant raw axis matches the begin-time axis used for the target lattice. The store therefore can accept a portrait first source for a landscape-planned lattice (or vice versa).
6. At the shutter callback, `CaptureActivity.capture()` re-reads the pose and stores its quaternion only if the target remains valid. `CaptureStore.commitPhoto()` checks the JPEG dimensions against the selected source dimensions and persists that quaternion alongside the unchanged raw-axis FOV pair.
7. `stitch.rs` turns that quaternion into `camera_to_world`; its transpose projects world rays back to the raw camera frame, and applies `tan(horizontal_fov/2)` to raw X and `tan(vertical_fov/2)` to raw Y. There is no display-rotation or portrait swap in this source projection. This makes each source internally valid while allowing it to disagree with the earlier target plan.

For a fixed capture orientation, the contract is consistent: portrait target planning receives swapped world-axis FOVs while every saved source retains the raw-axis raster/FOV plus its raw-to-world pose. For sensor orientations 90° and 270°, the sensor-orientation transform flips the sign of the vertical raw axis but leaves the axis classification the same, so both produce the same H/V swap. The defect is that target planning uses the initial pose while pre-first-source orientation guidance can still select a different axis.

## Probe and verification

`geometry-probe.kt` directly compiled against the restored `CaptureGeometry.kt`. It checked exact portrait raw-axis basis vectors for sensor orientation 90° and 270°, their `55×70` target FOV, and all quarter-turn roll cases. The source FOV remains `70×55` in all cases. Output:

```text
portrait sensor=90 rawX.vertical=-1.0 rawY.vertical=6.123233995736766E-17 targetFov=55.0x70.0
portrait sensor=270 rawX.vertical=1.0 rawY.vertical=-1.8369701987210297E-16 targetFov=55.0x70.0
roll=0.0 targetFov=70.0x55.0 savedSourceFov=70.0x55.0
roll=90.0 targetFov=55.0x70.0 savedSourceFov=70.0x55.0
roll=180.0 targetFov=70.0x55.0 savedSourceFov=70.0x55.0
roll=270.0 targetFov=55.0x70.0 savedSourceFov=70.0x55.0
```

Both restored native regression tests passed:

- `targets::tests::coverage_planner_closes_portrait_and_landscape_frustum_gaps`
- `targets::tests::pitch_aware_coverage_closes_full_sphere_gaps_from_positive_and_negative_starts`

They sample the sphere against source-axis frusta and assert zero uncovered samples with a 3.5° margin; the pitched test checks ±30° starts in both landscape and portrait.

The temporary `engine/tests/axis_mismatch_probe.rs` passed and was then preserved as [axis_mismatch_probe.rs](axis_mismatch_probe.rs) here. It reproduces both crossed-axis directions and records 852 missing 1° samples for landscape-plan→portrait-source at ±30° start pitch; it also verifies matching plans remain at zero. This is a characterization probe of the existing behavior, not a permanent application test.

## Files and provenance

- Probe: [`geometry-probe.kt`](geometry-probe.kt)
- Transition/coverage probe: [axis_mismatch_probe.rs](axis_mismatch_probe.rs)
- Inspected upload: `upload/PhotoSphere_ad0e809a-5f18-41f7-aca5-651c61c0bf8d(1).jpg`; 2048×1024, no EXIF/XMP tags.
- Source snapshot: restored 0.6 blobs marked `SOURCE_READY_183` by root.
- No app-code edits were made.
