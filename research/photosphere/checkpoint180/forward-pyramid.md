# Checkpoint 180: forward pyramid kernels and normalization boundary

Target: Google Camera 8.8.225.510547499.09 / code 66251366. Native fixture restored from private `Persie0/decompile` branch `research/native-fixture-878feb4a`; manifest part hashes were checked individually before assembly. `research/native/liblightcycle.so` is 4,286,776 bytes, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

This is a bounded forward-path continuation. It does **not** establish a numeric forward filter for the YUV multiband renderer: the recovered five-tap image-pyramid routine is the feature/image pyramid (`vision/image/pyramid_downsample.h`), and the separately probed renderer pyramid routine below is mask-only. The current evidence gives no basis to route the feature pyramid into `FixedPointPyramidSection` color coefficients or to call any mask-plane operation alpha normalization.

## Five-tap feature/image pyramid kernel

Checkpoint 41 identifies raw `0x3a4740` as the separable downsampler from `vision/image/pyramid_downsample.h`; raw `0x3a4930` is its horizontal row loop. I independently executed that native row loop in Unicorn on the pinned ELF. The scalar equation is:

- First output: `floor((11*x0 + 4*x1 + x2 + 8) / 16)`.
- Interior outputs centered at `2*k`: `floor((x[2k-2] + 4*x[2k-1] + 6*x[2k] + 4*x[2k+1] + x[2k+2] + 8) / 16)`.
- Odd source width: the last output uses `[1,4,11]` over the last three source samples.
- Even source width: the two rightmost outputs use `[1,4,6,5]` over the last four samples, then `[1,15]` over the last two. This is the branch at raw `0x3a48c8`; using the odd endpoint formula for even widths is wrong.

The first, middle and right-edge instructions use `add #8; lsr #4; strh`. Thus the positive-sample half-tie rounds upward, and each pass writes a 16-bit result without saturation. `0x3a4bc8` independently confirms vertical top `[11,4,1]` and bottom `[1,4,11]` phases with the same `+8 >> 4` rounding. The vector interior around `0x3a4f3c` uses the same `[1,4,6,4,1]` coefficient pattern. Since the horizontal pass writes an intermediate before the vertical pass reads it, the 2D operation is separable with a rounding after each axis; it is not a single 25-tap sum followed by one divide. That last statement is an inference from the two-pass instruction/data flow, not a whole-wrapper differential.

The allocated row width observed by the helper is `floor(source_width/2)+1`; this is the scratch/edge extent. Checkpoint 41 describes the public downsampled dimension as `ceil(input/2)` with one allocation pixel of padding. I preserve that distinction instead of treating the scratch edge sample as logical output. The corresponding vertical public/scratch dimension and full descriptor crop are not re-proven here.

Fresh native comparisons in `tools/photosphere/checkpoint180/forward_pyramid_oracle.py` passed **48 horizontal row cases**: widths 3–14, 1 and 3 rows, padded source/output strides, seeded signed-16 inputs including extrema. A separate direct execution of `0x3a4bc8` passed **28 top/bottom edge pairs** across heights 3–9 and widths 1, 2, 4, and 9, with signed values and padding sentinels. Example vectors:

- Width 9 ramp `[10,11,12,13,14,15,16,17,18]` → `[10,12,14,16,18]`.
- Width 8 ramp `[10,11,12,13,14,15,16,17]` → `[10,12,14,16,17]`.
- Width 4 signed boundary `[-32768,-32767,32766,32767]` → `[-28672,12287,32767]`.
- Three vertical rows `[0,7,14,21]`, `[100,107,114,121]`, `[200,207,214,221]` → top `[38,45,52,59]`, bottom `[163,170,177,184]`.

The direct probes start inside the native function after wrapper setup; they establish the filtering arithmetic and edge/padding behavior, not object construction, the full two-axis output, or Photo Sphere renderer ownership.

## Fixed-point mask pyramid sampling

