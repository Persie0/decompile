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

### Recovered inverse phase table

The original `FUN_0042da60` export (`research/ghidra-isolated/32da60.c`, raw ELF VA `0x32da60`) closes the main phase-table gap. It is called from `FUN_0042bf50` on interior regions and requires the destination height to be exactly `2 * source_height - 1`. Its first argument's low bit enables the final interior row; the caller separately handles the outer top and bottom border rows. The active 1D phase rules, applied left-to-right and then top-to-bottom, are:

| Destination coordinate `k` | Source support | Q16 operation |
| --- | --- | --- |
| `k = 0` | source `0,1` | `q90(src[0], src[1])` |
| odd `k = 2i+1` | source `i,i+1` | `qhalf(src[i], src[i+1])` |
| interior even `k = 2i` | source `i-1,i,i+1` | `q801010(src[i-1], src[i], src[i+1])` |
| final even `k = 2n-2` (only for output length `2n-1`) | source `n-1,n-2` | `q90(src[n-1], src[n-2])` |

Here `q90(a,b) = sat16(((a*0x7333 + b*0x0ccd)*2 + 0x8000) >> 16)`, `qhalf(a,b) = sat16(((a+b)*0x8000 + 0x8000) >> 16)`, and `q801010(l,c,r) = sat16(((c*0x6666 + (l+r)*0x0ccd)*2 + 0x8000) >> 16)`. `sat16` clamps to `[-32767,32767]`. The right endpoint uses 90% of the last sample and 10% of its predecessor. If the caller requests output length `2n-2`, the last coordinate is odd and uses the half phase; the final even endpoint is absent.

For the 2D interior, first expand every source row horizontally, then expand each resulting column vertically. A significant signed-extreme detail is visible in the helper reached by the horizontal pass (`FUN_004a32a0`, raw ELF VA `0x3a32a0`): the rounded Q16 result is narrowed to signed 16-bit without saturation, so `-32768` can survive in the intermediate. The vertical add then clamps to `[-32767,32767]`. Collapsing every intermediate with the public saturation helper produces 1-LSB mismatches and fails signed-extreme cases. The direct 2D helper leaves target rows `0` and `height-1` for its caller; `param_1 & 1` controls whether it writes target row `height-2`.

## Native binary capstone verification and a completed scalar kernel

The locally provisioned ELF matches the audited SHA-256 above. Capstone confirms these Ghidra VA function spans (Ghidra base is the raw ELF mapping plus `0x00100000`):

| Function | Span | Verified dispatch/role |
| --- | --- | --- |
| `FUN_0042169c` | `0x0042169c..0x00421717` | Per-channel dispatch: edge path iff byte `[renderer+0x0a] != 0` **and** `(mode & 1) != 0`; otherwise ordinary path. Three channels at `+0x50`, `+0xd8`, `+0x160`. |
| `FUN_0042bf50` | `0x0042bf50..0x0042cb17` | Signed-16 upsample-add; rejects dimension mismatch outside `2*src-2 .. 2*src-1`. Scalar path and alias/alignment-checked NEON fast paths. |
| `FUN_0042b438` | `0x0042b438..0x0042bf4f` | Signed-16-to-byte reconstruction, same dimensional bounds, scalar and NEON paths. |
| `FUN_0042cc34` | `0x0042cc34..0x0042cd53` | Alternate edge update; early return when width < 6 or height < 1; signed row-stride traversal. |
| `FUN_0042da60` | `0x0042da60..0x0042e20f` | Interior 2D inverse-pyramid phase kernel; target height must equal `2*src_h-1`; low bit of first argument enables the last interior row. |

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

The phase table and scratch narrowing are represented independently in [scalar_reference.py](scalar_reference.py), with native differential in [unicorn_inverse_probe.py](unicorn_inverse_probe.py). The harness maps audited ELF PT_LOAD bytes at raw VA, applies relative relocations, and stubs allocation/byte helper imports. It compares the full output, including untouched border rows, across **240 native calls**: 120 deterministic moderate signed inputs and 120 signed-extreme inputs, source widths 3–8, heights 3–7, both valid destination widths (`2n-2`, `2n-1`), and both final-row flag states. All 240 pass with exact sample equality. Signed extremes include `-32768`, `-32767`, `32767`, and other boundary/interior values. Separately, the edge kernel harness passes **391 native checks**. The commands are `python3 research/blend_parity/unicorn_inverse_probe.py`, `python3 research/blend_parity/unicorn_edge_probe.py`, and `python3 research/blend_parity/scalar_reference.py`.

