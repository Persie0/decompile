# Checkpoint 269 — real AddImage native full-refit SVD output after 550 RANSAC trials

This checkpoint continues checkpoint268's original **Google Camera 8.8.225 ARM64** two-AddImage experiment (25 native descriptor matches, original ray projection, 550 actual RANSAC iterations, controlled first sample [0,24] repeated) through the *native full-inlier refit* 3×3 SVD at `0x31082c`.

Unlike checkpoint268, this calls the **original ARM64 SVD instructions** with the genuine 25-inlier refit covariance, then hooks its genuine callsite return PC. The 88-byte output is retained unchanged: nine U float32 words, nine V float32 words, three singular float32 words and one u32 status. Validator checks native zero status, finite ordered singular values, orthonormal U/V and equal input covariance before/after. Stop at original SVD return, **before** native model composition and registration graph processing.

The original `rand()` callsite is explicitly supplied `[0,24]×550` for this bounded experiment, not reconstructed Android Bionic state. Captured 550 native trials and all 1,100 controlled draws are asserted independently. No real device parity is claimed.

## Reproduction

Public `Persie0/Playground` actions exclusively, checking out the pinned decompile branch commit using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, verifies the same pinned original liblightcycle.so SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` and APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

```sh
python3 research/photosphere/checkpoint269/native_original_addimage_refit_svd_return.py > checkpoint269-original.log 2> checkpoint269-original.stderr
python3 research/photosphere/checkpoint269/validate_original_addimage_refit_svd_return.py checkpoint269-original.log
```

Once the true native factor words are captured, compare all 21 against the **production** Rust SVD implementation `src/native_rotation_model.rs::decompose`. If they match, the subsequent original **V×Uᵀ** rotation reconstruction and refit acceptance remain a separate unverified boundary.

_Status: awaiting public pinned original-binary run._
