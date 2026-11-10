# Photo Sphere checkpoint 395–396 — original third AddImage postlink candidate frontier

Original source: Google Camera 8.8.225 ARM64 `liblightcycle.so`, pinned SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## What was already source-executed

Checkpoints 388–394 in the **same native VM** established the third AddImage: genuine descriptor matcher and projected rays, **550 native RANSAC trials**, full-inlier SVD/refit, 25 native-created packed point observations, a status-0 image-0→image-2 pair, and **two real reciprocal `0x122dbc` graph-neighbor pointer appends**. Native graph owner A degree 0→1 and owner B degree 1→2. Each new 8-byte element is the opposite original C++ graph-owner address. The third image is a distinct buffer copying the second shifted synthetic scene. `rand()=[0,24]×550` is test-controlled and not native Android Bionic PRNG.

## 395 — execute original postlink source branch

Checkpoint393 stopped **at source `0x11dbb8`** immediately after the second neighbor append. This probe removes that stop, keeps original native ARM64 memory, registers and `TBZ` branches intact and records *actual source PCs*, image-index registers, graph/tree owner pointers, tree-root counter and component-cache words through the postlink native code.

The source experiment records the first reached bounded frontier:
- **`0x11db88`:** the *next* original high-level matcher selected by AddImage, including its actual candidate index and ABI register arguments, **before executing a second 550-trial matcher**;
- **`0x11de1c`:** original pair constructor callsite with the two *original-produced* 9×f32 pose matrices on the caller stack, **before executing `0x316e24`**;
- **natural native AddImage return:** reached without another bounded candidate/constructor call, if that is genuinely what the source does.

It explicitly records original dynamic-tree dereference `0x11dc84`, tree-candidate stage `0x11dccc`, and pair construction guard `0x11dd64` only **if the source actually reaches them**. No source branch is skipped or forced. Any genuine source error or unrecognized outcome is recorded and fails the frontier validator rather than claiming graph/pair parity.

This is a control-flow and source ABI boundary, not graph-pair selection reproduction, numerical Ceres, Bionic RNG, hardware camera calibration, seam or pixel-output parity. If the next candidate is selected, its match is **not** executed by this checkpoint.

## 396 — safe Rust source-trace model

New isolated `native_postlink_frontier.rs` accepts a bounded vector of original native source PCs, rejects unsupported control flow or a mismatched terminal frontier, and produces an owned trace of source tree dereference, candidate stage, guard and actual stopped frontier. No native C++ owner pointers are retained, no original tree storage is emulated, and no production `alignment.rs`, `stitch.rs`, Android capture or renderer changes are made.

Differential tests inspect the independent original native report, confirm earlier native RANSAC/point/reciprocal graph outcomes, check each original source PC/graph counter snapshot, and validate only the source-supported terminal callsite or natural return.

## Validation

Use one grouped GitHub Actions workflow **only in public `Persie0/Playground`**, with exact-SHA **read-only** private source/app checkouts and token fallback `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. SHA-check original APK and extracted ELF, and delete the proprietary binaries before numerical synthetic source artifacts. Run the entire Rust library and integration suites once from the same native oracle. Never run private repo Actions.

## Verified checkpoint395 outcome — third image chooses its second candidate

[Public Playground original ARM64 run #42736968489](https://github.com/Persie0/Playground/actions/runs/42736968489) passed with the actual GCam 8.8.225 ELF and original synthetic 3-frame VM. Following the already verified original image-0↔image-2 status0 match, 550-trial refit and **both real 0x122dbc reciprocal graph links**, unchanged native AddImage:

- visits the source postlink loop at **`0x11dc18`** with current image `w21=2`, previous candidate `w25=0` and native tree counter at `estimator+0xf0 = 3`;
- advances through its native image-selection gate and selects **candidate `w25=1` for current `w21=2`**;
- reaches the genuine high-level matcher **`BL 0x120600` at `0x11db88`** with `w28=1` and the original `x0..x7` arguments (including `x2=1`, `x4=2`), before the research stop.

The exact bounded PC trace after reciprocal links is **`[0x11dc18, 0x11db88]`**. Source postlink tree dereference `0x11dc84`, later candidate tree `0x11dccc`, pose-constructor `0x11de1c` and numerical Ceres are **not executed on this first postlink transition**. Original graph tree pointers at `+0xe0`/`+0xe8` were observed but not interpreted as a complete tree algorithm.

This directly proves the natural **original three-image matching order** of successful image **0↔2** followed by selected **1↔2** second high-level matcher; it does **not** prove the second matcher succeeds, adds another pair, or completes a triangle. Source pixels for image2 are deliberately copied from image1 and the original RNG draws are test controlled, so no live camera/frame diversity is claimed.

The initial research run used an overly narrow watcher range, missed the backwards `0x11db88` BL and inadvertently entered `0x120600`, where an unrelated one-match-only assertion halted the bounded test. That was an **instrumentation bug**. The corrected watcher records the original callsite before the BL, without patching the source branch or attempting the next 550 RANSAC cycle.
