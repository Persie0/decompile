# Checkpoint 214 — capture holes, metering readback and output width

Target original ELF SHA256: 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1. App baseline eb2f92fdbbfaae1d226839b26a03a9f02cb91b58; research baseline 87bfd32142fc4d73e1603a2a293cf361a97f05e0.

## User image and confirmed code weaknesses

The supplied 2048x976 partial-room JPEG has an enclosed near-black ceiling component of approximately 17,759 pixels at x=920..1116,y=85..237, separate from the large outer uncaptured regions. Dark furniture/display pixels produce other near-black components and must not all be classified as missing capture. A sharp darker source footprint is also visible. The image has no EXIF/XMP, original source JPEGs or capture poses. It cannot establish whether that difference came from metering, white balance, parallax, calibration, gamma or blend behavior. No photograph bytes are republished; user-image-analysis.json retains its SHA256 and measurements.

The current guidance only marks target IDs as captured. It never checks the refined image footprints for an interior gap after alignment/focal refinement. CameraCapture also treats its first successful AE/AWB lock write as a permanent decision, bypassing later hardware readback. These are concrete code weaknesses relevant to the symptoms, rather than proof of the exact acquisition history of this flattened image.

## Host capture repairs

A bounded 180x90 spherical grid now projects rays through the accepted sources' refined quaternions, FOVs and shared principal point. It requires no JPEG decoding. Connected uncovered components wrap in longitude and meet at poles. Compact components with at least four cells and area at most one steradian produce stable grid-based repair IDs. Large uncaptured regions remain excluded, preserving partial scans. The detector is a practical two-degree approximation, not continuous coverage or physical lens proof.

The session JSON boundary exposes coverage_repairs. Guidance accepts at most 64 validated repair targets, includes their complete coordinates in its cache key and keeps uncaptured repair points active. The app filters candidates already served by remaining nearby targets, persists added points and shows them through the existing corner indicator. The caption tells the user to fill the missed patch. Existing target layouts and IDs do not change, so existing captures remain recoverable. Source history, undo and reopening retain repair-point identity.

Tests cover a real four-camera footprint ring with a missing center, then close it with a fifth image; a hole inside a half scan; the intentionally uncaptured hemisphere; a single remaining gap; longitude seam connectivity; stable IDs; finite/bounded inputs; guidance activation/cache validation; duplicate suggestions and capacity. A new Android test exercises saved repair points through source commit, recovery and undo. These are explicit host safeguards, not an asserted reconstruction of GCam's adaptive guidance.

## Metering consistency

The lock policy now consults AE/AWB support and current lock state before every still. It requests only missing supported locks. A changed lock is delivered through a preview callback before the still request, with pose/gate checks after that wait and at the actual shutter. Failed parameter writes reject the capture rather than silently exposing with automatic controls. Cancellation, preview-callback cleanup and watchdog behavior are retained.

Policy tests exercise lock state being lost after preview restart, one control being lost, a failed write leaving the next request retryable, and unsupported controls. This fixes reliance on a stale software decision; the actual device may still vary its processing, ignore a reported lock, change exposure after reopen or capture parallax. The original capture session/device remains necessary to isolate the uploaded dark frame. Existing native Gamma arithmetic is unchanged in this checkpoint.

## Native output-width caller resolved

Checkpoint 213 proved BlendDistance's return but deliberately left the caller open. The full output path is now located at 0x31d3dc: 0x31d770 loads state+0x10 (the blender), 0x31d780 dispatches +0x38 and 0x31d7c0/0x31d7c8 divide/multiply the requested width. It applies in the wrapping/full-horizontal-coverage branch. A nonfatal log reports width reduction; it is not an assertion rejecting nonmultiples.

The crop-aware caller 0x31df08 also dispatches processor+0x38 at 0x31e588, then divides/multiplies at 0x31e5a4/0x31e5c0. Its 0x31e55c and 0x31e57c gates require full horizontal extent and a wrapping camera. Partial horizontal crops bypass the blend-distance reduction. Eleven bounded instruction assertions retain both joins.

Eight executions of the complete full-output caller 0x31d3dc retain actual dimensions passed into the render sink, with controlled geometry/full-width predicate and render sink. The actual 0x320dec method executes. Results include ten-level 11,900 -> 11,776, 2,560 -> 2,560 and 2,700 -> 2,560; partial or nonwrapping 11,900 stays 11,900. Five-level 530 becomes 528; one/three-level 600 remains 600. Only nonfatal logging services are skipped. This establishes width arithmetic under declared accessor inputs, not a physical panorama or original seam-mask execution.

The live pipeline now uses the measured distance `1 << (max(levels,3)-1)` when the host seam coverage spans all longitudes. Partial horizontal crops keep their calculated width. The former host used 1<<levels unconditionally, losing valid output width and applying a full-wrap restriction to partial captures. Host seam geometry remains independently implemented; this does not establish full native camera/YUV equivalence.

## Validation and remaining scope

The final grouped Rust suite passes 351 checks across 17 targets; six focused JVM metering/repair policy tests pass locally. All 139 product blobs match source 04836bb71f02a901f193cab53323c661a40e5f8b. The first compile attempt lacked the copied new fixture; the path setup was corrected before the final complete run. Public Playground run 40048442582 validates both release JNI ABIs, full JVM/lint, APK/instrumentation and Android recovery/capture/service regressions. Its final result and merge pins are recorded with the source proof.

Actual native source-camera/lens subtype and correction, upstream seam identity, YUV renderer integration, physical camera/exposure/sensor/timing, complete UI and exact encoding remain open. The output-width caller gap is closed; the original uploaded capture has not been rerendered or physically reproduced.

## Final integration

App PR20 merged at a8293331434263fc12ce80cb34a62ea6bfc28b54, including private diagnostics PR21. Public Playground run 40048442582 passed all release/JVM/lint/APK/alignment checks and 29/29 Android tests. The merged product contains the exact 139 blobs of tested source 04836bb71f02a901f193cab53323c661a40e5f8b. The independent nominal planner experiment found 16 rays without the full 3.5-degree edge margin at FOV 90x60/start pitch 15; those counts are tolerance violations rather than absent pixel proof. The stable saved layout remains intact and actual-footprint repair guidance handles observed gaps.
