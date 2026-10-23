# Checkpoints 193–194: recovered native accumulation and camera-mapping findings

## Evidence status

This recovery note restores the conclusions and measured results recorded in the checkpoint 193–194 handoff. The investigations had been run against the pinned Google Camera 8.8.225.510547499.09 library, SHA-256 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1. The scratch files containing the original checkpoint probes and result JSON were pruned before they were committed. The values below are transcribed from the handoff, not independently rerun while writing this note. Do not treat this note as replacing the missing raw probe archive; restore or recreate those probes before using the results as a new parity gate.

The independently authored app port from checkpoint 193 is merged and has its own exact-source Android CI result: [Playground run 39840661482](https://github.com/Persie0/Playground/actions/runs/39840661482). That run is separate from the missing original-binary probe archive.

## Checkpoint 193 — native accumulation and camera setter rules

### Single-owner composition

The bounded owner sequence covered builder 0x3297ec → mask 0x32a6a4 → collapse, with normal and special collapse paths sharing the same owner. Twenty-four complete calls across twelve configurations and two modes returned. Active coefficients, base residuals, ordered boundary records, and active mask data were compared; three mask padding bytes were restored around execution. This is owner-shaped evidence, not the complete parent renderer join.

A separate two-owner sequence built and masked owners A and B, performed direct signed-add blocks, then collapsed A. The initial comparison had 80/84 checks because the probe used A's boundary-record pointer for B. After correcting the pointer and recapturing the cases, all 84 checks passed across six call sequences (three setups × two modes). The first 80/84 output and the pointer-typo attempt remain failed historical captures, not evidence for the corrected result. B's boundary records were stable before and after masking/merge but were not consumed by the observed merge call.

### Additive and weighted arithmetic

Seven distinct complete additive calls were sampled twice, for fourteen returned calls. The shapes included padded rows, signed origins, clipped/disjoint overlaps, zeros, and mixed signed extremes. The reported expected-hit totals were 324,260 for i16 and 324,440 for i8. Weighted arithmetic was not visited by these additive cases.

Weighted evidence contains 490 arithmetic blocks and 33 selected instruction assertions, in addition to 25 earlier assertions. Seven complete weighted calls were captured at scale 1.0, with 2,090 post-first-additive samples compared to the compiled helper. The observed mask-zero gate preserves the destination; a nonzero mask clears an old signed-short minimum before weighted accumulation; a zero incoming sample preserves the cleared value. The f32 operation order and scale selection remain bounded to the measured path. Other scales and full image ownership were not established.

A 512×512 synthetic-owner run stopped after 262,144 weighted visits. The earlier missing-constant explanation was withdrawn: the observed address was inside a level-node/descriptor path, and the cause of that synthetic owner-chain fault remains unresolved. It is not evidence that the original full-image caller fails.

### LinearCamera resize

Six exact-float fixtures covered odd dimensions, unequal aspect ratios, noncentral principal points, and a zero-height intermediate. The width setter preserves native rounding, including a rounded height of zero. Resize captures the normalized vertical-center value before changing width, scales both focal axes by width, then reconstructs cy from the new height; inverse focal is recomputed from the scaled focal.

These helpers are private in the app and have no production renderer caller. They do not establish the active output camera's FOV policy or justify a global FOV change.

### Other bounded observations

Three ordinary selected-loop sequences exposed two-column overlap chunks [0,4989], [4988,9979], [9978,11001], an odd-origin case, and a short final chunk. A pathological height-over-five-million case reached a zero-width crop and would repeat only if a stubbed helper returned; downstream consumers were skipped, so no full native hang was demonstrated.

Capture pose is gated before the still request. The shutter callback freezes the pose and JPEG arrival is handled later, but the native sidecar controller can read a later matrix. The complete original controller/helper chain was not available in this checkpoint, so no capture-timing change was justified.

## Checkpoint 194 — production source mapper witness

The investigation located the active production renderer's ExactSourceMapper in stitch.rs and executed the actual mapper through a temporary standard-library-only wrapper. The projection helper functions previously compared in isolation are not the active rendering path.

For a conditional 512×256 output-pixel witness at (280,112), source size 1600×1200, and a 55° horizontal FOV, the handoff reports:

| Mapping | Source coordinate |
|---|---:|
| Native ordinary-mode mapper, scalar 55° FOV | (1275.9955, 289.7083) |
| App mapper with 55° horizontal and 55° vertical FOV | (1275.6977, 367.3498) |
| App mapper with derived 42.653863° vertical FOV | (1275.6977, 289.9665) |

The native/app difference is conditional on those inputs. The reported causes are the native W/2 focal convention versus the app's (W−1)/2 span convention, and the native ordinary path's scalar FOV versus per-source horizontal/vertical FOV. The independent-axis explanation is an inference from this witness, not proof of the parameters used by the user's photographed scene.

The renderer's source manifest and decoded JPEG dimensions provide per-source camera inputs; the ordinary native path uses the reset scalar FOV. A finalizer prototype camera is cloned from index zero and can therefore differ in dimensions from later sources. The actual production mapper is per-source, so that finalizer detail alone does not justify changing its policy.

No app policy change was made: there was no captured user scene proving the mapper difference caused the reported gap. Frame D was only identity-reflected in the bounded investigation; arbitrary poses and correction callbacks remain outside the witness.

## Port and parity limits

Checkpoint 193's additive, weighted, and LinearCamera helpers remain isolated from production RGB/YUV construction. Full parent accumulation, normalization ownership, final RGB/YUV ownership, runtime calibration, and actual device image/capture/speed equality remain open. The checkpoint 194 mapper witness identifies a conditional numeric difference, not full panorama parity or a blanket camera-policy fix.

The following checkpoint 194 follow-ups were not completed after investigation workers reached their usage limit: whole-plane YCbCr-to-RGB ownership, the concrete node type/normalization behavior downstream of accessor 0x32a474, the complete parent 0x32114c object lifecycle, and the native seam/performance host audit. Checkpoint196 supersedes the earlier “normalizer node ABI” label: fresh evidence identifies 0x32a474 as an indexed packed-value accessor, not a pixel-normalization kernel. Continue these sequentially and preserve fresh probes/results before porting behavior.
