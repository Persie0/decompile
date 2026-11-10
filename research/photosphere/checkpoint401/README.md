# Photo Sphere checkpoint401 — source-original second 1↔2 matcher point rows and graph appends

## Previously proven original source boundary

Google Camera 8.8.225 ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

[Public Playground #42870915283](https://github.com/Persie0/Playground/actions/runs/42870915283) ran the second native 1↔2 candidate after successful original 0↔2 graph links: 47 original descriptor matches, 550 RANSAC trials, 551 source SVD calls, second original refit and native robust return W0=1. [Public Playground #42872309621](https://github.com/Persie0/Playground/actions/runs/42872309621) passed its corrected Rust differential.

## New original execution gate

Run `PHOTOSPHERE_EXTEND_SECOND_GRAPH=1 python3 research/photosphere/checkpoint395/native_third_original_postlink_tree_frontier.py` (original APK/ELF source must be available). This implies the second robust source mode and **retains the same native VM** across the first 0↔2 graph pair and the second 1↔2 candidate. Default checkpoint395, explicit descriptor checkpoint397 and robust checkpoint399 standalone stop boundaries remain unchanged.

After the verified second native robust return at `0x120918`, this mode allows original highlevel matcher point writer `0x122384` to execute for each 28-byte point row, observing C++ `+0x50` vector ownership and contents at `0x120ee0`; then original matcher success return at `0x11db8c`, including source pair image indices and opaque pair bytes. It observes **original** directed adjacency calls `0x11dba4 → 0x122dbc → 0x11dbb0` and `0x11dbb0 → 0x122dbc → 0x11dbb8` and verifies actual 8-byte owner vector append deltas on both sides, with unchanged prefixes and no host-created links. A failure to reach these paths, a mismatching row/graph vector, or an unaccepted native matcher fails closed.

The bounded research endpoint is **after** both source-original directed edge appends, at `0x11dbb8`. It does NOT execute subsequent native tree processing, pose/relative-pair constructor, loop closure optimizer or Ceres. This is evidence about topology for the *three-image controlled synthetic fixture*, not Android Bionic rand(), calibration, real capture, exposure, seams or panorama pixels.

## Validation

A single public Persie0/Playground workflow checks exact private source SHAs with read-only checkout, pins original APK/ELF digests, runs original three-image source with `PHOTOSPHERE_EXTEND_SECOND_GRAPH=1`, and runs one grouped `cargo test --locked --all-targets` Rust differential with `PHOTOSPHERE_401_NATIVE_JSON`. Original proprietary binary files are deleted before archiving. Use only `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`; no private GitHub Actions.

**Verified:** [Public Playground #42913866196](https://github.com/Persie0/Playground/actions/runs/42913866196) passed exact original APK/ELF verification, same-VM first 0↔2 links, second 1↔2 descriptor matching (**47 source matches**), native 550-trial RANSAC with **551 original SVD calls**, refit/W0=1, **35 original 28-byte highlevel point rows**, second original highlevel W0=1, and two source-original `0x122dbc` directed adjacency appends at `0x11dba4`/`0x11dbb0` with final `0x11dbb8` return. Both observed owners' native 8-byte adjacency vectors grew **1→2** while preserving their original elements. All grouped Rust differential/regression suites passed, and the original binaries were deleted before artifact upload. These facts establish this pair's two source-directed link appends; they do **not** yet prove a global triangle/pose optimizer, general graph closure, native Android Bionic PRNG, Ceres or pixels.
