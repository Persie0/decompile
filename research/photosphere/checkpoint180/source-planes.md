# Checkpoint 180: native source planes and RGB conversion oracle

## Scope and evidence

This checkpoint follows the production source path from the render caller into the native packed-RGB conversion and records an executable differential oracle for `FUN_003a7d28` (VA `0x3a7d28`). It does not change the engine or publish native function bodies. Evidence is from the private `liblightcycle.so` fixture with SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` (4,286,776 bytes).

The probe is [source_planes_oracle.py](../../../tools/photosphere/checkpoint180/source_planes_oracle.py). Run it from the repository root with:

```sh
python3 tools/photosphere/checkpoint180/source_planes_oracle.py --random 512
```

It loads the ELF into Unicorn, executes the conversion instructions at `0x3a7d28`, and stubs only image creation at `0xf0b28`. The constructor descriptor fields and allocation geometry are reproduced from `0xf0c44`; conversion code is unmodified. This is a bounded native oracle, not a complete renderer emulation.

## Confirmed source and plane contracts

The renderer entry at `0x32114c` first calls `0x323310` to prepare its source image, then calls `0x31fb10` and checks that the resulting image is at least 3 by 3. It passes that source wrapper to `0x3a7d28` at `0x321204`, with three independent destination wrappers in this order: first at `sp+0xd8`, second at `sp+0x88`, third at `sp+0xa0`.

`0x3a7d28` reads three adjacent bytes per pixel from the source data pointer: offset 0 is R, offset 1 is G, offset 2 is B. The source row address uses the descriptor's signed 32-bit row stride at image offset `+0x14`; each source row advances by exactly `width * 3` pixel bytes, so padding after active pixels is skipped. Input dimensions come from image descriptor offsets `+8` and `+12`.

The function allocates three distinct one-channel, 8-bit images, each with the source width and height. Constructor `0xf0c44` sets row stride to `width * channels * (bits >> 3)`, therefore each output stride is exactly `width`. The converter writes output 1 = Y, output 2 = Cb, output 3 = Cr. These are full-resolution planes at this stage; the caller later creates half-size chroma destinations and calls `0x11fb6c` for each chroma plane. That helper takes the larger-source path when dimensions differ, reaching its resize routine at `0x11fc18`. The exact chroma resize filter and its edge treatment remain to be established.

The exact Q22 coefficient vectors, in input byte order `[R,G,B]`, are:

| Plane | R | G | B | Add before shift |
|---|---:|---:|---:|---:|
| Y | `0x001322d4` | `0x00259162` | `0x00074bca` | `0x00200000` |
| Cb | `0xfff5336e` | `0xffeacc96` | `0x001ffffe` | `0x20200000` |
| Cr | `0x001ffffe` | `0xffe5343f` | `0xfffacbc5` | `0x20200000` |

Each multiply-accumulate uses 32-bit W-register arithmetic; the result is logically shifted right by 22. Y receives half-unit rounding (`2^21`) and no chroma center bias. Cb and Cr receive `128 * 2^22 + 2^21` before the shift, giving the unsigned 128-centered representation. The result is capped at 255. There is no separate lower clamp in this function; under these exact coefficients and RGB8 bounds the outputs remain in 0..255. The second and third plane stores are Cb then Cr, despite the converter's internal register reuse.

## Differential results

The script compares the native result to an independent fixed-point expression for 522 scalar test pixels (10 fixed vectors plus 512 seeded random RGB8 pixels) and 27 pixels in a 9 by 3 image whose source stride is 32 bytes. Output descriptors in the padded case were all `{width: 9, height: 3, channels: 1, stride: 9}`. All 549 comparisons matched exactly; mismatch count was zero.

Selected native vectors, shown as `RGB -> [Y,Cb,Cr]`:

| RGB | Native planes |
|---|---|
| `(0,0,0)` | `(0,128,128)` |
| `(255,255,255)` | `(255,128,128)` |
| `(255,0,0)` | `(76,85,255)` |
| `(0,255,0)` | `(150,44,21)` |
| `(0,0,255)` | `(29,255,107)` |
| `(255,255,0)` | `(226,1,149)` |
| `(255,0,255)` | `(105,212,235)` |
| `(0,255,255)` | `(179,171,1)` |
| `(1,1,1)` | `(1,128,128)` |
| `(127,128,129)` | `(128,129,127)` |

The seed is `0x180`. The probe checks a non-packed source stride and vector/tail processing on a width of 9; it does not yet establish output behavior for deliberately padded output strides, because the native constructor contract creates packed output rows.

## Integration implications and remaining boundary

The conversion contract can be implemented independently as a small RGB8-to-three-byte-plane helper with Q22 coefficients, exact positive rounding, logical shift, and upper saturation. It should accept source row stride explicitly and should return or write three full-resolution one-byte planes with packed destination rows for this production call. A Rust port can use the test vectors above plus the oracle's seeded case set before any production integration. The follow-up [source-plane centering trace](source-plane-centering.md) establishes that the blend stage later sign-extends level-zero bytes directly and initializes its base to `0x80`; it does not locate a `-128` operation between these converter outputs and that stage, so color-source integration still needs a data-pointer join.

This evidence establishes where the 128 chroma center enters: it is already present in the converter's Cb/Cr output bytes, before the separate half-size resize. It does not yet prove the subsequent signed-byte seam-blend contract or explain how these offset-binary chroma bytes interact with the `0x80` level-zero sentinel and `ldrsb` reads in the multiband path. That should remain an explicit follow-up; do not insert an inferred subtract-128 step into the source converter. The already documented inverse path (`0x32bf50`, `0x32b438`) reconstructs the renderer's signed pyramid planes, but the converter-to-pyramid centering transition is not closed by this checkpoint.

Useful next native contracts to trace are the downsample routine rooted at `0x11fc18`, the per-channel pyramid producer/caller around `0x323f2c`, and their descriptor data pointers/strides. In particular, establish whether centering occurs during chroma resize, pyramid initialization, masked accumulation, or inverse reconstruction before changing any port behavior.


## Superseding checkpoint181 evidence

[Checkpoint181](../../../docs/photosphere/google-camera-photosphere-checkpoint-181-final-native-joins-and-validation.md) corrects the chroma dispatcher branch:11fc18 is identity/upscale; actual chroma downsize enters39e91c with one channel and the proven gamma1.6/inverse0.625 LUTs. It also traces converter Y/resized Cb/resized Cr wrappers into3297ec and the shared3a4740 reduction stage. A146-case base-residual oracle now explains the signed byte consumed by the merge: raw byte minus a Q7 Gaussian predictor, clamped to±127; no guessed subtract128 is needed at that merge. Full higher-level/whole-builder geometry remains unverified. This new evidence supersedes the earlier unjoined producer/feature-only/downsize wording above where applicable.
