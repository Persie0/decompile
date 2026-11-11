# Photo Sphere checkpoint423 — source-original fourth image third [2,3] descriptor matcher

## Verified foundation

Public original GCam 8.8.225 ARM64 [checkpoint419 #42957340433](https://github.com/Persie0/Playground/actions/runs/42957340433) proved the fourth-image second candidate [1,3] produced 11 raw descriptor rows but failed source native robust estimation after **5,000 trials and 5,000 SVD calls**, with no refit and W0=0, under the explicitly controlled imported `rand()` stream. [Checkpoint421 #42960161155](https://github.com/Persie0/Playground/actions/runs/42960161155) then verified original return 0x11db8c, unchanged first [0,3] reciprocal graph, and source-selected **next W21=3, W25=2** at high-level matcher callsite 0x11db88.

## Opt-in original source boundary

Set `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_THIRD_MATCH423=1` to continue the **same original four-image native VM** after that source-selected third candidate. The opt-in implies all earlier fourth graph, failed second robust, and postreject modes. Unlike checkpoint421 it **executes** original high-level `0x120600` and low-level `0x1263f0` descriptor matching for the original pair [2,3]. The source-owned vector is read at 0x1206e4 as native 20-byte rows. Stop at whichever **actual** native threshold the binary selects:

- `0x12070c`: fewer than 7 raw descriptor matches; no RANSAC entry.
- `0x1208a0`: 7 or more raw matches; a third native RANSAC is eligible but intentionally not executed.

The probe does not inject feature matches, modify graph bits/owner vectors, force candidate index or branch, execute a third robust estimator/constructor/Ceres, or claim image pixel parity. This fixture still uses a controlled imported Bionic rand stream for the earlier RANSAC, not real Android process-global PRNG reproduction.

## Validation

Pinned original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and original ARM64 ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Run one source-only, read-only checkout in public `Persie0/Playground`, using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Delete APK/ELF before uploading numeric JSON. **Do not run private repository Actions.**

**Verified native source result:** [Public Playground #42961503734](https://github.com/Persie0/Playground/actions/runs/42961503734) passed the exact pinned original APK/ELF. The original high-level matcher [2,3] returned **19 source-owned 20-byte raw descriptor records** and visited the native accepted pre-RANSAC gate **`0x1208a0`**, so robust estimation is eligible. The previous [1,3] 5,000-trial rejection left the accepted [0,3] reciprocal graph unchanged. The probe stopped before [2,3] RANSAC or any new native graph edge.