The renderer's separate mask constructor is traced by checkpoint 70 as `FUN_0042a4fc → raw 0x32d224` (per-level `FixedPointPyramidSection` mask). I direct-executed its sampling loop at raw `0x32d2bc` with only the native `memset` call hooked. For level `L`, destination coordinate `(x,y)` samples:

`source_x = ((level_anchor_x + x) << L) - base_x`

`source_y = ((level_anchor_y + y) << L) - base_y`

It copies the source mask byte exactly when both coordinates are in bounds; otherwise it writes zero. No interpolation, scaling, or normalization is present in this loop. This confirms that mask downsampling is a coordinate sample with zero fill, distinct from the five-tap feature pyramid and from the 3×3 boundary feather contract.

`tools/photosphere/checkpoint180/forward_mask_pyramid_oracle.py` passed **48 exact row comparisons** at levels 0–3 over source sizes 3×3, 5×4 and 8×7, varying crop/level origins, values 0/1/255, and padded strides. The probe includes OOB columns and rows; it checks zero fill and confirms both destination row padding and copied nonzero byte magnitudes are unchanged. Example: source 5×4 values `10..29`, level 1, `base=(1,0)`, `anchor=(1,1)` maps the first row to `[21,23,0,0,0]` and later y-out-of-bounds rows to all zero.

This is an inner-loop differential, not an end-to-end `FUN_0042a4fc` constructor test. The parent call's dimension choice, per-session level count and the exact mask fill value passed from the RLE provider remain separate questions.

## Reproduction and provenance

```sh
sha256sum research/native/liblightcycle.so
python3 tools/photosphere/checkpoint180/forward_pyramid_oracle.py
python3 tools/photosphere/checkpoint180/forward_mask_pyramid_oracle.py
```

The scripts verify the pinned ELF hash before execution. They require pyelftools 0.33 and Unicorn 2.1.4. Capstone 5.0.7 was also provisioned for the static disassembly review. All three are installed in the local Python user environment. Script hashes:

- `forward_pyramid_oracle.py`: `c7f2f54d81dff68d17103ce06294f0c0374bf13ff324ae62dcf1b9f74c2d2f5b`
- `forward_mask_pyramid_oracle.py`: `7e23d7d2db8904aa3186b596c2f96c1c348c4cc5897e2dd95191153841f1fcfb`

Reviewed exact upstream evidence paths at pinned decompile ref `680addbb817508a0a6a4870a7e91df22914fa8af`: `docs/photosphere/google-camera-photosphere-checkpoint-41-native-input-graph-renderer-and-metadata.md`, checkpoints 61, 66, 67, 70, 174, 178, 179, `tools/photosphere/checkpoint178/README.md`, and `tools/photosphere/checkpoint178/blend/scalar_reference.py`. Checkpoints 174/178/179 explicitly leave forward color/YUV pyramids and their renderer integration open; checkpoint 70 supplies the static mask-sampling path above.

## Remaining boundary

The next forward-parity join is still the `FixedPointPyramidSection` image input: prove where `0x3a7d28` Y/Cb/Cr planes enter it, identify the exact image-level builder (as distinct from mask-level `0x32d224` and the feature downsampler `0x3a4740`), and recover its source support, per-pass rounding, edge treatment and output normalization with a full-descriptor native fixture. No engine files were edited.


## Superseding checkpoint181 evidence

[Checkpoint181](../../../docs/photosphere/google-camera-photosphere-checkpoint-181-final-native-joins-and-validation.md) corrects the chroma dispatcher branch:11fc18 is identity/upscale; actual chroma downsize enters39e91c with one channel and the proven gamma1.6/inverse0.625 LUTs. It also traces converter Y/resized Cb/resized Cr wrappers into3297ec and the shared3a4740 reduction stage. A146-case base-residual oracle now explains the signed byte consumed by the merge: raw byte minus a Q7 Gaussian predictor, clamped to±127; no guessed subtract128 is needed at that merge. Full higher-level/whole-builder geometry remains unverified. This new evidence supersedes the earlier unjoined producer/feature-only/downsize wording above where applicable.
