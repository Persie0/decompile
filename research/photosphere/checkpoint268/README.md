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

_Status: experimental, CI validation pending._
