# Photo Sphere checkpoint403 — actual second-pair native postlink tree exit

## Previously verified original source

Google Camera 8.8.225 original ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. [Public Playground #42913866196](https://github.com/Persie0/Playground/actions/runs/42913866196) verified the same three-image VM's source-first 0↔2 match, native 550-trial/551-SVD second 1↔2 robust fit, 35 original 28-byte point rows and **both original reciprocal 1↔2 graph appends**.

## Checkpoint403 — actual native behavior, not predicted control flow

Use `PHOTOSPHERE_EXTEND_SECOND_POSTLINK=1` to imply the second descriptor, robust and graph modes and continue the original third-image VM after original directed-append return `0x11dbb8`. The original native candidate/tree path records original `estimator+0xe0` head / `+0xe8` root / `+0xf0` counter, component cache `+0xb0`, source candidate index and source branch PCs.

**Source discovery:** The original fixture **does not** call the anticipated relative-pair constructor at `0x11de34` (the actual `BL 0x316e24`; `0x11de1c` is preceding `movi d0` setup). The first source probe failed closed because it asserted that unobserved path. The [public diagnostic run #42919868942](https://github.com/Persie0/Playground/actions/runs/42919868942) captured native postlink PCs `0x11dc18 → 0x11dccc → 0x11dcd0 → 0x11dce4 → 0x11dcf0 → 0x11dd40 → 0x11dd58 → 0x11dd60 → 0x11dd64 → 0x11e014`, with native `w25=2`, `w21=2` at the candidate/terminal stages, native tree counter **3**, native component cache **[0,0,0]**, and no `0x11de1c`. The new checkpoint403 expectation therefore accepts ONLY an actual source-native return through `0x11e014` after the original guard and VM return sentinel, **not** an invented constructor call.

The source probe still fails closed if it sees a third matcher, any error, no natural return, missing source tree candidate/guard, or a forged graph/owner count. Default checkpoint395, standalone descriptor/robust/graph options and old results remain unchanged.

Checkpoint403 does **not** execute native `0x316e24` pair construction, a new relative-pose solver, Ceres, hardware photo exposure calibration, seam/pixel processing or the original Bionic RNG. The native tree exit is fixture-specific, not proof of general graph optimization behavior.

## Public validation

Run exactly the pinned new source and Rust receipts in **public Persie0/Playground** with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, pinned original APK/ELF SHA256 and a grouped Rust differential. Original proprietary binaries must be deleted before archiving. No private Actions. **Verified:** [Public Playground #42921008612](https://github.com/Persie0/Playground/actions/runs/42921008612) passed the original pinned ARM64 three-image source, the second 1↔2 native graph and tree-exit trace, and all 12 grouped Rust test suites. Observed **three distinct native C++ adjacency owners**, ten selected original postlink PCs, native tree counter **3**, verified original natural AddImage return via **0x11e014**, and **no relative-pair constructor call**. The original APK and ELF were deleted before archiving; no private GitHub Actions ran.
