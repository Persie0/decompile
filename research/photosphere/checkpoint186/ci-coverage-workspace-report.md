# Photo Sphere 0.8.0 coverage and camera validation

Source: `830a8efc077dfc7ed763d0f8a7a93299b7466ffa`  
Workflow run: https://github.com/Persie0/Playground/actions/runs/39763937685

- Fresh Rust checks from this workflow run passed: 277 default, 271 portable, and 277 JNI-host tests. Each mode reported at least 17 successful test suites. No earlier run was reused. Raw wrapper logs are stored privately in `private-rust-logs/39763937685/`.
- Crop regressions check ordinary and longitude-wrapping coverage, pixels counted inside the output crop, tile-aligned crop workspace, and public partial-panorama GPano geometry. The two source-reducer regressions cover native-oracle agreement and atomic rejection of invalid layouts. Existing low-resolution seam-hole, source-pass progress, and per-source gamma regressions remain required.
- 58 JVM tests, 25 emulator instrumentation tests, Android lint, APK packaging, and both release JNI builds passed. Both Android ABIs passed the 16 KB ELF alignment check.
- The packaged Camera1 UI smoke test captured 2 camera sources, recovered after force-stop, undid and recaptured, rendered with the retained native session, displayed measured progress, cleaned up its terminal notification, and published a GPano JPEG with decoded dimensions [6293, 6330].
- Coverage orientation policy tests checked the recorded accepted-pose witnesses, rejection of a first-source quarter-turn against the immutable Begin plan, portrait/landscape roll classes, both twenty-degree boundaries, explicit polar exemptions, and unchanged v1/non-coverage policy. The renamed immutable-plan regression is `versionTwoOrientationOffsetStaysOwnedByTheImmutablePlanAfterFirstSource`. Existing first-shutter AE/AWB support/fallback policy tests remain required.
- UI assertions verified accessible edge guidance, persistent corner guidance, narrow RTL large-font rendering, stable camera-preview bounds, process-death recovery, and terminal notification removal. Source JPEG hashes remained unchanged.
- Diagnostics and raw Rust logs are retained only in the private source checkout. This workflow uploads no public artifacts.

The UI/emulator camera checks establish the packaged flow on the emulator; they do not establish physical-camera convergence or stock-device pixel parity.
