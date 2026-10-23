# Checkpoint 204: deeper capture, tracking, and render joins

Date: 2026-10-23  
Target: Google Camera 8.8.225.510547499.09  
App checkout: Persie0/PhotosphereCleanroom, branch continuation/189, app commit 238f0123c289b3abf11ffd204482bcc9b42e717b

This follow-up records a second parallel Luna trace wave. It found no new production change that can safely claim closer pixel parity without native fixtures. Several recovered contracts are already implemented in engine189; the remaining differences below are explicit parity gaps.

## Preview tracking and target selection

The Java Camera1 preview callback passes low-resolution frame bytes, dimensions, and an allow-capture flag to native ProcessFrame. The converter is NV21-compatible YUV-to-RGB. ProcessFrame updates live tracking/preview state and target capture eligibility; it is not the full-resolution image alignment path.

Native TargetManagerCommon chooses the nearest target across all target states. “In range” requires a strict camera-forward dot threshold equivalent to 15 degrees. A hit additionally requires the nearest target to be ACTIVE and to pass Java’s adaptive hit threshold (2.75–3.50 degrees). ProcessFrame only requests a photo when capture is enabled, tracking is valid, the target hits, and neither motion-speed nor DeviceOrientationStatus rejects the pose.

engine189/src/targets.rs follows this all-state nearest and active-hit policy. Its active-only nearest point is a UI hint; it does not replace the native acceptance check. Keep those roles separate.

The host app’s off-screen edge arrow and persistent next-scan badge are clean-room guidance. The recovered source shows target dots and the in-range target, but does not establish a stock corner arrow or persistent next-point cue. Exact stock cue layout remains unknown.

## Camera acquisition and timing

The app’s Camera1 capture policy still uses JPEG rotation 0, AUTO focus when available (otherwise CONTINUOUS_PICTURE), and the existing autofocus retry behavior: autofocus when no prior success exists or pitch changed by more than 8 degrees, for up to three attempts. It validates guidance before takePicture and again in the shutter callback; only a passing shutter-time check allows the JPEG callback bytes to be accepted. The accepted shutter-time pose is stored with those bytes.

The first accepted shutter applies supported AE/AWB locks. The inspected stock Photo Sphere Camera1 path leaves these locks off, so this remains a deliberate quality deviation pending paired same-device JPEG/EXIF evidence. Removing the locks or reducing JPEG quality to claim speed would be unsupported.

Useful future handset instrumentation is monotonic duration for autofocus attempts, shutter-to-JPEG callback, durable commit substeps, incremental add, final alignment restore, stitch, encode and gallery publication, plus focus mode, lock support/application, selected sizes, reported FOV, JPEG rotation, and sensor sample age. Avoid logging image bytes or stable hardware identifiers. No physical-device latency result was obtained in this investigation.

## Pose and orientation sidecar

The recovered estimator propagates gyro as R <- Exp(-omega*dt) R and corrects attitude with gravity. Its Java renderer boundary converts the filtered matrix to floats, applies fixed X=90° rotation and then the display Z rotation, i.e. Rz(display) * Rx(90°) * R.

There are two pose snapshots in stock capture: AddImage queues the preview-time pose before the still is requested; the asynchronous JPEG callback later writes a pose to orientations.txt. That callback sidecar does not prove which pose controls live registration; native alignment later refines poses into StandardRosette. The engine189 app instead stores its shutter-revalidated pose with each committed JPEG.

The sidecar text format itself is close: nine selected matrix elements as float text, a sequential f32 sum, and a newline. GCam rewrites the sidecar after undo. engine189 regenerates it atomically from the durable capture manifest after updates/undo, which is safer for recovery but does not make the source pose timing identical. The local workspace has no matched original device JPEG + orientation sidecar + session.meta + rendered panorama bundle, so a direct matrix or frame change is not justified.

## Photometric matching

The native GammaAdjuster uses separate 320-pixel-wide thumbnails, not the 1600-pixel matching images or full-resolution aligned sources. It samples shared rays from 39 latitude rings (~1982 directions), uses nearest-pixel RGB reads and double luma 0.2989R + 0.5871G + 0.114B, and includes successful black samples. Per-pair sample counts must exceed five and both normalized means must reach 1/102 before logarithms.

The native solver builds ordered pair terms from sample count and log means, clamps resulting exponents to [1/1.75, 1.75], and applies a 256-entry trunc(pow(i/255, gamma)*255) LUT. engine189/src/photometric.rs already implements most recovered constants, sampling, matrix terms, precision and ordering. It adds a 1e-6 diagonal/RHS prior not established by native evidence; the native solver/pivot behavior is not yet pinned. Camera projection/calibration and some thumbnail fallback paths also differ. There is no native golden fixture for pair statistics, solved exponents, or final pixels, so do not remove the prior or alter sampling based only on synthetic Rust tests.

## Source pyramid and blender

Direct native work across checkpoints 186–189 recovered reducer/predictor and inverse/collapse arithmetic. Existing engine189 modules src/fixed_point.rs and src/source_pyramid.rs already hold bounded isolated implementations and tests; they remain outside the production RGB stitcher.

Recovered fixed-point paths include endpoint-aware 5-tap prediction, per-pass +8 then >>4 rounding, floor(n/2)+1 output dimensions, Q7 residual scaling, signed-16 inverse phases, and final signed-byte/base conversion. The generic Photo Sphere blender has separate signed-byte level-0 and signed-16 higher-level coefficients; it applies x*(r+k*x²)/(1+k*x²), with r clamped to [1,2.5] and k=.04 for byte data or 2.4414062e-6 for i16. Its 10-level setting is traced in the generic session path, while mode-specific contrast threshold/defaults remain configuration-dependent.

The production Rust compositor still uses RGB Gaussian/Laplacian images, float sampling, and float weight normalization. The recovered final native multi-image overlap/weight normalization is incomplete, so isolated exact kernels cannot establish final RGB parity. Keep these helper ports isolated until the full native plane/weight path has a differential fixture.

## JPEG and metadata export

The native output path holds full-resolution Y plus half-resolution U/V, fills U/V with 128 in fully empty regions, first attempts YUV420-to-JPEG, and materializes a full RGB mosaic only on fallback. The exact JPEG quantization, quality, color conversion, and fallback byte equivalence are not recovered. engine189 encodes a cropped RGB output via libjpeg-turbo or image::JpegEncoder with configured quality/subsampling; these are not proven equivalent.

The native session.meta writer appends nine values for version, path, virtual dimensions, crop dimensions/offset and yaw correction. The reader knows optional source count, but the traced writer does not emit it. Java conditionally emits GPano timestamps, count and heading when values are supplied. Exact EXIF tag values/source selection, time formatting, GPS selection, interior-rectangle producer and full session.meta lifecycle remain unknown because the post-render Java class and a matched output bundle are unavailable. Do not synthesize metadata or replace the output encoder without this evidence.

## Evidence state

- engine189 target selection, app sidecar serialization, isolated source pyramid/inverse helpers, and photometric path already have synthetic or native-kernel tests; these do not establish original-device output parity.
- Camera capture, pose, photometric, and output traces were read-only; no source files were changed in this wave.
- No handset capture, measured phone timing, stock target-arrow proof, native GammaAdjuster golden, or end-to-end blender/JPEG differential fixture was available.
- Complete 1:1 parity remains unverified.

Next useful artifacts are a same-device capture bundle with preview sensor samples, per-frame target IDs, shutter and callback poses, JPEGs, EXIF, orientations.txt and session.meta; native GammaAdjuster pair/matrix logs; native RGB/YUV seam-boundary planes; and measured handset stage timings.
