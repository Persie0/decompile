# Checkpoint 203: GCam parity follow-up and verified app ports

Date: 2026-10-23  
Target: Google Camera 8.8.225.510547499.09  
App checkout: Persie0/PhotosphereCleanroom, branch continuation/189, commit 238f0123c289b3abf11ffd204482bcc9b42e717b

This checkpoint records the new GCam traces and the narrow ports made in the app. It does not establish complete or 1:1 parity. The checked guidance/performance branch feat/guidance-progress-performance is already an ancestor of continuation/189.

## Ports completed

### Device reported field of view

The recovered DeviceManager policy selects 56.69° for the HTC m7 family, 53° for motorola ghost, uses the Camera1 reported angle through 160°, and substitutes 55° above 160°. The capture controller has a second input: a positive configured millidegree value overrides DeviceManager for reset/planning, while DeviceManager's value is separately passed to native source-camera initialization. The original configured value is not available in this app and is not sourced from its render profile.

The app now calls the recovered DeviceManager policy through capture_policy_json when creating a session. Manual app calibration still takes precedence. A derived vertical angle follows an adjusted horizontal angle; otherwise valid Camera1 horizontal and vertical values are retained. Camera1 validation now permits unusual finite reported values so the recovered fallback can handle them, while the selected session geometry is still range-checked.

Relevant app files: src/projection.rs, src/ffi.rs, android/app/src/main/java/at/persie0/photosphere/CameraCapture.kt, android/app/src/main/java/at/persie0/photosphere/CaptureActivity.kt.

The FFI policy test covers HTC, Motorola, a configured millidegree input, the >160° fallback, and the ordinary reported-angle path. The Android JNI test adds device-policy coverage. The app stores raw source H/V separately from its orientation-adjusted guidance H/V. It has no independently configurable controller-reset FOV; keep that lane separate if a corresponding app setting is introduced.

### Gallery progress

GalleryPublisher now reports gallery_check before reading the saved URI receipt or opening that URI through ContentResolver. RenderService maps it to a localized notification stage. This makes the notification identify the provider preflight work that could previously appear as generic saving.

This is progress visibility, not a remedy for a provider call that never returns. The resolver API is synchronous and the service cannot interrupt a blocked provider call. Completion remains tied to the MediaStore publication update.

## Capture, geometry, and speed findings

GCam preview processing and still alignment are separate paths. Camera1 preview callbacks feed ProcessFrame for visual tracking, preview rendering, target eligibility, and still-capture decisions. AddImage queues the expected still and pose; after the JPEG is written, AlignNextImage reads that still into AlignmentEstimator. Engine189 has no equivalent live visual tracker: it uses sensors and target geometry, then aligns committed JPEGs after the durable write using a shutter-revalidated pose. A port of preview RGB conversion alone would not supply GCam's tracking or capture decisions.

The start-pose target geometry and coordinate signs in engine189 match the recovered contracts at the inspected boundaries: ring truncation, center pitch, heading anchor, FOV-axis swap, and the +Z-forward target convention. The native-to-Rust Z reflection is handled at the projection boundary. A high-pitch roll-class safeguard is already present in engine189 v2: non-pole captures outside the saved plan axis are rejected, while explicit poles are exempt. This intentionally closes a coverage risk beyond the recovered native >40° pitch roll gate; it is not a stock GCam behavior port. No additional target-generator change is supported by this trace.

No capture or rendering speed change is supported by device measurements. Engine189 already reuses incremental alignment for accepted stills and avoids a second full alignment pass during a live-session render. Rust also already uses a 320px thumbnail path for photometric adjustment and a separately capped alignment image size. The next useful step is stage timing on a handset: autofocus, shutter-to-JPEG callback, durable commit substeps, incremental add, final alignment restore, stitch, encode, and gallery publication, correlated with source count, byte size, and stitch decode/cache counters. Do not infer phone speed from the existing host benchmarks.

## Stitch and seam parity

The Rust graph-cut cost model already matches the recovered formula-level structure: YCbCr pairwise differences, grayscale exposure unary, local maximum filters, the positive-edge floor, scaled capacities, and coverage-boundary anchoring. The native implementation uses IBFS; engine189 uses Dinic. Exact tie resolution is not verified, and native output fixtures for conversion precision and tied cuts are absent.

The native multiband mask path uses binary occupancy and, at selected boundary levels, applies truncation toward zero to signed 16-bit Laplacian coefficients multiplied by the 3x3 occupancy sum and divided by nine. Rust computes a floating-point occupancy fraction and blends floating-point coefficients. This is a meaningful numerical and architectural difference; adding an isolated integer helper would not make the current compositor equivalent. Do not replace the production blend path without a native RGB boundary fixture and a matching pyramid implementation.

## Orientation and exposure limits

The recovered Java pose producer copies a filtered 4x4 attitude and applies fixed Android Matrix rotations. The source still JPEG alignment pose is queued from the preview-time pose in GCam, while its JPEG callback sidecar is written later; engine189 revalidates pose at shutter time. No asymmetric golden matrix fixture paired with an original GCam output was found, so transpose or frame changes are not justified.

No paired GCam/app capture corpus with matching JPEG EXIF, orientation sidecars, and overlap luminance was available. Differences in exposure, darkness, or capture-point placement therefore cannot be attributed safely to the camera lock policy or FOV from source inspection alone. Compare alternating sessions on the same handset with preserved JPEGs, EXIF, and pose traces before changing exposure or orientation behavior.

## Output metadata limits

The recovered native session.meta writer appends nine geometry/path values, including yaw correction. It does not establish values for source count, first/last photo time, or pose heading; the Java post-render path emits optional GPano fields only when those values are available. The exact EXIF camera make/model, date formatting and source selection, GPS policy, and any alternate session.meta producer remain unproven because the relevant post-render Java class is not present in the local decompile. The app should not synthesize these fields without that policy.

## Validation and remaining parity work

- Full Rust test suite passed: 248 unit tests and 30 integration tests.
- The isolated GalleryPublisher Kotlin harness passed, including preflight-stage order, increasing byte progress, retry URI reuse, and payload identity.
- git diff --check passed before app commit.
- The Android Gradle Kotlin test compile could not run because Gradle 8.9 was not cached and network access was unavailable; angle-selection boundary cases still lack a runnable Android test in this checkout.
- No physical Android capture, GCam differential replay, or on-device timing was performed.

Next high-value evidence: a same-device GCam/engine189 replay containing preview sensor samples, target IDs, shutter-time poses, source JPEGs, EXIF, and saved orientation sidecars; a native-versus-Rust seam boundary fixture; and handset stage timings. Complete 1:1 parity remains unverified.
