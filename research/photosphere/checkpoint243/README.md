# Checkpoint 243 — original three-level FAST keypoint oracles and 128×96 counterexample

Pinned Google Camera 8.8.225.510547499.09 ARM64 `liblightcycle.so` SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Executed source-backed oracles

The original extractor `0x3a2560` builds six native binomial images and calls the **unmodified native `0x39f0d8` FAST detector** on three levels. The original descriptor/ray converter `0x3a2020` is stubbed to isolate the three detector passes, not replaced in the app. Synthetic grayscale input and VM-provided memory imports are not genuine JPEG or device sources.

[Public Playground original ARM64 #41224493924](https://github.com/Persie0/Playground/actions/runs/41224493924) and [independent arena-extended repeat #41224626659](https://github.com/Persie0/Playground/actions/runs/41224626659) both succeeded; **their complete score/XY outputs match byte-for-byte**. JSON vectors retained in [native-three-level-oracle.json](native-three-level-oracle.json).

| Original synthetic input | Native L0 | Native L1 | Native L2 |
| --- | ---: | ---: | ---: |
| 96×72 squares | 4 | 4 | 4 |
| 96×72 deterministic noise | 138 | 31 | 3 |
| 128×96 deterministic noise | 233 | 55 | 6 |

These are detector candidates **before** the native descriptor converter, not final feature records or camera rays.

## Newly exposed 128×96 non-parity

Rust original-oracle regression in [PhotosphereCleanroom PR #88](https://github.com/Persie0/PhotosphereCleanroom/pull/88) failed in public [Playground #41224745405](https://github.com/Persie0/Playground/actions/runs/41224745405): Rust returned 234 scored L0 keypoints where native returned 233, with **23 excess and 22 missing** scored/coordinate records. The existing two 96×72 fixtures passed through this point.

An independent original `0x39f0d8` region-trace [Playground #41224928558](https://github.com/Persie0/Playground/actions/runs/41224928558) captured **1,563 native scored candidates before the final radius-5 pass and 233 after**, with **40 of 64 original tiles reduced locally**. It preserves each original tile crop and attempted thresholds and the full pre-/post-NMS scored vectors in [native-noise128-pre-post-regions.json](native-noise128-pre-post-regions.json), beyond the public CI artifact's retention window. A second [diagnostic #41225080114](https://github.com/Persie0/Playground/actions/runs/41225080114) emits candidate vectors into the public job log for extracting precise fixture comparisons.

Root cause: the native region retry decision has a **mixed gate**. For tile 3, FAST at threshold 20 returned 50 raw candidates, local suppression reduced them to 13 and original ARM64 then retried threshold 15. For tile 4, FAST at threshold 20 returned 48 raw candidates, the quality gate accepted 43 (no over-cap spatial reduction) and original ARM64 **stopped**. Thus the native retry test uses **raw FAST count if no local reduction was invoked**, but **post-suppression candidate count when the tile was over cap and reduced**. The old Rust path incorrectly stopped on the raw count in both branches; a first fix incorrectly used retained count in both branches. [Public RED candidate diagnostics #41225335329](https://github.com/Persie0/Playground/actions/runs/41225335329) and [#41225506364](https://github.com/Persie0/Playground/actions/runs/41225506364) isolate those conditions.

[PhotosphereCleanroom PR #88](https://github.com/Persie0/PhotosphereCleanroom/pull/88) now ports the mixed gate to GCam-only native tile extraction. [Public Rust validation #41225638059](https://github.com/Persie0/Playground/actions/runs/41225638059), exact production code `61da4740abf602e498728a46f50c3e76cf0dd114`, **passed both targeted regressions** comparing all original tile thresholds and scored keypoints, including every native level 0/1/2 score-coordinate multiset across the three synthetic inputs. The complete Rust suite also **passed 433 tests, zero failed, one ignored** in that same public run. The app PR was squash-merged as `7f0c973e6c4e9dabc9aff457acfa4da8500f052a` after confirming that only app documentation changed after the tested code revision. Equal-score native ordering, native converter level 1/2, camera/session parity, and physical-device panorama pixels remain outside the claims.

## VM boundaries

The 256×192 stress case originally exceeded the checkpoint188 host VM's 10 million instruction per-call limit. A resumable instruction loop fixed that budget limit, revealing a **mock allocator scratch arena** memory mapping limit on the larger case. The research probe now uses a bounded 128×96 case by default; an optional `--large` case remains for future expanded-memory testing. These failures are limitations of the testing harness, **not proven GCam camera/stitcher defects**.

All GitHub Actions execution used public `Persie0/Playground`, with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Neither private app nor private research repository ran Actions. Full physical-device and final-panorama 1:1 parity remain unverified.
