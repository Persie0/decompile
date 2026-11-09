# Photo Sphere checkpoints 373–375 — third AddImage matcher entry and point-row growth

Original Google Camera 8.8.225.510547499.09 ARM64 `liblightcycle.so`, SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## 373: original third AddImage after feature-wrapper return

Build on the proven checkpoint371 one-VM original process. Original native AddImage processes two independent synthetic image descriptors, runs 25 descriptor correspondences, 550 source RANSAC trials (controlled RNG), native refit, bidirectional adjacency, original postlink and acceptance logic; then accepts a **third independent allocation containing copies of the second synthetic image's pixels** into the original feature owner and both rosettes.

**New step:** Do not terminate at original third wrapper-return `0x11d9cc`. Allow unchanged AddImage instructions to proceed. Record image-index and candidate-index values at original overlap-gate callsites `0x11db38`, `0x11db4c`, `0x11db88`, and source `0x120600` *high-level matcher entry* if visited. Stop before invoking the 550-trial high-level third matcher itself. The native third branch and matcher arguments are observed, not supplied. Track any original skip-to-return behavior as a source limitation rather than overriding it.

**Additional source evidence:** Independently trace the original *second-image high-level matcher* calls to the 28-byte point-record writer `0x122384`, and the `0x120e94..0x120eb0` weight calculation. Capture caller LR and original record bytes if these PCs are actually reached. Zero calls must be reported as zero, not converted to proof of nonexistence. This is not an automatic matcher-produced row → third-image Ceres integration claim.

The third image still does NOT finish its original AddImage, graph insertion, Ceres solver or device rendering.

## 374: repeated native observation vector growth

Extend the checkpoint370 original 4-camera / five status5-pair VM. Checkpoint370 established the exact native `0x122384` ABI: `X0 = 128-byte pair-record owner`, `X1 = 28-byte source point row pointer`. Call original helper for **three distinct TEST-SUPPLIED finite rows** without writing the point-vector header. Verify original native begin/end/cap growth and exact three-row bytes after each append. From the same native-owned 3-row vector, execute the original solver status5 nonempty 28-byte branch until `0x128da8` and stop before row-body/Ceres. Restore original first pair before source FOV-copy finalizer.

The separate Rust isolated model adds a checked 28-byte decoder and compares all three original-owned source byte records, original native vector capacity sufficiency and native nonempty solver branch. It keeps both source GCam weight paths distinct: main `sqrt(inliers/point_cap)` and grid-score `0.25/0.125`. **No production renderer alignment changes** occur in this batch.

## CI policy

One combined public `Persie0/Playground` workflow, exact research/app branch SHAs via read-only checkouts. Tokens: `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Original proprietary APK+ELF are SHA-pinned and ephemeral. Delete binaries before uploading only synthetic reports and Rust test logs. No GitHub Actions in private repositories.

Remaining: natural third high-level matcher execution with real candidate poses; original matcher-to-native row output and full residual generator, original Ceres numeric optimization, Bionic random/maths, real camera calibration, seam provenance and image-level parity.
