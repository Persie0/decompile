# Photo Sphere checkpoint 376–378 — natural matcher-owned 25 rows into native residual dispatch

Source original **GCam 8.8.225 ARM64** `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Main objective: eliminate the row replay from the solver probe

The prior original native checkpoint373 proved that second AddImage's real high-level descriptor matcher and original 550-trial/refit routine emitted 25 exact 28-byte point matches using the original `0x122384` writer. Original C++ destination receiver was the same pointer on every writer call, and checkpoint373 separately showed the original `estimator+0xf8` pair vector had one 128-byte record at postlink.

Checkpoint376 watches **every actual original `0x122384` return at `0x120ee0`** and verifies original C++ `pair+0x50` vector begin/end/capacity and cumulative content **against all native-generated 28-byte argument rows**. At the 25th original append, capture true source 128-byte receiver's exact status, pair endpoint IDs, vector header, raw 700 bytes and each f32 weight.

After normal second AddImage returns, inspect whether **that identical source receiver remains the first record in `estimator+0xf8`**, has status 5, contains all original 25 point rows and an empty 36-byte row vector. Only if these conditions actually hold, explicitly invoke just the original ARM64 status5 **nonempty 28-byte dispatch at `0x128d84..0x128da8`** in the *same VM* using the source-written row vector in place (no injection, copying, replay, row reconstruction or spoofed status). Save/restore the handful of touched host-emulator registers so original third AddImage can still run.

This is a **manually initiated bounded dispatch** from genuine native row storage, not natural automatic original registration, residual evaluation, or Ceres. Failure to meet eligibility is logged rather than patched.

## In parallel: third AddImage original descriptor matcher

Continue the retained three-image original source execution beyond the third high-level matcher entry `0x120600` and through native **`0x1263f0` descriptor matching**. Record original raw 20-byte match vector at `0x1206e4`, then observe original `0x12070c` below-threshold or `0x1208a0` at/above-threshold branch. Stop at this original branch PC BEFORE the third native 550-trial RANSAC. No original synthetic match counts are injected.

The third image is a separately allocated descriptor/buffer with bytes copied from the shifted second synthetic test frame; original camera pose, session owner setup and RNG remain test-controlled where documented. No full third AddImage return, native graph or pair constructor is implied.

## Rust app extension

The isolated `native_point_observation` model gains `append_owned_packed_point_observations`: validate all 28-byte original rows (finite coordinates/weights, nonnegative ordered image indices and correct pair endpoints) BEFORE copying them into Rust-owned storage. This prevents partial changes for invalid input without importing original opaque C++ pointers. Differential tests compare every original native-owned 28-byte row, capacity progression, and any source-executed solver branch trace against original source GCam, while exercising third image original descriptor matcher branch.

Production `alignment.rs`, `stitch.rs`, device output and seam code remain unchanged. The native row owner and UI/device pixel path are still separate from production.

## Verification

One public `Persie0/Playground` workflow checks out the exact research and app SHAs read-only with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, executes the original native VM once (after SHA-pinned ephemeral APK/ELF extraction), then the Rust source differential and all library/integration tests in one app job. Proprietary APK/ELF removed before artifact upload. No private repository GitHub Actions.
