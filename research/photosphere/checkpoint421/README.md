# Photo Sphere checkpoint421 — original fourth image post-rejection selection

## Verified source foundation

[Public original native checkpoint419 #42957340433](https://github.com/Persie0/Playground/actions/runs/42957340433) completed the exact pinned Google Camera 8.8.225 ARM64 fourth image second candidate **[1,3]** with **11 raw descriptor matches**, **5000 original RANSAC trials**, **5000 source SVD calls**, **no refit**, and native **W0=0** at original `0x120918`. The first [0,3] candidate had earlier produced 11 source-owned point rows and reciprocal C++ adjacency. The RNG for native RANSAC is the explicitly test-controlled imported `rand()` sequence, not process-global Bionic parity.

## Checkpoint421 experiment

Run with `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_POSTREJECT421=1`. This opt-in mode implies checkpoint419, but continues original ARM64 execution after the failed second estimator return at `0x120918`. At the original high-level return `0x11db8c`, require W0=0, source candidate W25=1, and compare both unchanged C++ neighbor vectors against their *actual* source-owned snapshots after first [0,3] reciprocal graph appends.

Without changing the native program counter, graph, branch bits, candidate indices, or native C++ memory, trace the original next branch. Stop strictly before whichever boundary is naturally selected: third candidate matcher at `0x11db88` (callee `0x120600`, candidate index determined by original W25), actual relative-pair constructor `0x11de34`, or natural `AddImage` return through `0x11e014`.

This probes the **next decision**, not a verified third candidate, additional graph edge, solver, gamma matching, or stitched pixels. **Verified source-original result:** [public Playground #42960161155](https://github.com/Persie0/Playground/actions/runs/42960161155) passed the pinned original ARM64 execution after the controlled [1,3] robust failure. Original high-level return `0x11db8c` had W0=0 and both C++ adjacency owners from the accepted [0,3] pair remained byte-identical. The original postreject PCs were **`0x11db8c → 0x11dbb8 → 0x11dc18 → 0x11db88`**; the source selected **W21=3 current, W25=2 next candidate**, stopping strictly before native `0x120600` for [2,3]. No new 1↔3 edge, relative constructor, Ceres, or device pixel parity is claimed.

## Validation policy

One pinned public `Persie0/Playground` workflow must check the original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Read-only private checkout via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Delete APK and ELF before source-only JSON artifacts. Do not run Actions in private repositories.