The Rust port in `engine/src/fixed_point.rs` exposes crate-private `inverse_pyramid_add_i16` and `alternate_edge_correction_i16` helpers. The inverse helper validates source width >= 2 and height >= 3, destination width exactly `2*source_width-2` or `2*source_width-1`, destination height exactly `2*source_height-1`, strides >= logical widths, and the required final addressed element within each slice. It uses checked dimension/length arithmetic and returns an error for invalid descriptors or short slices. There is no arbitrary compile-time maximum dimension; effective limits are checked `usize` arithmetic, allocation capacity, and available memory. Callers crossing the native descriptor boundary must additionally fit dimensions and byte strides in the native 32-bit fields. The implementation touches only interior rows and logical width, preserving border rows and stride padding. Edge correction validates stride/slice bounds, is a no-op for width < 6 or height 0, and modifies only the four wrapped edge coefficients per row, twice in the combined helper.

`cargo test --lib fixed_point::tests --no-default-features` passes 11 unit tests, including a native-derived padded-stride/add fixture, saturation and final-row dispatch, invalid descriptor checks, and wrapped-edge output/padding. The port remains an isolated fixed-point primitive; it is not wired into float RGB production stitching. This evidence validates the interior kernel and edge correction only, not the parent border-row dispatcher or complete recursive collapse.

These points come from [checkpoint 66](https://github.com/Persie0/decompile/blob/research/photosphere-160-162/docs/photosphere/google-camera-photosphere-checkpoint-66-blender-collapse-and-source-registers.md) and [checkpoint 67](https://github.com/Persie0/decompile/blob/research/photosphere-160-162/docs/photosphere/google-camera-photosphere-checkpoint-67-fixed-point-inverse-pyramid.md), whose evidence cites successful Ghidra and independent AArch64 numeric-readback jobs against the pinned binary.

## Independently authored implementation recommendation

Add a small scalar 2D collapse module that operates on explicit width, height, row stride, and signed-16 slices. Keep the existing scalar helpers as arithmetic kernels, but implement the `FUN_0042bf50` dispatch as a separate phase-aware pass. Model the ordinary and alternate collapse modes explicitly; in alternate mode preserve the recovered ordered edge updates rather than approximating them with a generic blur. Add a final base-image pass implementing the signed-base-byte conversion and clamp.

Before wiring it into `stitch.rs`, run the scalar reference against `FUN_0042bf50` and `FUN_0042b438` directly as well as `FUN_0042da60`; the current Unicorn probe verifies the interior stage, not the full recursive caller or byte reconstruction. Compare every output sample on odd/even and cropped dimensions, padded strides, minimum valid sizes, and alternate mode. Keep the existing Gaussian reuse optimization, which already preserves decoded hashes and measured performance.

Useful exact scalar oracles already represented by local tests include:

| Case | Expected result |
| --- | ---: |
| 90/10 `(1000, 0)` | `900` |
| 90/10 `(-1000, 0)` | `-900` |
| half `(-1, 0)` | `0` |
| signed saturation `(-32000 + -2000)` | `-32767` |
| final base byte `0xff`, coefficient `0` | `0` |
| edge mean `(-1, -1, 0)` | `0` (C division truncates toward zero) |

The table itself is now recovered; complete caller-border, signed-extreme, and byte-output differentials remain the blockers for claiming end-to-end exact behavior. Avoid comparing JPEG bytes until this native integer collapse is exercised at the decoded-pixel stage.

## Scope and limits

This finding is about the **inverse reconstruction and quantization** gap only. It does not establish exact native forward-pyramid construction, mask normalization/feathering, channel source format, YUV plane mapping, or which collapse mode production Photo Sphere selects. The current RGB renderer may still be useful as an independent quality path; replacing it with the integer collapse requires matching the upstream pyramid coefficients and mask accumulator contracts as separate verified steps. Preserve the prior Gaussian reuse optimization; it changes neither decoded output nor the gap described here.


## Checkpoint 178: full signed and byte callers executed

The full-caller descriptor requires32 bytes including field+0x18=0x80000010. Its omission caused the previous assertion, not empty segment enumeration. New fail-closed direct Unicorn probes pass144 complete signed-plane comparisons at0x32bf50 and144 byte-plane comparisons at0x32b438, with both2N-2/2N-1 extents, min2x2 inputs, padded strides, signed extremes and prefilled destinations. A targeted all-minimum source/base1 case proves raw vertical Q16 is added before final signed saturation; clamping first is off by1. Byte tests include bases128..255 and coefficients0,1,-127,-128. [Detailed findings](../../research/photosphere/checkpoint178/inverse-full-plane.md) and [checkpoint178](google-camera-photosphere-checkpoint-178-continuation-audit.md) preserve commands, hooks, hashes, corrections and production limits. This supersedes the above outer-caller blocker only for the tested kernel contract; forward pyramids, masks and YUV integration remain open.
