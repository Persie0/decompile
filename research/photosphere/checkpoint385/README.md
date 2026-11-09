# Photo Sphere checkpoints 385–387 — original Ceres Huber evaluation and third-image first SVD

Original GCam 8.8.225 ARM64 `liblightcycle.so`, pinned SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## 385 — execute original Ceres HuberLoss::Evaluate, not just its constructor

Checkpoint382 established the original `0x129e80` GlobalFocalLength loss factory with source selector1 returns a genuine original Ceres HuberLoss object whose vtable is `0x3fe228`, with a binary64 delta of **35.0**.

This experiment reuses the SAME persistent original-ELF VM with source matcher-generated 25×28-byte status0 pair data and source original native loss allocation. It resolves the actual vtable method at `vtable + 0x10`, and calls the original ARM64 Evaluate method with the native C++ AArch64 ABI: **X0 = returned loss object, D0 = finite squared residual, X1 = pointer to caller-owned 3×f64 output**.

Run real binary code on squared residuals `0, 1, 1225, 4900, 122500`, crossing the 35² threshold. Retain all 15 original binary64 rho/first/second-derivative bit patterns and compare numerically to conventional HuberLoss formulas. Poison the result buffers so that merely visiting a PC cannot count as a valid native output. The independent original ELF relocation and opcode scan verifies `vtable+0x10` resolves through `R_AARCH64_RELATIVE`; no host-created Huber derivative values are written to original VM memory.

**Important limit:** This is bounded direct Ceres **loss evaluation**, not the Ceres Problem/solver or PointMatchResidual cost functor, and does not prove the full original native solver naturally calls this method with matcher-generated residuals. The squared test inputs are explicitly supplied.

## 386 — third original frame first candidate SVD return

Checkpoint382–383 proved three original input image owners, 25 low-level descriptor matches on synthetic image #2, 25 native projected point rays per image, and first original pair-index sampling `(0,24)` at `0x30fde8`, with a declared synthetic `rand()=[0,24]` stream. The third native original `0x30f860` body then stopped before evaluating its candidate.

This experiment continues that original ARM64 path **through the first actual original `0x31082c` 3×3 SVD**. It snapshots the native input covariance, output owner and return address at the original source call and captures the genuine 88-byte native result (21 binary32 factor words plus status) immediately after native return. It stops before candidate determinant, scoring, additional RANSAC trials or refit. If the native path does not reach or return from `0x31082c`, the run must fail rather than infer success.

No third 550-trial completion, real Bionic RNG seed, complete AddImage return, status updates, source Ceres optimizer or camera pixel parity is claimed.

## 387 — Rust differential

Existing `native_huber_loss::rho(s)` selects only source-supported HuberLoss(35) and uses value ownership rather than native pointers. An added Rust differential compares the original native Ceres Evaluate's **actual returned derivative bits** (strict exactness in the quadratic branch; small tolerance in the square-root branch) against the model, plus the original third first-pair SVD entry and complete output. The original SVD factor bytes are fixture data; do not claim bit-exact Rust-to-original SVD parity on this third input until separately compared.

## Validation

Run **one combined public `Persie0/Playground` workflow** with exact private repo read-only commit SHAs and `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Check original APK and ELF hashes. Delete proprietary binaries before uploading only synthetic native numeric/PC observations and Rust test logs. Do not run GitHub Actions in private repos.
