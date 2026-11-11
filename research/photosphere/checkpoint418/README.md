# Photo Sphere checkpoint418 — original fourth image 1↔3 descriptor threshold

## Verified source foundation

[Original native checkpoint416 in public Playground #42952804229](https://github.com/Persie0/Playground/actions/runs/42952804229) showed four distinct source-owned pixel inputs, accepted native fourth pair [0,3], two source-original adjacency appends, then real ARM64 PCs `0x11dbb8 → 0x11dc18 → 0x11db88`. The source selected **W21=3, W25=1** as the next original matcher candidate. [Grouped Rust source differential checkpoint417 #42953557091](https://github.com/Persie0/Playground/actions/runs/42953557091) passed. Neither experiment entered the next matcher.

## Opt-in checkpoint418 source continuation

Set `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_SECOND_MATCH418=1`. This implies checkpoint416 and all preceding original native four-image execution stages. The same original ARM64 VM now *executes* the source 1↔3 high-level matcher `0x120600` and original low-level descriptor matcher `0x1263f0`, then reads back the original 20-byte match vector from its native stack at `0x1206e4`. It observes whichever original threshold PC is actually selected:

- `0x12070c` when the original matcher has fewer than seven raw matches;
- `0x1208a0` when the original matcher has at least seven raw matches and would enter RANSAC.

The observer stops **before any subsequent RANSAC**, additional 1↔3 point-row/graph creation, relative pose constructor, Ceres or image rendering. It does not modify original source descriptors, candidate selection, bitsets, image points, graph memory or branching. The first 0↔3 source RANSAC imported-rand stream remains test-controlled; Android Bionic process-global PRNG parity is *not* claimed.

This checkpoint is a research probe, not a production graph or renderer port. **Verified source outcome:** [Public Playground run #42954359532](https://github.com/Persie0/Playground/actions/runs/42954359532) passed exact private research SHA `719ff988a328b1b483f7461c59da7633a9942922` against the original pinned Google Camera APK and ELF. The original `1↔3` descriptor matcher generated **11 source-owned 20-byte raw match records**, visited native success threshold `0x1208a0`, and therefore qualified for original 550-trial RANSAC. The probe stops **before** this second robust estimator. The four source pixel buffers remained distinct; no second 1↔3 point rows, reciprocal links, relative-pose constructor, or Ceres were executed.

## Validation

The original GCam 8.8.225 ARM64 ELF must match SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, with the original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`. Run a single pinned public `Persie0/Playground` workflow with a read-only checkout via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Delete APK and ELF **before** artifacts are archived. Do not use private-repository Actions.

Once the source reports the real candidate's match count and native >=7 decision, separately validate a Rust source receipt before considering any production alignment algorithm change.
