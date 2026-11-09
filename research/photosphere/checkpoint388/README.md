# Photo Sphere checkpoint 388–390 — third real native 550-trial RANSAC and refit

Original `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` from GCam 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

## 388 — original third-image actual robust matching, through native return

Starting from merged checkpoint385's true same-VM original third-frame AddImage input, genuine native feature detector/descriptor matcher with 25 low-level match rows, original `0x127bac` conversion of those rows to two actual 25×12-byte ray arrays, and source-original first sample `(0,24)` SVD, **continue unchanged native ARM64 instructions** through:
- source candidate `0x3100c4`, sampled-pair gate `0x3101c4`, first full support score `0x31039c`, and per-trial `0x3103d8` loop counter;
- original `0x310418` postloop exit after 550 trials with 1,100 source `rand()` calls;
- source-original full-inlier refitter `0x30f588`, its actual native `0x31082c` SVD, and original 9×f32 rotation output;
- original native robust function return at **`0x120918`** with exact source return status.

Only the two `rand()` PLT draws per trial are explicitly supplied as a test-only deterministic stream `[0,24]×550` (the original process-global Bionic PRNG is not reproduced). No source RANSAC candidate/score/SVD/refit instructions are replaced by a host counterpart. The first 25 ray records come from the actual native matcher. The third image buffer is distinct but contains controlled synthetic bytes copied from frame #2; it is **not** a device image.

The experiment is bounded at the native robust return before the rest of third-frame highlevel matcher, graph mutations or full AddImage return. If the third-image original native matcher selects a different path, the oracle must report the failure transparently rather than patching ARM64 control flow or manufacturing a successful return.

## 389 — ELF source instruction pins

The independent `checkpoint389/scan_original_third_full_ransac_pcs.py` checksum-pins 14 source opcode positions covering sample indices, acceptance, scoring, postloop, full refit, SVD and native caller return, for the same exact original ELF. Static source disassembly is corroboration, not runtime proof.

## 390 — Rust source differential

The companion Rust `native_rotation_model_checkpoint390_test.rs` (isolated under the original 3×3 SVD module) consumes the source report and verifies 550 sequential trial indices and 1,100 explicitly controlled draws, native first pair score, native refit SVD execution and status, and exact 9-bit-pattern output equality between the original original full-inlier refit and the safe Rust refit for the original source covariance. The 25 native rays and descriptors are retained as **synthetic data** for future RANSAC full end-to-end Rust replay, not copied C++ pointers.

Original production `alignment.rs`, `stitch.rs`, Android capture and Ceres optimizer are unchanged. True device Bionic RNG seeding, complete original highlevel AddImage return, numeric Ceres optimization, real sensor camera metadata and rendered pixels remain unverified.

## CI

Use a **single public Playground workflow** with read-only, exact-SHA private repo checkouts, token fallback `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, and one grouped source original + Rust library/integration validation. Check original APK and ELF hashes and delete proprietary binaries before uploading only synthetic native numerical observations. No private-repository GitHub Actions.
