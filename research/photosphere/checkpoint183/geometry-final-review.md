# Final planned-axis integration review

## Result

Reviewed the integrated caller and geometry policy read-only. The call path is consistent; I found no concrete regression in the v2 orientation gate, recovery/undo flow, display rotation, or next-target/corner guidance.

`CaptureActivity.guidance()` decodes `initial_quaternion_wxyz` from the v2 session snapshot to `plannedPose`, decodes the first retained source quaternion separately, and calls `orientationShift90(version, pose, firstSourcePose, legacyDisplayRotation, plannedPose)`. `CaptureGeometry.orientationShift90()` selects first source, then planned pose, then live pose. Version 1 still selects its required saved/display rotation and ignores the optional plan. The current file `CaptureGeometryTest.kt` contains 11 `@Test` methods.

## Frame and lifecycle checks

- `CaptureStore.create()` persists the canonical initial raw-camera-to-world quaternion that it used to choose the v2 target FOV axes. Store validation reconstructs that quaternion and recomputes the expected FOV pair, so the caller and layout use the same committed plan pose.
- `currentPose()` yaw-anchors a live raw-camera-to-world matrix. That anchoring is a world-Y rotation; it leaves the world-up row used by the axis classifier (`pose[3]` and `pose[4]`) unchanged. Stored first-source poses come from this same anchored current pose. Thus comparing first-source and planned axes uses the same relevant camera axes despite different yaw references.
- On resume/recovery, v2 metadata is required and validated before the Activity configures targets. The plan pose remains available even with zero retained photos. If photos exist, the retained first source wins; after undo removes the last source, the gate correctly returns to the persisted plan pose.
- The display rotation is passed only to the v1 policy. For v2 the target plan is based on the actual sensor-derived raw-camera pose; preview/display rotation remains separately applied by `ScreenGuidance.project()` when mapping a live target ray into preview pixels.
- The `orientation_shift_90` result is consumed by the native orientation gate. It does not rotate target rays or alter the nearest-target/selected-dot calculation. The overlay still transforms target directions with the live pose and uses the current preview display rotation for on-screen placement, including edge arrows and the next-scan hint. This is appropriate while the gate asks the user to return to the planned roll class.

No tests were rerun, per request. Existing test results were not independently revalidated in this review.
