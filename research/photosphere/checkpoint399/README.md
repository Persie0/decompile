# Photo Sphere checkpoint399 — second 1→2 original native robust-estimator return

Original Google Camera 8.8.225 ARM64 liblightcycle SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Previous verified checkpoint

[Public Playground 397–398](https://github.com/Persie0/Playground/actions/runs/42859600031) proved that the third image, after successful original 0→2 matching and reciprocal graph links, runs a **second original descriptor matcher** for 1→2. That original matcher generated **47 native 20-byte records** at `0x1206e4`. It stopped BEFORE the native raw-match threshold, ray projection or the second RANSAC.

## New opt-in original execution

Run `PHOTOSPHERE_EXTEND_SECOND_ROBUST=1 python3 research/photosphere/checkpoint395/native_third_original_postlink_tree_frontier.py`.

This new mode first executes all previously verified 0→2 source functions, including 550 native first-pair RANSAC trials, full source refit, native matcher point rows and both `0x122dbc` directed graph links. It then retains the SAME original VM while executing the native second 1→2 descriptor return, its >=7 threshold at `0x1208a0`, original `0x127bac` projected ray vectors at `0x120914`, and original robust estimator `0x30f860`.

Within the second estimator, a **separate** test-only `rand()=[0,24]×550` input stream is supplied through the existing imported PLT ABI; the native ARM64 sampler, SVD, scoring, inlier selection and refit are not replaced or branched around. The code observes source first sampled pair at `0x30fde8`, original `0x31082c` SVD calls, original trial index counter at `0x3103d8`, original post-loop `0x310418`, any native refit at `0x30f588`, and the **actual original return status W0** at `0x120918`. The native return can be 0 or 1; no successful second pair is presumed.

Only after reaching original `0x120918` with exactly **550 source native trials** and **1100 test-controlled imported rand calls** does this research mode stop before the second highlevel match's point-row writer `0x122384`, return `0x11db8c`, any additional graph edge, triangle or Ceres. If an earlier source error or different path occurs, the experiment fails closed rather than claiming unsupported parity.

Default checkpoint395 behavior and `PHOTOSPHERE_EXTEND_SECOND_MATCHER=1` checkpoint397 behavior are unchanged. The separate counters ensure second native RANSAC cannot silently reuse first result evidence. This is a source-original control-path experiment, **not** native Android Bionic PRNG, camera calibration, Ceres, seam, or output-pixel parity.

## Validation

Run once through the public Persie0/Playground repository with exact-SHA read-only private checkouts, `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, exact original APK/ELF SHA256 verification, and one Rust all-targets differential using `PHOTOSPHERE_399_NATIVE_JSON`. Delete proprietary APK/ELF before archiving source-only numeric receipts. **Original ARM64 source verified:** Public [Playground run #42870915283](https://github.com/Persie0/Playground/actions/runs/42870915283) completed the pinned original VM's second 1→2 RANSAC: 47 descriptor matches, two native 47-ray vectors, **550 original trials, 551 original SVD calls, full native refit, and original robust return W0=1**. The source research stage passed, but the first grouped Rust differential failed on a test-only misspelled JSON property (`native_original_both_reciprocal_links_earlier` instead of `original_native_both_reciprocal_links_earlier`); the corrected Rust test was subsequently verified with all grouped targets in [public Playground #42872309621](https://github.com/Persie0/Playground/actions/runs/42872309621) against the archived original source oracle, without rerunning proprietary native execution. **Second high-level match point rows and the second adjacency link remain unexecuted and unproven.**
