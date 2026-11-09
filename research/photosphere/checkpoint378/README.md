# Photo Sphere checkpoints 378–380 — original first residual cost caller and third ray-preprocessor

Original source: GCam 8.8.225.510547499.09 ARM64 `liblightcycle.so`, SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

These probes reuse the **already verified checkpoint376** original two-image native matcher on synthetic pixel buffers, with 25 native-produced matches, 550 original RANSAC trials under an explicit test-only deterministic `rand()=[0,24]` stream, native full-inlier SVD/refit, and original `0x122384` C++ vector append of all 25 28-byte point observations on the authentic status0 pair.

## 378: original third frame → real ray-preprocessor

Checkpoint376 proved the third distinct, copy-valued pixel buffer reached original `0x1208a0` with 25 genuine raw descriptor matches but stopped there. This checkpoint **continues through the original native ray converter `0x127bac`** and ends precisely at original high-level matcher `0x120914`, before calling original rotation estimator `0x30f860`. The native ray-vector pointers and their actual byte content are observed on the unchanged original high-level matcher stack. No ray values are injected, and no third 550-trial RANSAC execution is claimed.

## 379: matcher-owned status0 → first original point-cost callsite

Use the **same original C++ 128-byte pair** with status0 and all 25 original matcher-generated rows already residing in the native-owned `pair+0x50` vector. Run the source `0x31701c` eligibility predicate, then the original nonempty source residual dispatch `0x128d84` and continue past the previous `0x128da8` entry to the **first original cost constructor call `0x128e40`**. Capture original row cursor and first 28-byte source payload before the call to `0x129e80`. Stop **before executing** that constructor, Ceres or source 28-point residual math. The bounded solver dispatch is manually invoked in the original VM; it is *not* the application's full natural registration path.

The independent `scan_original_cost_and_ray_caller.py` pins seven source ARM64 instructions and records all decoded opcodes in the two bounded windows.

## 380: ownership-safe Rust differential

The Rust-side `native_matcher_cost_boundary` helper consumes the same packed rows without native pointer reuse, validates full status0 eligibility and every row's finite coordinates/weight and image pair endpoints, then exposes the first-cost callsite, original first row, native loop iteration 0 and byte offset 0. It **does not implement or invoke Ceres**, and fails closed for status5, an empty point vector, any nonempty 36-byte vector or invalid row bytes.

A cross-check reads the independent original-native report, compares all 25 exact original row bytes, the source original first-cost callsite and the original third-ray sizes/hashes, and verifies static opcode pins. No changes are made to production `alignment.rs`, `stitch.rs` or Android camera capture.

## Remaining gaps

Source code of the cost-function constructor and 25-row numeric residual assembly; **third-frame RANSAC** and subsequent graph/pair status; natural source registration/Ceres success; live device Bionic rand/libm and sensor-lens metadata, seams and final panorama pixels.

All validation runs in one **public** `Persie0/Playground` workflow with exact-SHA read-only private repo checkouts and token fallback `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Proprietary APK/ELF remains ephemeral and is deleted before artifact upload. Reports include synthetic generated pixel/point bytes and numerical observations, never original ELF/APK content.
