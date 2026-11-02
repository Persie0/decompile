# Checkpoint 271 — original native RANSAC estimator return to high-level registration caller

## Objective

Checkpoint270 succeeded at the original 550-trial GCam 8.8.225 ARM64 full-inlier refitter `0x30f588`, verified its nine exact rotation matrix words and production Rust bit parity. It stopped at the refit function's return `0x3106ac`, before the enclosing native robust RANSAC function completed.

Checkpoint271 continues the **unchanged original ARM64 instructions** after that return through the outer robust RANSAC estimator's genuine return to the original high-level matching/registration caller `0x120914` (return address captured from real LR). Native W0, X0 and the live output owner pointer windows `x4`, `x5`, `x6` and stack pointer are captured; no return value or output is supplied by the host.

The entry remains real **two distinct synthetic byte-backed AddImage frames** with 25 native descriptor matches and 25 real original world-ray pairs. The repeated `rand()=[0,24]` exactly 550 times is explicitly **test-controlled** (not a reconstruction of Bionic RNG). All 550 native trials, full 25-inlier original SVD and V×Uᵀ refit calculation are still executed.

The experiment **stops at the original robust RANSAC return boundary**, *before* the caller's high-level match acceptance or registration-graph insertion, which remain unverified.

## Validation

Run exclusively via public `Persie0/Playground` GitHub Actions with the `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN` checkout token; pin to exact research commit and verify the original ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

```sh
python3 research/photosphere/checkpoint271/native_original_ransac_return.py > checkpoint271-original.log 2> checkpoint271-original.stderr
python3 research/photosphere/checkpoint271/validate_original_ransac_return.py checkpoint271-original.log
```

No original Android Bionic RNG, physical device calibration, graph insertion, seam provenance or pixels are asserted. Native return status and output bytes must be observed first; do not infer success from refit status alone.

## Verified original ARM64 result

[Pinned original binary — public Playground run #41451463597](https://github.com/Persie0/Playground/actions/runs/41451463597) **passed**, including the five-match negative control and full 25-match path.

Native robust estimator `0x30f860` **returned at `0x120918` with W0=1**, after all **550 original trials** with 1,100 explicitly test-injected RNG values and a successful native 25-inlier refit. The refitter's matrix output had the same nine exact f32 words established in checkpoint270. Native stack pointer was restored at the captured caller return.

Crucially, the original native output-owner address supplied in `x5` contained the **same 36-byte matrix** as the original refit output. The first four bytes in the `x6` owner region were `19 00 00 00` (decimal 25). The remaining original owner windows, including `x4`, `x5`, `x6`, are retained in `native-original-ransac-return-compact.json` and public CI log/artifact. Output layout beyond these inspected bytes has **not** been fully characterized.

This establishes native **robust estimator completion and return**, not the high-level matcher acceptance, graph insertion or Android device panorama parity. The native `rand()` sequence was **controlled**, not real Bionic process RNG.
