# Photo Sphere mapping index

**Checkpoint 241 (2026-10-31):** Original GCam ARM64 matcher-created detector `0x39f0d8` was dynamically executed and fixes the old constructor-only radius=-1 inference: **actual live detector radius=5, eigenvalue ratio limit=2, point target=3000**. The 64 original overlapping FAST tile crops (per-tile point cap=46), brightness-scaled thresholds, original 5×5 integer covariance/eigenvalue score and conditional radius3 / global radius5 reductions are now captured for square 96×72, noise 96×72 and odd-size noise 103×79. The GCam opt-in Rust path reconstructs **all 4088 original scored pre-NMS records and 297 exact native final scored keypoints (as multisets)**, and its actual first-level converter matches **nine ordered features and 576/576 original descriptor bytes**. Default/balanced profile unchanged. [Original dynamic report](../../research/photosphere/checkpoint241/native-fast-tile-score-selection.md) · [native original run #41220883918](https://github.com/Persie0/Playground/actions/runs/41220883918) · [public full Rust #41221247012](https://github.com/Persie0/Playground/actions/runs/41221247012): 430 passed, 1 ignored. Other levels, tie ordering and device panorama output remain unverified.

**Checkpoint 240 (2026-10-31):** Original ARM64 `0x3a2020` image selection traced dynamically: feature level L uses **`pyramid[L+2]`** for **both** its 3×3 Sobel gradient and 64-byte descriptor sampling, at integer coordinates `x>>2,y>>2`. The original 16 ordered orientation-selector vectors begin **(0,255)**, unlike the host's prior cosine table starting (255,0). The native probe preserved all 9 signed gradients, selected bins **14,13,8,6,14,1,10,11,14**, source dims 25×19 and original descriptors. Opt-in Rust now constructs all six native pyramid levels and uses these real selector vectors; the retained native test asserts **576/576 exact byte equality** and native orientation on nine source features. Balanced mode is unchanged, and original scoring/NMS, all three nonempty detector levels, calibration, seams and device output still need verification. [Research report](../../research/photosphere/checkpoint240/native-level-two-orientation.md) · [native original trace](https://github.com/Persie0/Playground/actions/runs/41217095345).

**Checkpoint 239 (2026-10-31):** First successful original pixel-backed ARM64 **native feature detector `0x39f0d8`** and **native feature converter `0x3a2020`**: five deterministic images yielded native detector counts 0/0/0/**4**/**138**, with all 142 scored 12-byte XY records archived. The converter retained **0** square features and **9** 64-byte noise feature records, with all nine 64-byte nested descriptors/directions captured. Native detector score/rank/NMS and oriented-patch bytes still diverge from Rust; no unsupported port claimed. [Reproducible research/fixtures](../../research/photosphere/checkpoint239/original-detector-and-descriptor.md) · [detector native run](https://github.com/Persie0/Playground/actions/runs/41215084577) · [converter native run](https://github.com/Persie0/Playground/actions/runs/41215755597).

**Checkpoint 238 (2026-10-31):** Original native feature-image builder `0x3a2e18` constructed all **six** image slots with five actual native `0x311740` downsamplings; **22 complete original level-image byte arrays** across four controlled runs match Rust's existing GCam-mode filter. Original `0x3a2560` with byte-backed sources calls the native detector only on **slots 0,1,2** (three iterations), with limit-setter sequence **3000 → 751 → 188**, correcting the former Rust third cap 189 only in opt-in GCam mode. Scheduling probes replace only the expensive native feature detector and `0x3a2020` converter with empty-result host stubs; no actual feature records or device parity claimed. [Research report](../../research/photosphere/checkpoint238/feature-multilevel-provenance.md) · [native full-level validation](https://github.com/Persie0/Playground/actions/runs/41211906636) · [native detector schedule](https://github.com/Persie0/Playground/actions/runs/41212924667).

**Checkpoint 237 (2026-10-31):** The pinned original ARM64 first feature-pyramid downsample routine `0x311740` now runs on byte-backed images and produces **14 complete native pixel outputs**. Twelve match the existing Rust binomial filter unchanged; 2×2 and 3×2 expose a native <=2-pixel-axis passthrough missing from the host. With a GCam-only short-axis fix all 14 native byte fixtures match Rust, and balanced mode is untouched. The native image allocation remains a host shim; full AddImage-to-feature matching is unresolved. [Original pixel-oracle report](../../research/photosphere/checkpoint237/feature-pyramid-pixel-oracle.md) · [14-case original execution](https://github.com/Persie0/Playground/actions/runs/41162067366).

**Checkpoint 236 (2026-10-31):** Original native `AddImage` now executes into the `0x3a2560` extractor, `0x3a2e18` image-pyramid preparation, and the `0x325770` original descriptor constructor. Four controlled calls establish a 56-byte image holder containing a 40-byte inline copy of the supplied descriptor, `[holder+8]=holder+16`, and the constructor's `[source+0x18] == 8` gate. The original image descriptor/providers and libm are synthetic/shimmed; there are no native pixel/feature output comparisons or production Rust changes. [Evidence/limits](../../research/photosphere/checkpoint236/extractor-image-owner.md) · [successful original-code run](https://github.com/Persie0/Playground/actions/runs/41159803699).

**Checkpoint 235 (2026-10-31):** Original ARM64 feature processor constructor `0x125998` is now joined to original `AlignmentEstimator::AddImage` and wrapper `0x126188`; four verified executions reach the original extractor entry `0x3a2560` with the real constructed parent, `w2=3` from parent `+0x134` and output vector at `+0x170`. The extractor itself was not entered, images/providers are synthetic and imported math is shimmed. [Evidence and limits](../../research/photosphere/checkpoint235/original-processor-extractor-handoff.md) · [public original-code run](https://github.com/Persie0/Playground/actions/runs/41156899101). No production port or real pixel/feature equality is claimed.

**Checkpoint 234 (2026-10-31):** Corrects the **host registration geometry** mismatch: the GCam-compatible Rust profile previously capped the long edge at 1600; original `AddImage` clone normalizes width to 1600 (3024×4032 → 1600×2133). The opt-in change now applies binary32 original-style target height to batch and incremental registration while retaining host decoding and ray math. [Research and limits](../../research/photosphere/checkpoint234/native-matcher-width.md); [app branch](https://github.com/Persie0/PhotosphereCleanroom/tree/parity/checkpoint234-native-matcher-width). No new original ARM execution or device pixel equality is claimed.
**Checkpoint 233 (2026-10-30):** Executed the original ARM64 oriented-patch processor parent and table constructor to recover 16×64 integer pixel-offset pairs (8×8 descriptor grid, radius 6); these differ significantly from the active Rust approximation. The exact native-generated fixture and reproducible probe are [archived here](../../research/photosphere/checkpoint233/oriented-patch-grid.md). Original `sincosf` used an injected host f32 substitute, so independent Android libm bit equality is open. App replacement/regression is in [PhotosphereCleanroom PR #79](https://github.com/Persie0/PhotosphereCleanroom/pull/79); real feature extraction and device pixel equality remain open.


**Checkpoint 230–231 (2026-10-30):** Original pinned ARM64 `AlignmentEstimator::AddImage` was executed through both post-rosette camera/feature provider count checks and its first-image registration bitset allocation (`0x11d8d8`), then (with a controlled synthetic image descriptor) up to the native feature-wrapper call `0x11d9c8 → 0x126188`. Four-case native probes passed. At the wrapper boundary `x0` is null in the synthetic estimator, identifying the missing feature processor at estimator `+0x08`. The wrapper/extractor were **not** executed in checkpoint231. [Count/bitset original evidence](../../research/photosphere/checkpoint230/post-rosette-invariants.md) and [feature call boundary](../../research/photosphere/checkpoint231/feature-entry-handoff.md). The test-only Rust bitset fixture passed **416 tests** in public Playground.


**Checkpoint 227 (2026-10-29):** Executed the **original native `AlignmentEstimator::AddImage` entry** through the camera clone and width-normalization branch (four cases, original camera vtable calls; only Android logging formatting bypassed). 3024×4032 portrait normalizes to 1600×2133. [Native execution evidence](../../research/photosphere/checkpoint227/original-addimage-prefix.md). The explicit Rust helper matched the original-entry corpus, and the [complete public Rust suite](../../research/photosphere/checkpoint227/validation.md) passed 413 tests (0 failures, 1 ignored). Feature extraction and original full-session/device parity remain open.


**Checkpoint 226 (2026-10-29):** The original camera constructor/clone/resize/pixel methods were executed in the statically recovered fresh-session order for six controlled decoded image sizes (59 camera states). The Rust null-correction lineage helper matches all retained native camera words/projections; [full Rust CI](../../research/photosphere/checkpoint226/validation.md) passed 412 tests. It is not selected without verified camera provenance. [Native evidence and remaining gaps](../../research/photosphere/checkpoint226/live-camera-lineage.md).


**Checkpoint 225 (2026-10-29):** Repaired two stale Android coverage/guidance instrumentation assertions without changing runtime behavior; the corrected combined app passed all 35 API35 emulator instrumentation tests, JVM/lint, APK/JNI builds and 16 KiB ELF alignment in [public Playground CI](https://github.com/Persie0/Playground/actions/runs/40812700397). [Reproduced failures and fix](../../research/photosphere/checkpoint225/android-instrumentation.md) · [Final verification](../../research/photosphere/checkpoint225/validation.md). Original physical-device image equality remains unverified.


**Checkpoint 224 (2026-10-29):** Executed original ARM64 complete RANSAC refit on five controlled ray sets and preserved 45 output float32 words; the app's native-SVD refit matched all 45 bits and is connected to production. [Source evidence, native oracle and limits](../../research/photosphere/checkpoint224/full-refit.md). The RNG stream and physical-device parity remain unresolved.


**Checkpoint 223 (2026-10-29):** Integrated the recovered original RANSAC two-index retry and 50-failure fallback behavior into the [app branch](https://github.com/Persie0/PhotosphereCleanroom/tree/parity/checkpoint223-native-ransac-sampler). [Detailed native evidence and RNG parity limits](../../research/photosphere/checkpoint223/native-ransac-sampler.md). Process-global Bionic RNG state, native refit and device output still differ or are unverified.


**Checkpoint 222 (2026-10-29):** The recovered finite-input f32 SVD and two-pair RANSAC rotation model is now connected to the [app parity branch](https://github.com/Persie0/PhotosphereCleanroom/tree/parity/native-two-pair-svd-model). [Native evidence, implementation scope and unresolved sampler/refit/camera/seam limits](../../research/photosphere/checkpoint222/native-two-pair-svd-integration.md). Full native estimator and device parity are not claimed.


[Checkpoint 210](google-camera-photosphere-checkpoint-210-mask-occupancy.md) adds base-unit-mask pyramids, Y world occupancy and the full private masked-color join. App main `5ed46544b231`; final 332 Rust checks pass, with 18 new original cases. No fresh Android run for private unselected helpers; camera/seam-derived warped patches, unit-mask provenance and physical equality remain open.

[Checkpoint 209](google-camera-photosphere-checkpoint-209-native-canvas-output.md) adds native canvas preparation and actual reduced-chroma output, plus the live compatibility JPEG even-extent crop rule. App main `98d2f25fc6c7`; final 327 Rust checks, 28 Android tests, both JNI/APKs and 16 KB alignment pass. Production warp/mask/occupancy joins and original-device equality remain open.

[Checkpoint208](google-camera-photosphere-checkpoint-208-native-pyramid-composition.md) adds composed native color owners and complete masked canvas accumulation into app mainccd877ab. The single final batch passes320 Rust checks, with15 original accumulation/collapse cases and8 color joins. Native production warp/mask/channel/output integration remains open; the live renderer has not switched.

[Checkpoint207](google-camera-photosphere-checkpoint-207-retained-flow-and-blend-owner.md) merges retained-source flow coordinates/gradients and native f32 sampling into app main3d7e6651. Final315 Rust checks and28 Android emulator tests pass; both JNI ABIs/APKs and16KB alignment pass in [run39982077784](https://github.com/Persie0/Playground/actions/runs/39982077784). Complete original accumulation/collapse calls correct the old owner offset and always-unit contrast-gain claims. Full renderer/device parity remains open.

[Latest verified0.8.0 APK](https://github.com/Persie0/PhotosphereCleanroom/releases/download/capture-start-pose-830a8efc077d/PhotoSphere-preview.apk), source830a8efc, full validation39763937685. Complete1:1 parity remains unverified.

Isolated pyramid sourcee6ae443a passed [full public validation39803603034](https://github.com/Persie0/Playground/actions/runs/39803603034):284/278/284Rust,58JVM/25Android. [Checkpoint189 evidence](../../research/photosphere/checkpoint189/validation.md) preserves the limits; no new APK release follows from these isolated helpers.

Target: Google Camera 8.8.225.510547499.09. Latest fresh native probes: checkpoints197–208. Checkpoint195's checked interleave helper is merged to app main and passed exact-source public validation; it remains isolated from production rendering. The checkpoint193–194 handoff remains indexed below; its raw probes were pruned before publication and its transcribed results still need fresh reproduction.

- [Checkpoint 221: native point-row reducer](google-camera-photosphere-checkpoint-221-point-row-reducer.md) — static bucket and heap mechanics, caller camera values and evidence limits.

- [Checkpoint 220: native patch-selection corrections](google-camera-photosphere-checkpoint-220-native-patch-selection.md) — static evidence for 30 latitude bins, previous-record-minimum descriptor selection and the separate 35-row cap; corrects checkpoint 19's accepted-match-cap interpretation.

- [Checkpoint 206: native seam defaults, flow basis, Undo focus and reduced work](google-camera-photosphere-checkpoint-206-native-flow-seams-autofocus.md)
- [Checkpoint 205: original gamma equations and restored capture ports](google-camera-photosphere-checkpoint-205-native-gamma-system.md)
- [Checkpoint 204: deeper capture, tracking, and render joins](google-camera-photosphere-checkpoint-204-deep-capture-render.md)
- [Checkpoint 203: GCam parity follow-up and verified app ports](google-camera-photosphere-checkpoint-203-gcam-parity-followup.md)
- [Checkpoint 202: pose producer, guidance, alignment, and gallery parity](google-camera-photosphere-checkpoint-202-pose-guidance-gallery.md)
- [Checkpoint 201: mask-to-plane dataflow and capture/app parity](google-camera-photosphere-checkpoint-201-mask-plane-join-and-app-parity.md)
- [Checkpoint 200: Luna continuation, cue geometry, and native blend ownership](google-camera-photosphere-checkpoint-200-luna-continuation-mask-arithmetic-and-app-fixes.md)
- [Checkpoint 199: orientation, image-adjustment, blend, and app parity joins](google-camera-photosphere-checkpoint-199-orientation-sentinel-and-render-joins.md)
- [Checkpoint 198: parallel capture, target, overlap, and port review](google-camera-photosphere-checkpoint-198-parallel-native-followup.md)
- [Checkpoint 197: region overlap, orientation, gamma LUT, and parity audit](../../research/photosphere/checkpoint197/google-camera-photosphere-checkpoint-197-region-overlap-and-parity-audit.md)

- [Checkpoint196: packed region-coordinate accessor at 0x32a474](google-camera-photosphere-checkpoint-196-packed-region-accessor.md)

- [Checkpoint195: native planar interleave and inclusive crop bounds](google-camera-photosphere-checkpoint-195-native-planar-interleave.md)

- [Checkpoint192: phase-aware pyramids, ordinary projection and corrected ROI work bounds](google-camera-photosphere-checkpoint-192-parallel-native-phase.md)

- [Checkpoints193–194: recovered accumulation and production camera-mapper findings](google-camera-photosphere-checkpoint-193-194-recovered-findings.md)

- [Checkpoint191: source-mask port, ordered boundaries and safe tiny-region domain](google-camera-photosphere-checkpoint-191-source-mask-port.md)

- [Checkpoint190: native chroma port, clamped mask regions and coordinate phases](google-camera-photosphere-checkpoint-190-chroma-mask-origins.md)

- [Checkpoint189: source pyramids, render cameras and blend ownership](google-camera-photosphere-checkpoint-189-pyramid-camera-blender.md)

- [Checkpoint188: whole source-pyramid execution and independent review](google-camera-photosphere-checkpoint-188-whole-source-builder.md)

- [Checkpoint187: live camera producers, native base predictor and policy validation](google-camera-photosphere-checkpoint-187-native-producers-and-policy.md)

- [Checkpoint186: coverage safeguard, cropped render workspace and deeper native joins](google-camera-photosphere-checkpoint-186-coverage-workspace-native.md)

- [Checkpoint185: verified0.7.1 APK, final parallel findings and evidence limits](google-camera-photosphere-checkpoint-185-verified-release-and-limits.md)

- [Checkpoint184: native source ownership, gamma brightness fix and complete validation](google-camera-photosphere-checkpoint-184-gamma-source-order.md)

- [Checkpoints182–183: capture gaps, metering, terminal notifications, native color and corrected FOV scope](google-camera-photosphere-checkpoint-182-183-capture-quality.md)

- [Android host and independent compatibility regressions](google-camera-photosphere-cleanroom-contract-checks-2026-10-20.md)
- [Checkpoint 167: covariance transport and Android orientation frames](google-camera-photosphere-checkpoint-167-covariance-frames.md)
- [Checkpoint 166: Java sensor, gyro timing and 3-DOF orientation filter](google-camera-photosphere-checkpoint-166-sensor-ekf.md)
- [Checkpoint 165: native-to-Java integer progress and terminal lifecycle](google-camera-photosphere-checkpoint-165-java-progress.md)
- [Checkpoint 164: consuming capture handoff and exact yaw multiplier](google-camera-photosphere-checkpoint-164-capture-handoff.md)
- [Checkpoint 163: typed post-render metadata writer](google-camera-photosphere-checkpoint-163-typed-metadata-writer.md)
- [Checkpoints 160–162: concrete manager, render queue and renderer](google-camera-photosphere-checkpoint-160-162-render-manager.md)
- [Consolidated implementation map](google-camera-photosphere-implementation.md)
- [Progress history](google-camera-photosphere-progress.md)
- [Java metadata, XMP and DEX corrections, checkpoints 155–159](google-camera-photosphere-checkpoint-155-159-java-metadata-xmp-dex.md)
- [Camera correction ownership, checkpoints 148–149](google-camera-photosphere-checkpoint-148-149-correction-clone.md)
- [Independent Rust implementation](https://github.com/Persie0/PhotosphereCleanroom)

The consolidated map and historical “completion summary” contain findings from different investigation dates. Newer checkpoint evidence supersedes older inferences where explicitly corrected. Neither static coverage nor successful Rust tests establishes complete Google Camera behavior or image equality.

Checkpoint 163 establishes the typed post-render writer chain through 0x119ff0. Remaining targets include optional metadata production, other lifecycle/error paths, runtime calibration, original-device fixtures and numerical comparisons for 1:1 parity.


## Parallel investigation (2026-10-21)

[Checkpoint 168: full evidence index and corrections](google-camera-photosphere-checkpoint-168-parallel-native-audit.md) links checkpoints 169–174 for gyro calibration, live pose, initial target geometry, GPano metadata, optical flow, and inverse pyramids. Earlier checkpoints are retained; the index identifies the statements superseded by new direct Java/native evidence. Research probes are preserved in `tools/photosphere/checkpoint168/`.


Checkpoints [175](google-camera-photosphere-checkpoint-175-gyro-residual-refinement.md)–[177](google-camera-photosphere-checkpoint-177-port-and-oracle-results.md) add resolved calibration/FOV ownership, independent review, executed native oracles, port outcomes and validation provenance.

### Ongoing investigation record

Record every further discovery in a Markdown checkpoint in this directory, update the implementation map and ledger, and preserve the source/build hashes, addresses, reproduction commands, tests, port status and remaining uncertainty. Keep corrected assumptions visible as superseded findings. Preserve research originals/probes here and independently written implementation in PhotosphereCleanroom; do not claim full 1:1 behavior from isolated kernels or synthetic tests.


[Checkpoint178: continued native oracles, pitched starts, producer audit and Android verification](google-camera-photosphere-checkpoint-178-continuation-audit.md) preserves the subsequent six-track investigation, full-plane signed/byte caller probes, frozen-gradient negative result, aligned-provider ancestry, corrected recovery fixtures and passing20-test packaged Android validation. Later implementation/performance work is appended with separate pins and evidence.

[Checkpoint179: guidance cache, persistent corner cue and full-plane port](google-camera-photosphere-checkpoint-179-guidance-corner-plane-port.md) records implementation64d80e23, complete local259/253/259 Rust checks, measured production-policy host handler timings, reviewed UI corrections and passing source-pinned Android validation (45 JVM/22 Android plus the complete camera flow).


[Checkpoint180: parallel native pipeline, target visibility and independent ports](google-camera-photosphere-checkpoint-180-native-pipeline-audit.md) preserves all subsequent Luna reports, oracle scripts, reviews, unresolved joins, source9a6c86e1 and source-pinned validation. Its APK verification result is tracked separately.


[Checkpoint181: corrected native joins and verified0.6 APK](google-camera-photosphere-checkpoint-181-final-native-joins-and-validation.md) records the additional six-track Luna investigation, corrected color/resampler attributions,146-case base residual, final265/259/265 Rust +47 JVM/23 Android/camera validation, APK digest and evidence ancestry.


Checkpoint192 Android closure: [Playground run39831708960](https://github.com/Persie0/Playground/actions/runs/39831708960) completed successfully at exact public CI commit `2bf6fa7e1d352240fdada62d5c85670da866809d`, pinning private source `968a83ab05975c462baaa7aa8f085933b7c9bb11`. Fresh same-run Rust counts are297/291/297 across17suites per mode;58JVM and25emulator tests pass. Both native ABIs and16KB ELF alignment pass. The packaged two-photo flow passes capture, process-death recovery, undo/recapture, foreground rendering, session reuse, measured stitch/seam progress, terminal notification cleanup, coverage/edge guidance, gallery publication and unchanged original source hashes. The36private CI evidence files (1,061,362bytes) are retained at `fb5efb5b8d20e7f47d40ca35bfdd3f4dca6aaa4e`; all127product blobs still equal the source pin. Public artifact count is0. Earlier “no run observed” entries describe their observation time and are superseded by this closure. The0.8.0/code9 user APK is unchanged; production native-pipeline integration and original-device image/capture/speed equality remain open.


Checkpoint197's verified double-precision gamma LUT correction merged to PhotosphereCleanroom main in PR #3 (`705cc91177e373f8cfbda3459a8d3b42a30f4a28`). Checkpoint199 joins the higher-level sentinel initializer to a mode-0 consumer and reconstructs the raw-matrix normalizer; descriptor-to-collapse mapping, Bionic f32 rounding, callback/fitted-pose equivalence, live camera-model selection, physical exposure comparison, and device performance remain open. See checkpoints197–199 for evidence and limits.


## 2026-10-23 — checkpoint 211: native patch preparation and controlled source worker

[Checkpoint 211](google-camera-photosphere-checkpoint-211-native-patch-worker.md) ports inclusive patch clipping, borrowed strided unit-mask views, RGB boundary-color extension, signed source/chroma footprints and world-coordinate output crops. Original 0x32114c now executes in one VM with only the concrete FastPixelMapper virtual call supplying declared RGB. Twenty-six fixture cases include seven sources in six whole compositions, comparing 70 built and 70 cumulative canvas-plane hashes, shared occupancy and six final RGB hashes. RGB extension copies whole all-nonzero triplets into mask-zero partial-black holes in row-major/FIFO left/right/up/down order; it is not mask multiplication. The half-origin phase adds a chroma row/column where required.

Final grouped Rust validation passes 335 checks across 17 targets. All 126 non-Markdown blobs outside docs match tested source d93a5033b8b38ac624ae97109700c98d7cf822fd. App [PR16](https://github.com/Persie0/PhotosphereCleanroom/pull/16) merges at 15a976558d359ee62ab584b11191540ecf0da319. The author reviewed the whole diff. Private-only helpers leave selected live rendering, Android/Kotlin and FFI unchanged, so no fresh Actions/Android run was needed; checkpoint 209/run 40010510000 remains explicitly reused evidence. All probes, fixtures, compact traces, descriptor-bit-depth correction, plan and final pins are retained in research/photosphere/checkpoint211. Actual camera projection, production seam/RLE-derived binary unit masks, live YUV selection, physical pixels/exposure/sensors/speed and exact encoding remain open. Native provider +0x28 callbacks 0x33262c/0x334f20 are the next mask-provenance targets. No new APK release or complete 1:1 claim follows.


## 2026-10-23 — checkpoint 212: provider unit masks and aligned bounds

[Checkpoint 212](google-camera-photosphere-checkpoint-212-provider-unit-mask.md) closes the dense/RLE-to-binary unit-mask bridge: both original providers fill nonzero run positions with byte 1, optionally crop to a padded bbox and round local left/top down to even without dilating occupancy. Empty cropped masks return zero 4x4 at source origin; the outer empty-item skip is separate. Provider initialization uses w2 padding and w3 low-bit crop mode; the outer helper enables cropping and passes processor +0x38, whose mapped Multiband implementation returns 1 << (max(N,3)-1). Rectangle/mask outputs pass onward as processor x4/x5.

Twenty-two original provider cases include six complete same-VM provider-to-worker chains, comparing 42 cumulative canvas-plane hashes, occupancy and six final RGB hashes. Rust directly materializes equivalent binary bytes from dense input, avoiding a host RLE round trip. One final grouped Rust batch passes 338 checks across 17 targets; all 128 non-Markdown product blobs match source 467b34fbfa9ffbb4b70264845587caabc927d998. App [PR17](https://github.com/Persie0/PhotosphereCleanroom/pull/17) merges at b60b879a7d6403aec2213a65084f4fb0c520b1f5. The author reviewed the whole diff. All findings, original probes, complete fixtures, compact option/caller traces, plan and exact pins are retained in research/photosphere/checkpoint212. No selected live renderer, Android/Kotlin or FFI call sites change; no fresh Actions/Android run was needed, and checkpoint 209/run 40010510000 evidence is explicitly reused. Actual camera projection, upstream seam labels/bounds, live YUV selection, physical image/exposure/sensor/timing and exact encoding remain open. No new APK or full 1:1 claim follows.


## Checkpoint 213: native live warp arithmetic and renderer handoff

[Checkpoint 213 findings](google-camera-photosphere-checkpoint-213-warp-renderer-handoff.md) retain the camera, direct mapper, FastPixelMapper, blend-driver, seam-bound and renderer-adapter investigations, including corrected state ownership. Original state+0x10 is blender and state+0x18 is DirectPixelMapper; mapper+8 is rosette and +0x10 output camera. Candidate Linear resize arithmetic already matches the merged app, so the stale-worktree draft is corrected without a new camera-model change.

Eight original FastPixelMapper executions record 1,357 sample-coordinate/RGB observations. NativeFast10 now uses the measured binary32 interpolation order and RGB sampler; twelve boundary fixtures differ from the former live binary64/FMA sampler. Seven wrapping-driver cases retain 33 worker calls, eight projected-bound cases and eleven coordinate pairs establish mask geometry/half-tie rounding, and 11 wrapping plus 13 level-distance cases retain mapper contracts. The checked strip/bounds helpers remain private until the real native source-camera/unit-mask adapter is established. Native BlendDistance(10)=512 is proven, but the full output-width rounding caller remains open.

One final grouped Rust run passes 346 checks across 17 targets. All 135 product blobs match tested source 1e2d2e9915e0b00163603a1dc752a3cbe83fc457, including merged app [PR18](https://github.com/Persie0/PhotosphereCleanroom/pull/18) at eb2f92fdbbfaae1d226839b26a03a9f02cb91b58. Public [Playground run 40043157773](https://github.com/Persie0/Playground/actions/runs/40043157773) passes both release JNI builds, APK/instrumentation, 16 KB alignment and 28/28 Android tests; private diagnostics/screenshots merge through app PR19. Author review is recorded; no separate reviewer was used. The local scalar sampler benchmark is 1.82x, with no phone or whole-stitch speed claim. All probes, fixtures, corrections, plan, review, performance trials, source proof and final pins are retained in research/photosphere/checkpoint213. Native camera/YUV selection, upstream seam identity, width-policy caller, physical-device/exposure/sensor/timing, complete UI and exact encoding remain unresolved. No full 1:1 claim follows.


## Checkpoint 214: capture repair, metering readback and native width caller

[Checkpoint 214 findings](google-camera-photosphere-checkpoint-214-capture-repair-width.md) inspect the newly supplied partial-room panorama and retain its hash/measurements without republishing photo bytes. The enclosed near-black ceiling patch is separate from outer uncaptured regions. The flattened JPEG has no EXIF/XMP or source session, so its exact brightness cause remains unverified.

The app now checks aligned source footprints on a bounded two-degree spherical grid and adds stable blue repair targets for compact gaps. Targets remain active in corner guidance, persist through recovery/undo, and are filtered against remaining nearby points. Camera1 now rechecks supported AE/AWB lock readback before every still, reasserts missing locks through a preview frame, and rejects failed parameter writes. These are explicit host safeguards, not a claim that the physical image has been reproduced.

The native output-width caller gap from checkpoint 213 is closed: eight complete original caller cases plus eleven static assertions connect both full and cropped consumers to processor+0x38. Ten levels uses 512, and partial horizontal crops bypass full-wrap alignment. The live pipeline now preserves valid widths accordingly. The exploratory nominal-layout probe also retains the limited 3.5-degree margin case without renumbering saved targets.

App [PR20](https://github.com/Persie0/PhotosphereCleanroom/pull/20) merges at a8293331434263fc12ce80cb34a62ea6bfc28b54, including private diagnostics PR21. All 139 product blobs match tested source 04836bb71f02a901f193cab53323c661a40e5f8b. Final grouped Rust validation passes 351 checks across 17 targets; six local JVM policy tests pass. Public [Playground run 40048442582](https://github.com/Persie0/Playground/actions/runs/40048442582) passes both release JNI ABIs, full JVM tests, lint, APK/instrumentation, 16 KB alignment and 29/29 Android tests. Author review, source/evidence pins, native probes/fixtures, image measurements, host-model experiment and limitations are retained in research/photosphere/checkpoint214. Actual camera/lens and native YUV integration, upstream seam identity, physical exposure/sensor/timing, full UI and encoding equivalence remain open. No full 1:1 claim follows.

## Checkpoint 215 — 2026-10-24

[Source warp, capture-gap interiors and six camera/render investigations](google-camera-photosphere-checkpoint-215-source-warp-coverage.md). App [PR22](https://github.com/Persie0/PhotosphereCleanroom/pull/22) merged as `307a7502956daca977699de12b2467dd7b63d692`; tested source `7de49499b8b3a50a19373c6c0757d48166471e84` remains identical across all 141 product blobs. Final validation: 357 Rust checks / 17 targets, 29 Android instrumentation tests, JVM tests/lint, both release JNI ABIs, APK builds and 16 KiB ELF alignment passed in [Playground run40054108458](https://github.com/Persie0/Playground/actions/runs/40054108458).

Repair selection now handles symmetric/annular uncovered regions through spherical grid clearance. A private bounded ROI-anchored serial warp checks complete original callback/RGB behavior, with 3 new clamp/zero-x cases and 671 sampler calls. Robust overlap longitude values are cached without changing brightness behavior. Six parallel Luna investigations retain source/output-camera constructor and virtual-dispatch probes, 64 controlled projection records / 228 valid scalar comparisons, 14 driver cases / 42 intercepted worker calls, exposure/capture audits, negative results and corrected source/comparison evidence. Imported host math, camera identity, upstream seams, complete bounded native-worker integration and physical-device dark-frame attribution remain explicitly unresolved. [All probes and provenance](../../research/photosphere/checkpoint215/README.md); [research PR25](https://github.com/Persie0/decompile/pull/25).


## Checkpoint 216 — 2026-10-24

[Actual serial warp and native color-worker composition](google-camera-photosphere-checkpoint-216-native-source-worker.md). App [PR24](https://github.com/Persie0/PhotosphereCleanroom/pull/24) merges as `661b28b55b4b48afde61ef07ccd88616150c4dd2`, including private diagnostics PR25. All 143 product blobs match tested source `c36220efb3bb6f522442b0cdab43df3910670d56`; the merged tree equals the verified feature tree. One grouped suite passes 359 Rust checks / 17 targets. [Playground run40095281009](https://github.com/Persie0/Playground/actions/runs/40095281009) passes 29/29 Android tests, JVM tests/lint, both release JNI ABIs, APK/instrumentation builds and 16 KiB ELF alignment.

The private adapter clips and warps sources into zeroed bounded patches, then shares the recovered color-pyramid/mask/occupancy/accumulation worker. The original actual serial mapper and complete worker now run together: nine cases / ten submissions / 552 point callbacks / 1,383 sampler calls / 100 cumulative plane snapshots / 13,890 final RGB bytes. Checkpoint215’s thread-runtime diagnosis is corrected: `(10,4,wrap,0)` requested ten mapping threads; original constructor fields and serial dispatch are proved with one thread and no synchronization replacements. Four separately retained thin-patch explorations complete natively but are not app pixel or allocation-boundary proofs; the checked 4x4 minimum remains narrower than those cases. Camera/session identity, seam provenance, thin wrap-edge support, complete canvas memory integration, live native-YUV selection and physical UI/exposure/timing/encoding parity remain open. Author review only; work was sequential. [All findings and proofs](../../research/photosphere/checkpoint216/README.md); [research PR26](https://github.com/Persie0/decompile/pull/26).


## Checkpoint 217 — 2026-10-24

[Narrow native pyramids, complete serial Blend composition and fresh camera lineage](google-camera-photosphere-checkpoint-217-native-blend-worker.md). App [PR26](https://github.com/Persie0/PhotosphereCleanroom/pull/26) merges as `024a74f8f86f7cee4973e63e84ecb2fa88816cab`, including private diagnostics PR27. All 145 product blobs match tested source `54e9bce6d14234665fc73dd14fae9c82dec4b1e6`; the merged tree equals the verified feature tree. The grouped Rust suite passes 362 distinct checks / 17 targets, with 326 final-format library checks not recounted as new tests. [Playground run40098236024](https://github.com/Persie0/Playground/actions/runs/40098236024) passes both release JNI ABIs, JVM tests/lint, APK builds, 16 KiB alignment and 29/29 Android tests.

The port follows native two-pixel post-warp no-op behavior, three-pixel RGB construction and two-sample predictor/reducer copy axes, and joins the recovered full Blend schedule to the bounded worker. Six narrow workers, ten reducer cases and eleven unsplit full-driver cases (twelve source submissions / 36 actual workers) match 13,056 new final RGB bytes, callback order, occupancy and 180 cumulative source-level plane snapshots. The raw driver corpus additionally retains 360 worker-level snapshots without claiming every one was asserted.

The true session constructor entry is 0x11a204; 0x11a214 was inside its prologue. The fresh native LinearCamera lineage is statically joined through two reconstructing clones into session+0x58. Three native clone-to-initializer handoffs are measured, with the initializer intercepted; complete clone pixels are not proved. The fixed-width BL scanner corrects an initial linear-disassembly failure at embedded data. Existing Rust value-copy semantics are not relabeled as native FOV reconstruction. Whole split-driver output, over-budget strip/global memory integration, actual calibration/later correction state, native-YUV live selection and physical UI/exposure/timing/encoding parity remain open. Work and author review were sequential. [All artifacts](../../research/photosphere/checkpoint217/README.md); [research PR27](https://github.com/Persie0/decompile/pull/27).


## Checkpoint 218 — 2026-10-24

[Complete no-correction camera reconstruction and bounded native overlap](google-camera-photosphere-checkpoint-218-camera-overlap.md). App [PR28](https://github.com/Persie0/PhotosphereCleanroom/pull/28) merges as `052a902ba154e34958c8cf554cf3f414ccd84a87`, including preliminary/final diagnostics PR29/PR30. All 147 product files equal final source `43d17ccddb93a8e6b3f06f49c708df1b34c242ab`; the merged tree equals the verified feature tree. Final grouped validation passes 366 Rust checks / 17 targets and [Playground run40103932978](https://github.com/Persie0/Playground/actions/runs/40103932978) passes both release JNI ABIs, JVM tests/lint, APK builds, 16 KiB alignment and 29 Android tests. Camera-only preliminary validation is retained separately and is not recounted as new checks.

The real native initializer now executes through clones, resizes and point methods: 11 cases, 43 states, 387 camera words, 258 validity results and 806 valid pixel scalars. Imported tanf remains controlled host math; tests inject its 31 recorded outputs. Native reconstruction is explicit and distinct from Rust value copying. Compatibility fixes follow reciprocal multiplication, width identity, zero-height shrink and float-center order; 50 recorded inverse pixel pairs differ from the old divide formula.

A late strip investigation finds nine original 5002x1000 dispatch rectangles rejected by the former cap. The bounded allowance becomes 5,032,768 pixels, preserving native strip boundaries/anchors and covering two overlap columns through height 16,384. RGB is bounded to 15,098,304 bytes and grid payload to 8,052,448 bytes (<8 MiB). This does not newly prove complete large-image split pixels or global memory. Factory/renderer selection, actual device calibration/corrections, seam provenance, native-YUV live integration and physical UI/exposure/timing/encoding parity remain open. Work and author review were sequential. [All evidence](../../research/photosphere/checkpoint218/README.md); [research PR28](https://github.com/Persie0/decompile/pull/28).


### Checkpoint 219 — preview frame capture cadence

Six parallel Luna reviews are retained in [`checkpoint219`](../../research/photosphere/checkpoint219/README.md). Automatic capture decisions move from the 50 ms UI timer to delivered Camera1 preview callbacks; cached UI guidance stays on the timer. Completion restores continuous callbacks after the one-shot metering callback, with generation guards and callback cleanup on release. The two-still/reopen emulator regression and grouped Android validation passed all 30 instrumentation tests, both JNI ABIs, JVM tests, lint and APK checks for source `d5851225e80ca5838e37887f1bf40d1c10900edc` (app PR31). This is not attribution of the reported room gap. Exposure policy remains unchanged pending original JPEG/EXIF evidence. Native camera/correction and seam provenance, live native YUV worker integration, full split/global memory and physical-device equality remain open.

Checkpoint219 app PR31/diagnostics PR32 are merged at `797e0683b1aa404abbbd415245ce0d0b354c5dac`; 148 product files match exact tested source. Original correction-hook predicate and opaque wrapper callsites are retained under `research/photosphere/checkpoint219/native-camera/`. Full parity remains open.
