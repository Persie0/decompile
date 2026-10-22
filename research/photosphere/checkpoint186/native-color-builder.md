# Checkpoint186: bounded native source-color and pyramid builder join

## Result

The renderer's packed RGB conversion outputs are statically joined to three distinct `0x3297ec` source-pyramid calls. Y enters at full resolution with `N` levels; Cb and Cr each enter after their half-size resize and with `N−1` levels. The builder's base-plane initializer `0x329d24` copies the source bytes row by row, honoring source and destination strides. Its higher-level reducer `0x3a4740` is directly executable from synthetic signed-16 image descriptors and matches the recovered two-pass five-tap kernel for 169 odd/even shape pairs.

This establishes source ownership, chroma level-count asymmetry, a bounded base-plane handoff, and the higher-level reduction contract. It does **not** execute the whole `0x3297ec` builder, the level-zero reduction wrapper `0x3a3d48`, or the signed-16 residual span across all of its phases. The full builder/layout/collapse sequence remains unverified.

## Pinned artifact and methods

Both probes verify the SHA-256 of `research/native/liblightcycle.so` before emulation: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` (4,286,776 bytes). The ELF was restored from the private `Persie0/decompile` repository's `research/native-fixture-878feb4a` branch, commit `ceff85d80605a108ea844d0f55597d821f2eb2e0`; the fixture manifest names `lib/arm64-v8a/liblightcycle.so`. The artifact restoration details are recorded in [`artifacts.md`](artifacts.md). No original or decompiled function body is copied into the independent engine.

`native_color_base_copy.py` enters `0x329d24` and supplies synthetic source/output image wrappers. It intercepts only the `0xf0b28` image-constructor call to install the output descriptor and backing bytes; the copy loop is native. `native_color_reduce.py` enters `0x3a4740`; it intercepts `0xf0b28` only for the temporary i16 image allocation and returns directly from the unused temporary wrapper destructor at `0x3f1a98`. The reducer, its region views (`0x325c40`/`0x327484`), the horizontal/vertical filter paths, and `0x3a513c` execute from the original ELF. The harness gives the output descriptor a padded row stride to test destination stepping. Its result is not a whole renderer call or constructor differential.

Reproduce from the workspace root:

```sh
python3 research/photosphere/checkpoint186/native_color_base_copy.py
python3 research/photosphere/checkpoint186/native_color_reduce.py
```

## Static producer and caller join

The join previously traced in checkpoint181 is confirmed against the restored source and fixture:

1. Render entry `0x32114c` calls converter `0x3a7d28` at `0x321204`. The converter returns three full-resolution, one-byte-per-pixel planes in Y, Cb, Cr order at `sp+0xd8`, `sp+0x88`, and `sp+0xa0`.
2. The caller allocates a chroma destination of `floor(W/2)+1` by `floor(H/2)+1` for zero origin offsets, then calls `0x11fb6c` at `0x3212bc` for Cb and at `0x321314` for Cr. Its downsize branch calls `0x39e91c`; its other dimension branch calls `0x11fc18`. Checkpoint181's source-order trace shows no subtract-128 in the resize path. Checkpoint183's 216-call corpus covers the `0x39e91c` wrapper's one-channel/RGB channel and stride behavior; it does not establish every production chroma footprint and edge phase.
3. Cb's resized wrapper at `sp+0xc8` reaches `0x3297ec` at `0x3213d8`; Y's full-resolution wrapper at `sp+0xd8` reaches it at `0x321414`; Cr's resized wrapper at `sp+0xb8` reaches it at `0x3214dc`.
4. The three callers pass level count `N−1`, `N`, `N−1` respectively (`w3` at each call). This is an actual count: `0x3297ec` saves `w3` as its vector length, reserves that many entries, and runs its level-construction loop across that count. Each call passes `w2=0` for the base source x offset.

`0x3297ec` calls `0x329d24` to initialize its level-zero byte image. In `0x329d24`, the source descriptor is read from wrapper `x1+8`; the output image is created using the source descriptor's width/height with one 8-bit channel. The executed loop copies each active row from the source pointer using descriptor `+0x14` as the signed row stride. It writes into the output pointer using that output descriptor's row stride. `w2` is the source x-offset added to each row pointer; the renderer caller supplies zero. The copy width remains the descriptor width, so nonzero-offset synthetic cases deliberately use source row padding and are only a bounded index/stride check.

## Executed base-plane copy contract

`native_color_base_copy.py` passed 22 calls through `0x329d24`, covering widths `1,3,7,8,9,15,16,17,31,32,33`, three rows, source row padding, destination row padding, and x offsets 0 and 2. Each output's active bytes exactly equal the expected source row slice. All destination padding bytes retained their `0xa7` sentinel. Widths around 8/16/32 exercise the native scalar, vector, and tail copy branches.

This verifies that level-zero construction preserves the incoming byte representation: the helper does not center chroma or alter luma values. For actual production calls, the source x-offset is zero. It verifies the copy routine's descriptor-stride reads/writes; the constructor's production packed-row allocation is separately described by checkpoint180's source-plane report and is not implemented by this harness.

## Executed higher-level reducer contract

`native_color_reduce.py` passed 169 `(width,height)` combinations from the Cartesian product of `{3,4,5,6,7,8,9,15,16,17,32,33,34}`. Each call supplied padded signed-16 source rows and a padded output stride. Native outputs match an independent separable reference exactly; output-row padding stayed at `0xa7`.

For source dimension `n≥3`, `0x3a4740` requires output dimension `floor(n/2)+1` on each axis. Its internal 16-bit temporary is `floor(W/2)+1` columns by `H` rows when `H` is odd, or `H+1` rows when `H` is even; the extra even-height row is internal edge workspace. The filter is separable with a rounding after each pass (`+8`, logical `>>4`, low-halfword store):

- First output phase: `[11,4,1]` over the first three source samples.
- Interior phase centered at `2k`: `[1,4,6,4,1]`.
- Odd final sample: `[1,4,11]` over the last three source samples.
- Even final pair: `[1,4,6,5]` over the last four samples, then `[1,15]` over the last two.

This is now directly joined to the fixed-point color builder: `0x3297ec`'s later-level path branches to `0x3a3b48`, which tail-branches to `0x3a4740`. The separate base predictor path calls `0x3a3a8c`, which invokes `0x3a3d48` and scales its resulting 16-bit samples by 128 for the level-zero Q7 residual (`0x325e50`). The level-zero wrapper is not the same call path as later levels; do not infer that its edge behavior is identical solely from this probe.

## Positive, negative, and still-open joins

**Positive:** converter plane order and full-resolution dimensions; Cb/Cr resize before builder input; three builder calls and their level counts; `0x329d24` source/output descriptor ownership and stride-aware copy; later-level `0x3a4740` dimensions, signed-16 storage, two-pass filter, edge phases, per-pass rounding, and row-padding behavior.

**Negative:** no `-128` was observed between conversion, chroma resize and `0x329d24`; no chroma centering should be inserted at this join. The static color builder is not the mask builder at `0x32a6a4`, nor the coordinate-sampling mask pyramid at `0x32d224`.

**Unproven:** complete `0x3297ec` output object layout and all level anchors/crops; downstream blending/collapse interpretation of the generated planes; direct full-function differential for `0x3297ec`; `0x3a3d48` level-zero predictor wrapper and its edge/rounding equivalence to `0x3a4740`; high-level residual numerical phase branches at `0x3269ac`; actual production `0x39e91c` chroma footprints and pixel outputs as called with camera-derived origins; end-to-end representation of offset-binary Cb/Cr through the signed residual builder.

## Probe artifacts

- [`native_color_base_copy.py`](native_color_base_copy.py) and [`native-color-base-copy.json`](native-color-base-copy.json)
- [`native_color_reduce.py`](native_color_reduce.py) and [`native-color-reduce.json`](native-color-reduce.json)
