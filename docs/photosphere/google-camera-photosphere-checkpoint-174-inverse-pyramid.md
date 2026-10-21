# Blend parity finding: inverse pyramid is mapped only as scalar primitives

## Finding

The narrowest proven gap is the **missing 2D inverse-pyramid collapse path**. The implementation has recovered fixed-point scalar helpers, but those helpers are not connected to panorama rendering. Production rendering instead retains Gaussian levels as `RgbImage`s, samples each level bilinearly in `f64`, forms float Laplacian samples, and accumulates them directly into a float output-band buffer. It never reconstructs the native per-channel signed-16 pyramid from coarse to fine or performs the final signed-16-to-byte collapse.

This is a real implementation difference, not a general image-quality conjecture:

- `engine/src/fixed_point.rs` implements coefficient helpers for 90/10, half, 80/10/10, signed saturation, the signed-base-byte conversion, and alternate edge smoothing. `rg` shows that they are only called by their own unit tests.
- `engine/src/multiband.rs` builds a 5-tap binomial RGB pyramid and computes each Laplacian sample as the difference between float bilinear samples at `(x / 2^level, y / 2^level)`.
- `engine/src/stitch.rs` consumes those samples in its direct/row-accumulator multiband paths and later normalizes float bands. There is no call into `fixed_point` and no level-by-level inverse reconstruction.

## Recovered native contract

