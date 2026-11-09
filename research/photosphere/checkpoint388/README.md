# Photo Sphere checkpoint 388–390 — third real native 550-trial RANSAC and conditional refit

Original `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` from GCam 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

## 388 — original third-image actual robust matching, through native return

Starting from merged checkpoint385's true same-VM original third-frame AddImage input, genuine native feature detector/descriptor matcher with 25 low-level match rows, original `0x127bac` conversion of those rows to two actual 25×12-byte ray arrays, and source-original first sample `(0,24)` SVD, **continue unchanged native ARM64 instructions** through:
- source candidate `0x3100c4`, sampled-pair gate `0x3101c4`, first full support score `0x31039c`, and per-trial `0x3103d8` loop counter;
- original `0x310418` postloop exit after 550 trials with 1,100 source `rand()` calls;
- inspect the **original source-selected refit gate**: native `0x30f588` with `0x31082c` full-inlier SVD and nine-f32 output *only when the original code enters that branch*, otherwise record the no-refit result;
- original native robust function return at **`0x120918`** with exact source return status.

Only the two `rand()` PLT draws per trial are explicitly supplied as a test-only deterministic stream `[0,24]×550` (the original process-global Bionic PRNG is not reproduced). No source RANSAC candidate/score/SVD/refit instructions are replaced by a host counterpart. The first 25 ray records come from the actual native matcher. The third image buffer is distinct but contains controlled synthetic bytes copied from frame #2; it is **not** a device image.

The experiment is bounded at the native robust return before the rest of third-frame highlevel matcher, graph mutations or full AddImage return. If the third-image original native matcher selects a different path, the oracle must report the failure transparently rather than patching ARM64 control flow or manufacturing a successful return.

## 389 — ELF source instruction pins

The independent `checkpoint389/scan_original_third_full_ransac_pcs.py` checksum-pins 14 source opcode positions covering sample indices, acceptance, scoring, postloop, full refit, SVD and native caller return, for the same exact original ELF. Static source disassembly is corroboration, not runtime proof.

## 390 — Rust source differential

The companion Rust `native_rotation_model_checkpoint390_test.rs` (isolated under the original 3×3 SVD module) consumes the source report and verifies 550 sequential trial indices and 1,100 explicitly controlled draws, native first pair score, the actual native acceptance/refit decision and original robust return. On a source-executed refit branch, the Rust model additionally compares all nine original binary32 rotation words. On a no-refit branch, it fails closed without manufacturing a covariance or successful calibration. The 25 native rays and descriptors are retained as **synthetic data** for future RANSAC full end-to-end Rust replay, not copied C++ pointers.

Original production `alignment.rs`, `stitch.rs`, Android capture and Ceres optimizer are unchanged. True device Bionic RNG seeding, complete original highlevel AddImage return, numeric Ceres optimization, real sensor camera metadata and rendered pixels remain unverified.

## CI

Use a **single public Playground workflow** with read-only, exact-SHA private repo checkouts, token fallback `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, and one grouped source original + Rust library/integration validation. Check original APK and ELF hashes and delete proprietary binaries before uploading only synthetic native numerical observations. No private-repository GitHub Actions.

## Source-driven branch correction

[First public Playground original-native run #42713153698](https://github.com/Persie0/Playground/actions/runs/42713153698) **proved the 550 original third-image trials and 1,100 controlled native source `rand` calls reached the postloop**, but the validator's assumption that refit must unconditionally occur was false for the controlled third input. This failure does **not** demonstrate an incorrect RANSAC implementation; it demonstrates that the native acceptance gate must be observed separately. The corrected [public run #42714211565](https://github.com/Persie0/Playground/actions/runs/42714211565) preserves the source numeric oracle **before** testing that conditional gate and verifies the real original robust return. No source ARM64 code is patched to force refit and no synthetic success flag is inserted. The original native branch's result must be reported exactly as executed.
