# Checkpoint 265 — original ARM64 two-pair candidate rotation

## What this verifies

This experiment continues the original two-frame GCam
`AlignmentEstimator::AddImage` call reached in checkpoint264:

1. Original 128×96 native detector and descriptor matcher produce 25 accepted
   source/shifted-image correspondences, below-threshold 96×72 control has 5.
2. Original `0x127bac` prepares the two 25-ray arrays.
3. Native `0x30f860` RANSAC samples indices `[0,24]`, using exactly **two
   controlled, test-only** `rand()` returns. Actual Bionic RNG is unknown.
4. Original native `0x31082c` 3×3 SVD executes and returns at `0x30fee4`.
5. **New:** instead of stopping at that return, execute native determinant
   correction and composition of `V * U^T`. Record the first original
   candidate accept gate `0x3100c4` or rejection gate `0x3103dc`.

At the accepted gate, the original model's nine matrix components are held
in the low f32 lanes of SIMD registers `[Q1,Q2,Q16,Q7,Q4,Q3,Q5,Q6,Q0]`
in row-major order. This register ABI was independently exercised by
`PhotosphereCleanroom/tools/native_ransac_model_probe.py`.

All returned float32 bits are retained; the verifier checks finite and
proper-rotation determinant behavior. The next application parity test
must compare these **exact** bits to the production
`native_rotation_model::model_from_native_covariance` on the exact
checkpoint263 input, not a hand-selected approximation.

## Reproduction

Use **only public `Persie0/Playground`**, SHA-pin the research checkout,
install `checkpoint218/requirements.txt`, download the original APK from
the `decompile` `pho` release, and verify original APK SHA256
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`
and `liblightcycle.so` SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

```sh
python3 research/photosphere/checkpoint265/native_original_candidate_matrix.py \
  > checkpoint265-original.log 2> checkpoint265-original.stderr
python3 research/photosphere/checkpoint265/validate_original_candidate_matrix.py \
  checkpoint265-original.log
```

## Limits

A candidate rotation is *not* a winning RANSAC model.
This checkpoint deliberately stops before sampled-pair residual acceptance,
the full support count, support mask, refit, registration graph insertion,
camera calibration/correction, seam blending and device PNG/JPEG output.
Synthetic sources and host-libm/mutex callbacks also remain.

## Original native result

[Public Playground run #41372405805](https://github.com/Persie0/Playground/actions/runs/41372405805)
**passed** the pinned APK/ELF SHA checks, original two-image matcher
and 5-match negative control, full native SVD execution, original candidate
determinant acceptance, and native finite/proper-rotation checks.

The qualified 128×96 original pair reached `0x3100c4` (accepted)
using the test-only random stream [0,24]. The exact row-major
f32 candidate bits are:

```text
1065352552  3125522432  1007792864
 977995776  1065353214   966703872
3155276768  3113950464  1065352554
```

The input covariance, actual native SVD factors and candidate bits,
original run link, and explicit limits are archived in
`native-original-candidate-compact.json`.

This establishes original candidate construction **before** the
sampled-pair score, winning model, support mask, or refit. Production Rust
bit equality must be tested separately.

