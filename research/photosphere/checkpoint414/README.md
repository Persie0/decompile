# Photo Sphere checkpoint414 — original fourth 0↔3 point rows and reciprocal graph appends

## Verified predecessor

Original Google Camera 8.8.225 ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`; APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`. [Public Playground checkpoint411 #42930829951](https://github.com/Persie0/Playground/actions/runs/42930829951) passed a real original fourth AddImage for four distinct pixel buffers x+0,x+1,x+2,x+3. Image3 selected image0, original 20-byte descriptor vector contained **11 raw matches**, native >=7 branch passed, **550 original native RANSAC trials**, **551 native SVD calls**, original refit, and native robust return W0=1 at `0x120918`.

## Extension

Set `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_GRAPH414=1`. This implies the previous bounded fourth robust mode, keeping checkpoints409 and411 explicit stops unchanged. Continue **the same original ARM64 VM** past robust W0=1 to original `0x122384` per-match 28-byte source C++ point-row writer, read back the original owned vector from the 128-byte pair's `+0x50` vector header, and verify the original image-index pair `[0,3]` at `+0x44` and W0=1 at native highlevel caller return `0x11db8c`.

Then execute **both original** `0x122dbc` reciprocal graph-link calls from `0x11dba4` and reversed link at `0x11dbb0`. The observer reads actual C++ owner `+0x10` 8-byte adjacency vectors before/after each call and verifies: after first directed call, only source A grows one element with its original prefix intact; after second call, source B grows one element with its original prefix intact while A is unchanged. This proves source-created adjacency records only if both original native callsites and original flag W28=1 execute.

**Stop at original `0x11dbb8` immediately after both directed appends.** No host-created source point, graph record, node mask or rewritten PC is used except the deliberately bounded test stop. There is no claim of an additional 1↔3/2↔3 pair, postlink tree decision, cleared bitset, actual relative-pair constructor, Ceres, Bionic PRNG, photometric exposure or device pixels.

## Validation

One public `Persie0/Playground` pinned SHA original ARM64 run and a grouped Rust source-receipt differential using its source-only JSON archive. Read-only private checkout token: `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`; delete original proprietary APK and ELF before archiving. NEVER run GitHub Actions on a private repository.

**Verified original native source:** [Public Playground run #42933328530](https://github.com/Persie0/Playground/actions/runs/42933328530) passed the pinned original ARM64 fourth-image source: 11 original 28-byte C++ point rows with pair metadata [0,3], original highlevel W0=1, both original directed 0x122dbc graph-link calls and W28=1. The two actual source C++ adjacency owner vectors grew **0→1** and **2→3** records with original prefixes unchanged; native stopped at 0x11dbb8. The source graph owner pointers are opaque: their semantic image-index mapping is not inferred from the opaque adjacency-vector degrees. The original APK and ELF were deleted before archiving. **Grouped Rust differential verified:** [public Playground #42934252946](https://github.com/Persie0/Playground/actions/runs/42934252946) passed original fourth source receipt comparison and **all 12 grouped Rust test suites**. No private GitHub Actions ran.
