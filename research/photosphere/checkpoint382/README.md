# Photo Sphere checkpoint 382–384 — original loss factory and third-image first RANSAC pair

Original GCam 8.8.225.510547499.09 ARM64 `liblightcycle.so`, SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

## Motivation

Checkpoint379 already source-executed the **real matcher-owned** 25×28-byte point vector on original status0 estimator pair, original `0x31701c` predicate, 28-row branch and first `0x128e40` callsite. The *loss factory* `0x129e80`, which checkpoint20 statically identified as selecting `HuberLoss(35)` for options selector1, had not run. Separately the retained original third AddImage reached the original native `0x30f860` robust estimator entry after producing two native 25×12-byte ray arrays but intentionally stopped before the sampler.

## 382 — execute real Ceres loss factory (bounded independent ABI)

In the SAME synthetic original ARM64 VM as the matcher-owned 25 source rows, call original `0x129e80` with **explicitly test-supplied selector1**, which was independently observed at GlobalFocalLength options+0x20 in checkpoint20. Record the return pointer, native 32-byte object header, actual C++ vtable and binary64 parameter at native object+8. This is a **separate bounded factory call**, not an uninterrupted continuation of source `BL 0x128e40` and not execution of original Ceres numerical residuals. Unsupported source loss selections must not be guessed.

## 383 — third original native two-index sampler

Keep original third high-level descriptor matcher/ray preparation and actual robust entry `0x30f860`. Unlike checkpoint379, let native original RANSAC prologue and two-sample index selection execute unchanged, with an **explicit fresh synthetic `rand()=[0,24]` stream** after the prior second frame's 1100 controlled calls. Stop at original `0x30fde8` immediately after the original native pair-index selection. No native two-pair SVD, 550 third trials or refit is asserted. Native ray buffers originate from original third matcher, never from the test at the sampler ABI.

The independent `checkpoint383/scan_original_factory_sampler.py` disassembles original `0x129e80..0x12a080`, `0x30fd50..0x30fdf0` and pins the two source original callsites `0x128e40 → 0x129e80` and `0x120914 → 0x30f860`. It is static context, not proof of the native runs.

## 384 — Rust companion

An isolated Rust `native_huber_loss` value type recognizes *only* selector1 and implements the conventional Ceres Huber `rho(s),rho'(s),rho''(s)` for finite nonnegative squared residuals using **delta35**. This is a mathematical model, not source-execution of original Ceres loss evaluation or a production camera optimizer. Its differential test checks exact original-native returned object's double parameter against 35.0 bits and the original third 2-index sampler selection, while refusing to assert completed RANSAC or Ceres. Production `alignment.rs`/`stitch.rs` are unchanged.

## CI/scope

One consolidated public `Persie0/Playground` workflow checks out exact-SHA private source/app code read-only with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, validates the ephemeral proprietary original APK/ELF checksums and deletes binaries before uploading **only synthetic numerical observation reports**. Never run private GitHub Actions. Real camera metadata, Bionic RNG seed, full third RANSAC, original residual/Ceres evaluation and panorama seam/device pixel parity remain unverified.

## Verified original-native result

[Public Playground run #42705288202](https://github.com/Persie0/Playground/actions/runs/42705288202) **passed the original ARM64 source stage** with exact ELF/APK checksum pins, the independent source opcode scan and the same-VM native execution. The original `0x129e80` factory with explicitly test-selected option 1 returned a native allocated loss object with nonzero vtable and binary64 parameter exactly `35.0` (`0x4041800000000000`). This is a concrete native object measurement, not just a Ceres documentation inference.

The third source image's original `0x30f860` robust sampler executed its initial source-native pair-selection instructions using only two separately declared test `rand()` results `[0,24]`, and stopped at original `0x30fde8` with selected indices `(0,24)`. The third matcher-projected ray arrays remained source-created. No original third SVD, candidate scoring, all-550-trial loop or final refit was executed.

Source numeric logs contain only test-derived images/point rows, not proprietary APK or ELF bytes. Rust differential status is validated separately by the second job in that SAME public workflow.
