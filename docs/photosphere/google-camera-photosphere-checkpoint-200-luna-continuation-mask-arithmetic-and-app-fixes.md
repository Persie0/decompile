# Checkpoint 200: Luna continuation, cue geometry, and native blend ownership

**Target:** Google Camera 8.8.225.510547499.09 Photo Sphere and its pinned LightCycle implementation. This checkpoint records the continuation after checkpoints 197–199 and the app ports merged during this pass.

## Scope and source state

The prior continuation ran twelve focused Luna investigations in two waves of six. This pass added parallel reviews of the native blend join, capture latency, target geometry/orientation, exposure/color behavior, gallery completion, camera UI, and the app PRs. Findings were checked against the current PhotosphereCleanroom source and the existing decompile checkpoints.

The app repository `Persie0/PhotosphereCleanroom` now has both reviewed changes on `main`:

- [PR #4: signed mask feather arithmetic primitive](https://github.com/Persie0/PhotosphereCleanroom/pull/4), merged as `c9ca824288f5a4b36304e744841e633ec42a6fde`.
- [PR #5: measure scan cue direction from the camera preview](https://github.com/Persie0/PhotosphereCleanroom/pull/5), merged as `222f37ea06593f37a59617c0927554060412ab66`.

The app changes remain deliberately small. PR #4 adds a tested arithmetic helper but does not change the production renderer. PR #5 corrects the direction deadzone for letterboxed previews and adds an instrumentation regression.

## Ports and validation

### Signed mask coefficient scaling

The recovered operation scales a signed `i16` coefficient by the occupancy of a binary 3×3 mask and divides by nine with truncation toward zero. The helper is isolated in `src/fixed_point.rs`; it preserves `i16::MIN` and leaves separate sentinel clearing to the caller.

Its regression exhaustively compares all 65,536 signed coefficients and occupancy counts 0 through 9 against the recovered multiply/shift/sign-correction expression, with explicit positive and negative fractional cases. The focused test and `cargo test --offline --all-targets` passed on the local source snapshot.

This is not yet a production blend port. Ownership of the final coefficient planes and their normalization remains unresolved below.

### Letterboxed preview cue

The corner badge and accessibility direction now measure the center deadzone against the displayed camera preview dimensions. Previously, an active target could visibly sit to the right or left within a narrow preview while still falling inside the larger overlay's 8% deadzone and being labeled “Center.” The selected marker and projection are unchanged.

The new Android instrumentation case uses a centered 200dp-wide preview inside a 400dp overlay and a 7° horizontal target. The expected projected displacement is about 17.6dp: outside the preview deadzone (16dp) but inside the old overlay deadzone (32dp).

The instrumentation test could not be run in this environment: the Gradle 8.9 distribution is not cached, and the wrapper could not reach `services.gradle.org`. PR #5 had no configured remote status checks. This limitation is retained rather than reported as a passing Android run.

Existing app UI work also remains present: fixed-height status text keeps preview bounds stable, the next-scan corner cue persists, and seam progress is displayed as a fraction/percentage. Existing instrumentation covers those paths.

## Target spacing, orientation, and cue accuracy

The app's capture gate follows the recovered native selection rule: select the nearest target across all target states, then require that target to be active and inside a strict cosine threshold. The overlay separately highlights the nearest active target so it can continue to show the next point.

This can create a visible cue/capture mismatch: a closer captured or inactive point may block capture while the overlay outlines a farther active point. A synthetic acceptance regression already reproduces the state. It does not prove that this caused the user's reported panorama gap. A real diagnosis still needs the affected session manifest, source JPEGs, accepted target IDs, saved shutter poses, camera/device, calibrated FOV, and a dot-overlay capture.

A concrete coverage defect exists in the legacy/default portrait path: passing raw JPEG FOV axes into the default lattice leaves sampled 1° sphere locations uncovered. The world-axis coverage planner, with portrait axes swapped and a 3.5° edge margin, covers those samples; it also extends narrow vertical-FOV plans through the poles. The current v2 capture path derives world-axis FOVs from the initial pose and uses the coverage planner. Therefore, the legacy defect does not establish a gap in current v2 captures. Preserve this distinction when comparing old sessions. The regression is in the app source at `src/targets.rs::coverage_planner_closes_portrait_and_landscape_frustum_gaps`; the plan/FOV wiring is in `CaptureGeometry.kt`, `CaptureStore.kt`, and `CaptureActivity.kt`.

The current capture pose and target logic show no justified change to shutter-time sampling. Native GCam samples the pose at the JPEG callback while the host samples at the shutter callback, but no measured pose error or session proves that moving the host sample later improves alignment.

## Exposure and brightness

The host app locks supported AE and AWB controls before its first accepted shutter and holds those locks for that Camera instance. The recovered stock GCam Photo Sphere path leaves these locks off. This is a plausible source of frame-to-frame brightness or color differences, but the code alone cannot determine which policy is more consistent for a given device: removing the locks may better match stock GCam and may also increase exposure variation if the scene changes.

The app preserves source JPEG bytes, uses JPEG quality 100 and rotation 0, and reads EXIF exposure time for the motion gate. GCam also uses the preceding JPEG's exposure time for motion rejection. GCam's image GammaAdjuster is a post-capture render stage; it is not a substitute for AE/AWB control.

No paired GCam/host source-photo set or capture trace is available here, and the previously referenced attachment path was unavailable. Do not change exposure locking on this evidence alone. The useful A/B fixture is a full pair of numbered source JPEGs with timestamps, dimensions, orientation and EXIF exposure time, ISO, white balance/color temperature, metering and flash, plus device/build details and the pose/target trace. Include steady-light and changing-light runs, and pause/reopen runs.

## Gallery completion and notification

The reviewed success path has no confirmed stuck-terminal race: progress polling is cancelled before terminal publication, same-capture late updates are rejected after completion/failure, foreground notification 42 is removed, and terminal result notification 43 is posted.

Two failure limits remain. The wake lock is acquired for 30 minutes without refresh, and gallery publication has no per-operation timeout; a long render, sleeping device, or stalled MediaStore provider can leave the service at the saving stage. The lifecycle test checks that the gallery stream opens and yields one byte, not that the entire JPEG decodes. Another capture flow exercises full decode, but that does not exercise the same lifecycle assertion. No safe code change was identified that proves it fixes the reported “saving in gallery” state. Record the time-to-stall, Android version, gallery provider and whether the published file is decodable to distinguish these cases.

## Latency

Capture handling serializes durable JPEG commit/fsync before native source registration, and the same live engine is transferred to the render service when available. The serial order, recovery path, undo and capture token behavior are covered by tests. Moving native registration or gallery work earlier could weaken these guarantees.

The potential “retain the engine after undo” optimization moves graph rebuild work earlier and does not clearly reduce total work. Existing cache numbers are host-runner results, not device timings; the app already selects its maximum-quality memory profile. No low-risk capture/stitch speed change is justified without on-device timing that separates alignment, seam work, blending, encode, and gallery publication.

## Native mask and pyramid join still open

The dataflow established by [checkpoint 195](google-camera-photosphere-checkpoint-195-native-planar-interleave.md), [checkpoint 197](../../research/photosphere/checkpoint197/google-camera-photosphere-checkpoint-197-region-overlap-and-parity-audit.md), and [checkpoint 199](google-camera-photosphere-checkpoint-199-orientation-sentinel-and-render-joins.md) traces `Blend` through parent `0x32114c`, mask preparation `0x32a6a4`, weighted/additive accumulation `0x323bc4` / `0x323f2c`, collapse `0x32169c), and interleave `0x321718`. The indexed RLE provider's mask callback is at provider `+0x28). The parent owns three candidate plane states at `this+0x50`, `this+0xd8`, and `this+0x160`.

The evidence does not prove that the decoded final stitch mask or sparse records feed any of those three collapse planes, nor does it establish final normalization. Collapse fixtures prove arithmetic on synthetic planes, not object ownership. Do not wire the isolated `coefficient * mask_sum / 9` operation or the recovered signed-`i16` Q7 source pyramid into the production RGB multiband renderer yet; doing so could scale the wrong plane or attenuate twice.

Next probe: trace pointer writes from `0x32a6a4) and provider `+0x28) through `0x323bc4` / `0x323f2c), then confirm which pointers enter `0x32b348` or `0x32cb18). A bounded harness should fill mask and plane inputs with distinct patterns and capture the three buffers at collapse entry.

## Parity status

The additional evidence narrows the remaining work but does not establish 1:1 behavior or image equality. Required next evidence is (1) a real capture session for the reported gaps/brightness, (2) a complete mask-to-collapse ownership trace plus end-to-end render comparisons, and (3) on-device timing and a reproducible gallery stall case. The isolated helper and UI cue fix are validated only to the scopes stated above.
