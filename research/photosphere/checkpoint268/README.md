# Checkpoint 268 — original ARM64 full 550-trial RANSAC loop to refit

## Why

The [checkpoint267 original ARM64 trace](https://github.com/Persie0/Playground/actions/runs/41382014891) proved native GCam's original loop configuration `[550, 5000, 7, 150]`; a first candidate with **25/25** support still requests a second sample. The [production Rust regression](https://github.com/Persie0/PhotosphereCleanroom/pull/105) verified matching loop policy, but not the original iteration sequence.

## Bounded real-native experiment

Preserve the same **original** GCam 8.8.225 second AddImage with genuine 25 descriptor matches and original 25 projected source/target XYZ ray pairs, followed by the genuine ARM64 SVD/model/scoring instructions.

Inject a fully declared **test-only** `rand()` stream, `[0,24]` repeated exactly **550 times** (1,100 returns). **This is not a recreation of Android Bionic RNG.** It holds the sampled candidate constant deliberately, allowing all remaining original loop iterations, support-count updates and termination conditions to be tested without unbounded randomization.

Keep the first-trial checkpoint 266/267 evidence and capture a compact per-trial trace of original native `w21` trial index, `w28` best support and actual draw count. Assert **550 distinct native iterations**, best support 25 and exactly 1100 injected random values.

Allow native ARM64 execution after the original post-loop address `0x310418`. Stop at **the genuine native full-inlier refit SVD entry `0x31082c`** and capture its nine binary32 covariance components without executing refit SVD, or stop on genuine original estimator return at `0x30f940` if native code takes that branch. This differentiates refit entry from the 550 *two-pair candidate* SVD invocations.

The 96×72 five-match negative control remains outside RANSAC. We do not patch the original loop limits or manually modify native support masks.

## Validation

All original ELF execution occurs through public `Persie0/Playground` Actions, pinning the private decompile checkout to one commit via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

Original SHA256 fingerprints:

- APK `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`
- Original liblightcycle.so `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`

Run:

```sh
python3 research/photosphere/checkpoint268/native_original_full_trial_refit_entry.py > checkpoint268-original.log 2> checkpoint268-original.stderr
python3 research/photosphere/checkpoint268/validate_original_full_trial_refit_entry.py checkpoint268-original.log
```

## Limits

This is a **synthetic deterministic controlled RNG path through the real original ARM64 binary**, not naturally sampled Android camera behavior. Full refit computation, actual Bionic RNG state, image-specific camera calibration, photo seam provenance, registration graph integration and physical-device pixel parity remain unverified.

## Verified original result

[Public Playground original ARM64 execution #41383309142](https://github.com/Persie0/Playground/actions/runs/41383309142) **passed**:

- Actual original 128×96 AddImage pair: **25 original native matches**, 25/25 inliers in the initial controlled candidate
- Actual **550 native RANSAC iterations**, indexed from 0 through 549
- Exactly **1,100 test-injected random returns** ([0,24] repeated), with best original support **25** throughout
- Actual original loop exit at `0x310418` with original `w21=550`, `w28=25`
- Actual original full-inlier SVD refit entry **`0x31082c`**, `x2=20` and row-major `x1` covariance captured **before SVD execution**
- Five-native-match 96×72 negative-control pair stays below native minimum 7

The actual native 3×3 refit covariance had **nine exact float32 words**:

```text
[1062878515, 3168064593, 3193458512,
 3169129314, 1045452482, 3193458512,
 1019233920, 3193458512, 1103626240]
```

Equivalent float32 matrix (display rounded):

```text
[ 0.852496326, -0.025980147, -0.211240053 ]
[-0.027963344,  0.203455955, -0.211240053 ]
[ 0.023471117, -0.211240053, 25.000000000 ]
```

These nine words match an independently recomputed scalar binary32 accumulation from the previous checkpoint's **actual 25 original ray pairs**. The compact fixture `native-original-550-trial-refit-input-compact.json` records the original boundary, source identity, counts and all exact covariance bits. The public CI artifact retains the full 550-row trace.

**Not established:** the actual refit SVD return, calibrated device captures, real Bionic `rand()` sequence or final panorama pixels. The original `0x31082c` was intentionally **not executed** after reaching the refit entry; previous standalone refit checks do not replace this real AddImage-path validation.
