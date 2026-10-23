# Planned-axis gate fix

`CaptureGeometry.orientationShift90()` now accepts an optional final `plannedRawToWorld` pose. For v2, the selected reference is first retained source pose, then the saved plan pose, then the existing live-pose fallback. V1 remains display-rotation based and ignores this argument. No FOV fields, target IDs, or source raster geometry changed.

The geometry regression now models landscape Begin followed by a portrait live pose: without the planned reference the policy selects portrait; with the planned landscape reference it keeps the landscape plan axis. It also confirms that a retained first-source pose takes precedence and that undoing the first source returns to the planned axis.

**CaptureActivity integration completed by root in source54a26a2f:** in v2, decode `initial_quaternion_wxyz` from `store.snapshot` with `CaptureGeometry.fromQuaternion(...)` and pass that matrix as the fifth argument to `orientationShift90(version, pose, firstSourcePose, legacyDisplayRotation, plannedPose)`. The snapshot already persists this canonical quaternion when the target lattice is created. For v1, pass no planned pose. [Independent review](geometry-final-review.md) checks coordinate-frame and recovery/undo consistency.

Verification: the TDD compile failed before the API change because the fifth argument did not exist; afterward `CaptureGeometryTest` passed **11/11** tests via local Kotlin/JUnit compilation. Files changed by this subtask: `CaptureGeometry.kt`, `CaptureGeometryTest.kt`, and this report.
