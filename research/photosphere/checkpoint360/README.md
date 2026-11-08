# Checkpoint 360 — original AddImage pair → native solver → original FOV finalizer

Original Google Camera 8.8.225.510547499.09 ARM64 `liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

This is an extension of checkpoint 359's one-persistent-VM source-original join, **not** a full AddImage/Ceres/rendering run.

## Additional native-owned boundary under test

After four original-constructed camera objects, five original-constructed and appended status-5 pair records, the native solver's original status predicate, and the real provider/child camera getters have all run **on the same VM memory**, continue to the **original finalizer**:

- Set the test-owned FOV owner pointer at estimator`+0x270` and an empty owner`+0x48` vector header. These ownership headers are a declared test ABI seam, not evidence of the source owner constructor running.
- Execute original `0x11ec00..0x11ec18` with original `0x124098` FOV pair-vector deep-copy helper.
- Assert FOV-owner vector buffer != estimator source buffer, length/capacity equal five 128-byte records and bytes equal the actual original AddImage-created records. No synthetic pair-record write at the finalizer boundary.
- Assert source estimator records, provider child pointers, 36-byte metadata, and original constructed camera bytes remain unchanged after the copy.

The native harness is `native_original_pair_creator_camera_solver_fov_join.py`. The public Playground Actions run must pass before treating this boundary as verified.

## Scope and exclusions

**Still test-controlled:** input FOVs and image dimensions; ordered image pair indices; pair rotation matrices instead of original descriptor-matcher/RANSAC/refit outputs; configuration count callback; estimator/provider owner headers; vector capacity; original imported opaque C++ nested member-copy no-op (valid only for empty arrays); host tanf approximation; synthetic 32-byte-stride solver sample table.

**Still unverified:** complete Init/AddImage entry-to-return execution; original owner constructors; arbitrary vector allocation/growth in this joined run; actual matcher and random sampler/refit; nonempty residuals/Ceres optimization, status5→0, camera calibration/correction, seam choice/rendering and physical-device pixels.

The source APK and ELF must be ephemeral, checksum-verified, and deleted before archiving. All CI must run in the public `Persie0/Playground` repository with private repos checked out read-only by exact commit SHA. No private GitHub Actions are required.
