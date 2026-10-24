# Camera audit for checkpoint 219

## Finding

The concrete next production parity step is to resolve and carry each source image's calibrated camera model through the real `SourceImage`/stitch pipeline. Checkpoint218's `NativeLinearCamera` is an isolated oracle-backed model, not the camera selected by production rendering. It is unsafe to hook it in as the production default yet: current import callers supply only horizontal/vertical FOV and orientation, while the native selection decision also depends on calibration and correction state that this path does not retain.

## Code evidence

- `engine218/src/native_linear_camera.rs` declares the state as a no-correction model. It stores radians, a `LinearCamera`, reciprocal focals and reconstructs by converting stored radians back to degrees. Its only module declaration is `mod native_linear_camera;` in `engine218/src/lib.rs`; grep finds no production use outside that module's tests. It is `pub(crate)` and does not appear in `SourceImage` or a public session type.
- The production input model in `engine218/src/types.rs` is `SourceImage { path, pose }`; `CapturePose` contains quaternion plus horizontal and vertical FOV only. It cannot represent calibrated fx/fy/cx/cy, lens subtype, or a correction object / correction-null provenance.
- `engine218/src/session_storage.rs::import_google_camera_session` takes two FOV scalars from its caller. `sources_from_orientation_records` converts orientation records and those scalars into `CapturePose`; this path does not extract or retain per-JPEG camera calibration.
- The production renderer `engine218/src/stitch.rs` prepares each photo from `source.pose.horizontal_fov_deg` and `vertical_fov_deg`, computes tangent half-FOVs, and maps through its own `ExactSourceMapper`. Thus the clone/reconstruction semantics in `NativeLinearCamera` are not exercised by a normal stitch request.
- The explicit calibrated camera projection API is separate: `LightCycleImage::{panorama_pixel_to_source,source_pixel_to_panorama}` accepts a caller-supplied `GoogleSourceCameraModel`. It validates mapping math for a selected model but does not select a model or feed the ordinary stitch pipeline.
- The checkpoint218 README and implementation plan explicitly say camera factory/renderer selection was unchanged and that actual FOV/later correction state remains open; the plan says not to select a new live camera/session model without caller provenance.

## Why the hookup is unsafe now

Selecting `NativeLinearCamera` unconditionally would assert both a calibrated FOV interpretation and null correction for every imported JPEG. Existing APIs only provide caller-estimated FOVs, and `session.meta` parsing preserves metadata records but does not establish a native camera subtype or correction-state contract. Even a precise no-correction constructor clone would therefore be attached to potentially wrong calibration and could bypass native rectification. The checkpoint proves constructor/clone/resize/point arithmetic for the null-correction branch, not the factory predicate that chooses that branch for real capture images.

## Recommended next slice

Recover and preserve the native camera selection provenance: identify the factory inputs/branch condition for linear versus corrected camera, establish where per-image calibration and correction data live in supported sessions, then add a typed camera model to imported `SourceImage` only when that information is present. Route exact mapping through it and keep the existing FOV path as an explicit fallback. Until that evidence exists, retain the tested no-correction primitive as a private parity component and do not switch production selection.
