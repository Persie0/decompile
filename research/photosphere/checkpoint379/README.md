# Photo Sphere checkpoint 379–381 — status0 live matcher rows → first nonempty setup, third original robust entry

The original GCam 8.8.225 ARM64 ELF is SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`; original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

Checkpoint376 established in one original VM that 25 full 28-byte point observations from real native descriptor matching, 550 original RANSAC trials (controlled random source) and native refit are appended by the actual original `0x122384` writer to the first estimator-owned 128-byte pair. Its original status **0**, 25 rows and zero 36-byte rows are preserved. The real original `0x31701c` predicate accepts that status0 record, and the original `0x128d84..0x128da8` nonempty 28-row branch executes unchanged on its source-owned bytes. Previous app-only [Playground run #42696045823](https://github.com/Persie0/Playground/actions/runs/42696045823) passed 640 Rust library tests and all integrations.

## New source-native path 1 — first point residual setup

Keep the same original source pair status0 and its true original 25 native match rows. After executing the original 28-byte nonempty branch, continue **only** through native `0x128da8` (initializes X25=0), `0x128dac` (X24=0), `0x128db0` (branch), original `0x128e38`, `0x128e3c`, and stop at `0x128e40` **BEFORE** original call `BL 0x129e80`. Observe that X28 points at the original 28-byte source row buffer, that X24/X25 start at zero, that all 700 bytes survive unmodified and that no original Ceres/model callback is executed.

This is a bounded ABI/setup trace, not execution of the original numerical residual helper, the full 28-row loop, registration/Ceres or image pixels.

## New source-native path 2 — third image original ray setup

Continue the retained original three-image AddImage VM beyond the original `0x1208a0` qualified-descriptor-matches branch. Run original native ray preprocessor `0x127bac`; observe the two original ray vectors on the native stack at `0x120914` and continue to **actual original robust-estimator entry `0x30f860`** (expected native saved return PC `0x120918`). STOP before executing the third 550-iteration RANSAC loop. The input image is an independent buffer with synthetic shifted-frame bytes, not a real capture.

## Rust app improvement

An isolated source-mapped `native_solver_residual_dispatch_status0_or_5` now supports both original *dynamically verified* statuses 0 and 5 for the common 28/36-byte residual fork, while preserving checkpoint351's older status5-only wrapper. Unsupported other statuses (including graph-marked 6 and status9's different branch) remain errors. No numerical residuals are invented. Test against native original 25-row source fixture, 28-/36-row priority, unmodified status0 pair, real point-setup PC sequence, third image source ray-assembly and robust-entry-only facts. Production `alignment.rs` and `stitch.rs` stay untouched.

## CI policy

All validations through one exact-SHA grouped **public Playground workflow**. Use `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN` to read-only checkout private app/research branches; do not trigger private repo GitHub Actions. Original proprietary APK/ELF SHA verified and removed before artifacts; only synthetic original byte/PC reports archived. Honest scope: normal full third AddImage/RANSAC, nonempty residual numerical helper, real lens/device calibration and image rendering parity remain unresolved.

## Original ARM64 verified source result

The corrected [public Playground run #42702876587](https://github.com/Persie0/Playground/actions/runs/42702876587) passed the exact original native source stage after separating the `0x128da8` stop hook from the subsequent first-point setup hook. No opcode or original pair status was patched.

**First point setup:** On the ACTUAL source matcher-owned 25-row, status0 pair (source first-row begin `0x7822e200`), the original ARM64 instructions visited exactly `0x128da8, 0x128dac, 0x128db0, 0x128e38, 0x128e3c, 0x128e40` and STOPPED before the BL at `0x128e40`. X28 pointed to the first original 28-byte row, X24/X25 were zero, and all 700 point bytes and original full-u32 status survived. The helper at `0x129e80` was identified in original [checkpoint20](../../../docs/photosphere/google-camera-photosphere-checkpoint-20-global-focal-loss-selection.md) as the loss factory that selects **Ceres HuberLoss(35)** for source option selector1; this run does **not** execute that loss factory or numerical Ceres.

**Third-image ray handoff:** The original third-frame 25 20-byte descriptor matches passed the min-7 gate and the original `0x127bac` preprocessor produced **two native 300-byte ray vectors** (25×12-byte projected ray triples). The original source reached `0x30f860` with real X0/X1 ray-vector-stack owners, X2 robust-config pointer, W3=1, and saved return PC `0x120918`. The robust-estimator BODY executed zero instructions/trials, so a third 550-trial RANSAC, refit, graph and pair output remain unproven. Third input is a new allocated buffer copying the synthetic second-frame pixels; not an Android camera capture.

Rust source-model testing follows in the same public run; the only production change is in isolated compatibility/verification code.
