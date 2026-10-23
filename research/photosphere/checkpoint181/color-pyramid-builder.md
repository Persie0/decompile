# Checkpoint 181: correction to the color-builder attribution

## Correction

The initial attribution of raw `0x32a6a4` as a color-image section builder was wrong. It corresponds to Ghidra `FUN_0042a6a4`, the mask coefficient hard-gate / feather routine already documented in [mask-dispatch.md](../checkpoint180/mask-dispatch.md). The new Unicorn probe remains useful as bounded mask-stage evidence only. The fixture is `research/native/liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` (4,286,776 bytes). No engine or GH files were changed.

## Caller trace and its limit

In render function `0x32114c`, the per-channel loop reaches `0x32137c`, which calls `0x32a6a4` with `x0=sp`, `x1=sp+0x88`, and `w2=[x19+0x10]`. The initial interpretation of those arguments as a color section and source-image vector was wrong. The independent mask-dispatch trace proves that raw `0x32a6a4` is the mask coefficient routine: it hard-gates levels below the configured threshold and attenuates selected coarser boundary coefficients by signed `trunc(coefficient * 3x3_occupancy / 9)`. Its `0x32b114` call is part of that mask stage. The nearby `0x32a4fc`/`0x32d224` functions construct and sample per-level mask images. Therefore the `0x32a6a4` call does not identify a color-image section builder or establish the color-pyramid source.

The actual color pyramid entry is `0x3297ec`. Its render-loop caller provides the converted Y wrapper at `sp+0xd8`, the resized Cb wrapper at `sp+0xc8`, and the resized Cr wrapper at `sp+0xb8` to section-building calls at `0x3213d8`, `0x321414`, and `0x3214dc`; crop/dimension arguments vary by plane. The two chroma wrappers are produced immediately beforehand by `0x11fb6c`, from the full-resolution Cb/Cr outputs at `sp+0x88` and `sp+0xa0`. Those full-resolution planes are outputs of `0x3a7d28` at `0x321204`. Thus the caller chain is closed from converter output wrappers to corresponding `0x3297ec` input wrappers, with chroma resize on Cb/Cr. The exact input data pointer/descriptor is read by `0x329d24` while initializing level zero.

The same render loop subsequently calls `0x323f2c` at `0x321398` with `x1=sp`, `w2=1`, and `x3=sp+0x88`; its later level-zero pass calls `0x323f2c` at `0x32147c` with `x1=sp`, `w2=0`, and the mask/coefficient vector in `x3=sp+0x88`. The merge's level-zero byte read uses `ldrb` then `sxtb` at `0x324640/0x324644`; higher levels use `ldrsh` at `0x324260`. This joins the color-section object passed to merge with the builder callsites; the caller join is static; the base-kernel differential below is separate from whole-builder verification.

## Bounded helper probe

The direct native probe is [color_section_zero_gate.py](../../../tools/photosphere/checkpoint181/color_section_zero_gate.py). Its filename is retained, but it is mask-stage evidence: it executes helper `0x32b114` with 9×2 descriptors and padded source/destination row strides. All samples matched: zero mask bytes clear the paired signed-16 destination to zero; nonzero mask bytes leave destination values unchanged. It does not probe the color-pyramid producer. Reproduce with:

```sh
python3 tools/photosphere/checkpoint181/color_section_zero_gate.py
```

## Color-pyramid residual arithmetic

Static disassembly identifies `0x3297ec` as the color-pyramid builder. Its body creates reduced levels through `0x3a4740` (via the tail branch at `0x3a3b48`) and uses `0x3269ac` for coarser residuals. At higher levels that routine subtracts a locally reconstructed predictor from signed-16 destination samples. At `0x326abc..0x326ae0`, its interior branch combines two signed-16 source samples using weights `0x7333` and `0x0ccd`, adds `4<<12` to the Q15 weighted sum without doubling, subtracts that value shifted logically right by15 from the unsigned16 destination read, and stores the low16 bits. Logical versus arithmetic shift changes a multiple of65536 after narrowing for negative sums; no clamp was proven in this branch. A two-sample branch at `0x326b48..0x326b68` subtracts `(a+b+1)>>1` from its destination. This is concrete evidence of signed-16 residual construction, but the higher-level helper has not been executed in this checkpoint.

The base-level path is directly verified. `0x3297ec` calls `0x325e50` for its base residual. Before that, its reduced predictor is represented in signed-16 Q7 scale: `0x3a3a8c` calls the reducer and then multiplies each 16-bit output sample by 128 (`shl #7`). The scalar base residual loop at `0x325f38..0x325f8c` computes, for two signed-16 predictor rows `a,b` and raw byte `p`:

```text
pred_q7 = (2 * (a*0x7333 + b*0x0ccd) + 0x8000) >> 16
pred_u8 = (pred_q7 + 127) >> 7
residual = clamp[-127,127](p - pred_u8)
```

`0x325e50` writes that signed residual in place to the base byte plane. Thus the merge's `sxtb` reads an already differenced signed byte; it does not imply a preceding `u8-128` chroma-center operation. The exact chroma resize representation and its centering remain separate questions.

The new [color_pyramid_residual_kernel.py](../../../tools/photosphere/checkpoint181/color_pyramid_residual_kernel.py) starts directly at the scalar base residual loop after wrapper/descriptor validation. Root review corrected the initial0x4000 base bias to0x8000 by reading325f6c (`add #8,lsl#12`). The initial six cases did not discriminate that bias. The expanded original-kernel probe adds12 specifically discriminating cases and128 seeded signed/extreme cases to those six, for146 cases, and uses the corrected expression above. This is a kernel differential, not a whole `0x3297ec` execution or proof of all row/edge branches.

`0x3297ec` calls `0x3a4740`, so the previously documented five-tap kernel is a shared reduction stage in this caller; the mask sampler at `0x32d224` remains separate. The caller trace joins the color-pyramid input wrappers to the `0x3a7d28` Y/Cb/Cr output wrappers, with chroma resizing before Cb/Cr enter the builder. The downsize algorithm still needs numeric tracing; `0x11fb6c` is a dispatcher and the parallel chroma track identifies `0x39e91c` as the downsize candidate. The signed-16 high-level residual branch still needs a bounded differential covering its coordinate phases and boundaries.

Root arithmetic review also removed an erroneous doubling from the static higher-level description:326acc MUL /326ad0 MADD is followed directly by326ad8 ADD0x4000 and326adc SUB withLSR15. The base-level path independently doubles at325f64 and adds0x8000 at325f6c. These are different instruction sequences; neither should be inferred by copying the other.
