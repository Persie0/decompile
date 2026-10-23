# Independent Android host and compatibility regressions, 2026-10-20

The original target remains Google Camera 8.8.225.510547499.09, version code 66251366. This note connects already mapped contracts to independently executable checks. It does not report a new original-device capture or claim native numerical equality.

## Target lookup: eligibility follows nearest selection
The consolidated map's TargetManagerCommon contract selects the maximum-dot target across the entire lattice, stores its nearest/in-range state, and tests whether that selected record is active. Its hit and in-range comparisons are strict dot > cos(threshold).

The inherited independent Rust manager instead searched only active targets and used inclusive angle comparisons. Differential contract tests demonstrated three failures before the correction:
- A captured target at 0 degrees must block a hit on an active target at 1 degree while the camera still faces 0 degrees.
- An inactive target at 90 degrees is still the in-range target when the camera faces it, but cannot trigger capture.
- Exactly 15 degrees is outside the strict native in-range predicate.

The corrected manager keeps nearest_active_target as a separate UI hint; it no longer lets that hint change native capture-hit eligibility. Test fixtures are mathematical layouts, not measured native phone outputs. Native float precision and tied traversal ordering still need independent comparisons.

## JPEG frame sampling
The original mapped renderer prefers a YUV420 JPEG writer before its RGB fallback (implementation map: Final mosaic encoding is YUV-first). The inherited Rust fast path used 4:4:4 for every profile.

The independent regression examines the actual JPEG SOF component sampling bytes, rather than asserting a configuration flag. It demonstrated 4:4:4 on the old compatibility profile. The new compatibility profile prefers 4:2:0 in fast-jpeg while balanced output preserves its old 4:4:4 choice. Portable builds retain the RGB fallback encoder.

Matching the JPEG frame header does not reproduce the native full-resolution luma/half-resolution chroma blend pipeline, quantization, compressed bytes or decoded pixels. The Rust RGB mosaic remains a known architectural difference.

## First Android capture host
The independent implementation now contains an Android Camera1 host over the Rust engine:
- raw rear-camera JPEG capture and explicit camera-to-world poses;
- reported or manually measured source FOV;
- active target guidance, movement rejection, autofocus, undo and session recovery;
- indexed original JPEGs and native-frame orientations.txt;
- incremental native registration, foreground rendering, session.meta and scoped gallery publication.

Its sensor provider uses Android earth-referenced rotation-vector fusion plus gyro speed. It does not reproduce the original eas EKF/bias calibration or native live preview tracker/rosette. Full Photo Sphere is the host's supported capture mode; horizontal/vertical/wide/fisheye/calibration still require their own mode/output-camera integration.

The host uses explicit durable-prefix persistence. That intentionally does not emulate the original orientation-write/JPEG-queue partial-failure behavior recorded in checkpoint 151. Concurrent stale session objects also need revision checks before any source JPEG or undo deletion is allowed.

## Evidence
- Nearest-target RED proof: https://github.com/Persie0/Playground/actions/runs/39500231860 (two passed, three failed on the inherited behavior).
- Native target correction and all default/portable/JNI suites: https://github.com/Persie0/Playground/actions/runs/39501573588.
- JPEG SOF RED proof and Android JVM/lint checks: https://github.com/Persie0/Playground/actions/runs/39502322642.
- Updated JPEG/target suites, Rust suites, arm64/x86_64 native release linking, APK build and 16 KB ELF alignment passed in https://github.com/Persie0/Playground/actions/runs/39502775603. That workflow failed before emulator tests because separate command shells discarded cd; do not count it as emulator evidence.

Source and current validation live in https://github.com/Persie0/PhotosphereCleanroom/pull/1. Private implementation code and APKs are not uploaded to public Actions artifacts.

## Remaining original-reference requirements
Retain a real stock session's actual indexed JPEGs, orientation sidecar, calibrated intrinsics/FOV, mode/device/rotation details, post-render metadata and final GPano JPEG. Per-stage thumbnails, features, masks and blend levels would allow numerical localization. Synthetic/emulator success alone does not close the remaining native solver, lens correction, sensor, preview, UI, timing or pixel-parity gaps.

## Final Android verification
[Playground 39504131894](https://github.com/Persie0/Playground/actions/runs/39504131894) passed the linked Android baseline: 9 JVM tests, lint, arm64/x86_64 builds, 16 KB alignment, APK generation and five native/persistence/gallery emulator tests. It reused the already passed Rust suites from 39502775603 at exactly unchanged native source.

[Playground 39505113288](https://github.com/Persie0/Playground/actions/runs/39505113288) demonstrated three behavioral failures on the baseline: stale save, stale undo and absent exposure handoff. Persisted revisions and per-directory serialization now reject stale file mutations; the host uses valid exposure read from the original saved JPEG EXIF and retains its unknown-exposure fallback otherwise. The SDK's saved decimal exposure precision is treated as input data, not as an exact 1/30 fixture.

[Playground 39508726628](https://github.com/Persie0/Playground/actions/runs/39508726628) passed 9 JVM and eight emulator tests and the packaged camera UI path: capture, force-stop recovery, undo/recapture, foreground rendering and gallery publication of a decodable 8192 x 4096 GPano 4:2:0 JPEG, with source hashes unchanged. These are emulator checks of the independent application, not stock GCam output comparisons.
