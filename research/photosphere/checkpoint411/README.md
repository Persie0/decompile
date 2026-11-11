# Photo Sphere checkpoint411 — fourth source-native robust estimator, bounded at native return

## Previously verified fourth matcher

[Public original native checkpoint409 #42928687895](https://github.com/Persie0/Playground/actions/runs/42928687895) passed with four distinct synthetic pixel buffers (horizontal offsets `0,1,2,3`) in the same original GCam 8.8.225 ARM64 AlignmentEstimator instance. The original fourth AddImage input index 3 selected candidate index 0 and source matcher `0x1263f0` produced **11 original 20-byte descriptor matches**. It passed the original >=7 match threshold `0x1208a0` and stopped before ray preparation/RANSAC. The first three images already made native links `0↔2` and `1↔2`, with owner vectors and original bitset return established.

## Opt-in extended original execution

Use `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_ROBUST411=1`. This implies the original fourth-image setup, but **does not affect any earlier default opt-in mode**, including explicit `PHOTOSPHERE_FOURTH409=1` which continues to stop before RANSAC.

After original native fourth descriptor threshold, continue original `0x120914` ray preprocessing and original native `0x30f860` RANSAC body, SVD at `0x31082c`, sampling gate at `0x30fde8`, trial-count loop at `0x3103d8`, source postloop `0x310418`, and conditional refit at `0x30f588`. **Only the imported Bionic `rand()` interface is test-controlled**, returning the bounded pair `[0,10]` for this source 11-descriptor vector (not Android libc PRNG parity). Native ARM64 score and SVD code run unchanged. The test records the 550 native trial iterations, 1100 imported draws, native SVD counts, source refit if reached, and original return status W0 at `0x120918`. An unexpected 5000-trial path, missing return, wrong match threshold or mismatched native trial gate fails closed instead of fabricating completion.

**Stop at the original `0x120918` return**, before fourth point rows, adjacency links, graph bitset and relative-pair constructor. A W0=0 result will be reported as such; a successful robust return **does not prove graph insertion**.

## Limits & validation

This is research instrumentation around a source-original executable, **not** a production algorithm change. The original ELF/APK are pinned to SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` and `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`. Public Persie0/Playground Actions only, using read-only private source checkout and `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Remove original proprietary APK and ELF before source-only evidence artifact. Never run Actions in private repos.

**Verified:** [Public original ARM64 run #42930829951](https://github.com/Persie0/Playground/actions/runs/42930829951) passed the pinned APK/ELF source, four distinct images, original native image3 candidate0 11 raw descriptors, **550 RANSAC trials**, **551 native SVD calls**, original refit and **native W0=1** at `0x120918`. [Public grouped Rust run #42931618080](https://github.com/Persie0/Playground/actions/runs/42931618080) passed the source-native differential plus **all 12 Rust test suites**, including the production >=7 descriptor gate. No private Actions ran; original binaries were removed before artifact archival. No original native Android Bionic RNG, fourth graph links, relative-pose constructor, Ceres, exposure normalization, camera calibration, seam/blend or device pixel output parity is claimed.
