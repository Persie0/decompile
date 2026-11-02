# Checkpoint 270 — original full-inlier refit rotation matrix from a real two-AddImage RANSAC path

The original [checkpoint269 ARM64 run](https://github.com/Persie0/Playground/actions/runs/41388049908) executed the genuine 550-trial RANSAC pipeline through a **status-0 full-inlier 3×3 SVD** returning 21 exact U/V/singular bits. Production Rust [checkpoint269 validation](https://github.com/Persie0/Playground/actions/runs/41388585774) matched all 21 bits.

This checkpoint extends the *same actual original GCam 8.8.225 ARM64 second AddImage* further:

1. Hook the genuine `0x30f588` native full-refit function entry **after** 550 original trials, retaining `x0` and `x1` ray-vector descriptors, `x2` nine-f32 output matrix owner and original `x30` return address.
2. Execute the original SVD at `0x31082c` to its native `0x30f690` return. **Do not stop at SVD**.
3. Execute native determinant correction and `V * Uᵀ` matrix construction, and stop at the genuine original refitter return to its caller. Capture exactly 36 output bytes/nine float32 words and original success `w0`.
4. Assert the final 3×3 matrix is finite and determinant near +1. Preserve source and returned SVD factors.

The original 25 world-ray pairs are real native feature extraction/matching/projected outputs from two independent synthetic byte-backed images. The only synthetic estimator input is `rand()=[0,24]` repeated 550 times, an explicitly controlled source **not** Android Bionic RNG. The original algorithm, scoring, model selection, refit SVD, and matrix assembly execute unchanged.

Original APK and ELF SHA256 remain pinned; execute **exclusively** in the public `Persie0/Playground` Actions pipeline with token `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Never run Actions in either private repo.

```sh
python3 research/photosphere/checkpoint270/native_original_addimage_full_refit_matrix.py > checkpoint270-original.log 2> checkpoint270-original.stderr
python3 research/photosphere/checkpoint270/validate_original_addimage_full_refit_matrix.py checkpoint270-original.log
```

Compare the final native nine f32 output words with production Rust `native_rotation_model::refit_rotation_from_native_covariance` on the exact same nine covariance words before merging the app regression.

**Not covered:** outer estimator graph insertion and registration acceptance, Bionic RNG, camera calibration and distortion correction, seam provenance or physical-device output pixels.

## Validated original result

[Public Playground pinned original ARM64 run #41389129343](https://github.com/Persie0/Playground/actions/runs/41389129343) **passed** all original source, two-frame matcher, 550 controlled RANSAC iterations, SVD 88-byte output and final refit-matrix return assertions.

Native full-inlier refit function: **entry `0x30f588`, return `0x3106ac`, success W0=1**. Native refit SVD: **`0x31082c` → `0x30f690`, status 0**.

The nine actual original ARM64 full-refit matrix float32 bits (row-major `x2` output):

```text
[1065352526, 3095659008, 1007991760,
  948164096, 1065353217,  925615104,
 3155475410, 3072467968, 1065352527]
```

Approximate values:

```text
[ 0.999958873, -0.0000629462,  0.0090779811 ]
[ 0.0000628643,  1.0000001192,  0.0000102380 ]
[-0.0090779830, -0.0000096643,  0.9999589324 ]
```

Determinant: approximately **1.00000034**. The fixture `native-original-addimage-full-refit-rotation-compact.json` retains original covariance, full SVD factors, nine exact output words, the output 36-byte buffer, source fingerprint and stated limits.

The actual original native refit rotation now **is** executed. Original full RANSAC is tested under controlled repeated random pairs rather than Android's real RNG sequence. The outer estimator/registration graph, calibration, seams and device output remain unverified. Production Rust matrix equality must be established separately.