For the audited `liblightcycle.so` hash `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, mapping checkpoints 66–67 establish:

1. The common renderer dispatches each of three channel pyramids to one of two collapse paths. The normal path walks levels coarse-to-fine using `FUN_0042bf50`, then calls `FUN_0042b438` at level 0.
2. `FUN_0042bf50` upsamples signed 16-bit coefficients into an existing signed 16-bit destination, with saturating range `[-32767,32767]`, real row strides, and separate odd/even and partial bottom/right handling. Its destination dimensions obey `2*src_dim - 2 <= dest_dim <= 2*src_dim - 1`.
3. Recovered spatial scalar forms include
   - `((a*0x7333 + b*0x0ccd)*2 + 0x8000) >> 16` (90/10),
   - `((a+b)*0x8000 + 0x8000) >> 16` (half), and
   - `(center*0x6666 + (left+right)*0x0ccd + 0x4000) >> 15` (80/10/10).
4. `FUN_0042b438` applies the corresponding spatial interpolation, converts the signed coefficient to a byte increment with `+0x7f` then arithmetic `>>7`, interprets the pre-existing base byte as `int8_t`, adds, and clamps to `[0,255]`.
5. The alternate collapse dispatch calls a two-pass edge-only row correction before each upsample-add. The helper updates left/right edge samples in order, only for widths at least 6; interior rows are not globally blurred. The mode bit's product meaning is still unknown.

## Native binary capstone verification and a completed scalar kernel

The locally provisioned ELF matches the audited SHA-256 above. Capstone confirms these Ghidra VA function spans (Ghidra base is the raw ELF mapping plus `0x00100000`):

| Function | Span | Verified dispatch/role |
| --- | --- | --- |
| `FUN_0042169c` | `0x0042169c..0x00421717` | Per-channel dispatch: edge path iff byte `[renderer+0x0a] != 0` **and** `(mode & 1) != 0`; otherwise ordinary path. Three channels at `+0x50`, `+0xd8`, `+0x160`. |
| `FUN_0042bf50` | `0x0042bf50..0x0042cb17` | Signed-16 upsample-add; rejects dimension mismatch outside `2*src-2 .. 2*src-1`. Scalar path and alias/alignment-checked NEON fast paths. |
| `FUN_0042b438` | `0x0042b438..0x0042bf4f` | Signed-16-to-byte reconstruction, same dimensional bounds, scalar and NEON paths. |
| `FUN_0042cc34` | `0x0042cc34..0x0042cd53` | Alternate edge update; early return when width < 6 or height < 1; signed row-stride traversal. |

The native edge helper's recovered ordered per-row update is now executable as an independent scalar reference in [scalar_reference.py](scalar_reference.py):

```text
old = snapshot(row)
p[1]     = sat16(trunc0((old[0] + old[1] + old[2]) / 3))
p[0]     = sat16(trunc0((old[-1] + old[0] + p[1]) / 3))
p[-1]    = sat16(trunc0((old[0] + old[-1] + old[-2]) / 3))
p[-2]    = sat16(trunc0((old[-3] + old[-2] + p[-1]) / 3))
```

The leftmost and rightmost updates wrap across the row. This order follows the native loads and stores: the p0 calculation consumes the new p1; the p[-1] calculation consumes old p0; the p[-2] calculation consumes new p[-1]. The parent alternate-collapse routine invokes this helper twice per descending pyramid level. The module's self-check asserts a width-6 row `[0,30,60,90,120,150]` becomes `[66,50,60,90,91,83]` after both passes, signed division of `-2/3` truncates to zero, the signed lower sentinel clamps to `-32767`, and width 5 is a no-op.

The [Unicorn differential probe](unicorn_edge_probe.py) maps the exact ELF PT_LOAD bytes and compares native output against the scalar reference across width 0–12, height 0–4, three padded strides, signed extremes, and two consecutive calls. `python3 research/blend_parity/unicorn_edge_probe.py` passes **391 single/double-pass checks** against the verified SHA-256 binary. `python3 research/blend_parity/scalar_reference.py` also passes its standalone contract checks. This is native differential verification of the edge helper, not yet of the main inverse-pyramid kernel.

The remaining incomplete part is the main 2D phase table inside `FUN_0042bf50` and its byte counterpart. The exact native dispatch bounds are now known, but this note does not fabricate which Q15 interpolant each 2D parity/border coordinate selects. Ghidra exports or a controlled native wrapper fixture are still needed to complete that table without guessing.

These points come from [checkpoint 66](https://github.com/Persie0/decompile/blob/research/photosphere-160-162/docs/photosphere/google-camera-photosphere-checkpoint-66-blender-collapse-and-source-registers.md) and [checkpoint 67](https://github.com/Persie0/decompile/blob/research/photosphere-160-162/docs/photosphere/google-camera-photosphere-checkpoint-67-fixed-point-inverse-pyramid.md), whose evidence cites successful Ghidra and independent AArch64 numeric-readback jobs against the pinned binary.

## Independently authored implementation recommendation

Add a small scalar 2D collapse module that operates on explicit width, height, row stride, and signed-16 slices. Keep the existing scalar helpers as arithmetic kernels, but implement the `FUN_0042bf50` dispatch as a separate phase-aware pass. Model the ordinary and alternate collapse modes explicitly; in alternate mode preserve the recovered ordered edge updates rather than approximating them with a generic blur. Add a final base-image pass implementing the signed-base-byte conversion and clamp.

Before wiring it into `stitch.rs`, establish the per-coordinate dispatch table from the mapped native kernel (or run controlled calls against the locally provisioned native binary). A single two-dimensional phase table should specify which neighboring sample(s), coefficient formula, and border branch apply for every `(x parity, y parity)` combination, including last row/column. Do not infer the missing phase mapping from the coefficient names alone. Once confirmed, render fixture pyramids through the local scalar implementation and compare every output sample against native `FUN_0042bf50`/`FUN_0042b438` calls; then test row padding, odd/even dimensions, the minimum valid width, signed extremes, and the alternate edge mode.

Useful exact scalar oracles already represented by local tests include:

| Case | Expected result |
| --- | ---: |
| 90/10 `(1000, 0)` | `900` |
| 90/10 `(-1000, 0)` | `-900` |
| half `(-1, 0)` | `0` |
| signed saturation `(-32000 + -2000)` | `-32767` |
| final base byte `0xff`, coefficient `0` | `0` |
| edge mean `(-1, -1, 0)` | `0` (C division truncates toward zero) |

The phase/dispatch table remains the blocker for claiming exact 2D behavior; these scalar oracles do not prove border parity. Avoid comparing JPEG bytes until this native integer collapse is exercised at the decoded-pixel stage.

## Scope and limits

This finding is about the **inverse reconstruction and quantization** gap only. It does not establish exact native forward-pyramid construction, mask normalization/feathering, channel source format, YUV plane mapping, or which collapse mode production Photo Sphere selects. The current RGB renderer may still be useful as an independent quality path; replacing it with the integer collapse requires matching the upstream pyramid coefficients and mask accumulator contracts as separate verified steps. Preserve the prior Gaussian reuse optimization; it changes neither decoded output nor the gap described here.
