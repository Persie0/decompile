# Photo Sphere checkpoint424 — original fourth image third [2,3] native robust estimator

## Verified source foundation

[Public original GCam 8.8.225 ARM64 checkpoint423 #42961503734](https://github.com/Persie0/Playground/actions/runs/42961503734) proved **19 source-owned 20-byte raw descriptor matches** for the original fourth-image third pair **[2,3]** at native >=7 threshold `0x1208a0`, following successful [0,3] graph creation and the rejected 5,000-trial [1,3] robust return.

## New opt-in source probe

Run with `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_THIRD_ROBUST424=1`. This opt-in implies prior fourth [0,3]/[1,3] source stages and executes the same original ARM64 `0x30f860` RANSAC estimator for the source-selected [2,3] pair, using the original 19 raw descriptor matches, source SVD/refit code and native W0 result. Third-stage counters are isolated from previous first (550 trials, W0=1) and second (5000 trials, W0=0) candidates.

The imported native `rand()` fixture remains explicitly test controlled, alternating sampled indices [0,18] for this 19-match fixture; it is **not native Android process-global Bionic RNG parity**. Observer safety caps allow the original normal **550** or hard **5000** trial path, track every original SVD and optional refit, and stop at the actual original high-level return `0x120918` for either W0=0 (rejection) or W0=1 (acceptance). Nothing is written to the third pair's C++ graph by the test host, and it stops before any third native 28-byte point records, adjacency, constructor or Ceres.

Prior opt-in mode boundaries remain unchanged. A third graph edge or device pixel parity is not established by this experiment.

## Public validation

Pin source SHA and original GCam APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and original ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Execute one source read-only checkout in **public** `Persie0/Playground` using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, delete proprietary APK/ELF before archiving source-only numeric evidence, never run private Actions. Only after this pass may the third robust trial count and W0 be reported as verified.

## Verified original-source outcome

[Public Playground run #42962517887](https://github.com/Persie0/Playground/actions/runs/42962517887) passed against the pinned original ARM64 ELF and four distinct images. For original third fourth-image pair **[2,3]**, native 19 raw descriptor matches drove **550 original RANSAC trials**, **551 source SVD calls**, an executed native **refit**, and successful robust return **W0=1** at original `0x120918`. The source still stopped *before* any third 28-byte point record or reciprocal graph append. This result uses controlled imported `rand()` input and does not claim Android RNG parity or final pixel equivalence.
