# Checkpoint 180: native optical-flow equation and objective

Research-only inspection of the pinned ELF `research/native/liblightcycle.so` (4,286,776 bytes; SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`). No engine or GitHub files were changed.

## Recovered data path and units

At raw VA `0xff1c8`, `FUN_001ff1c8` selects integer image coordinates using `abs(gx)+abs(gy) > threshold*16`, then passes those pixels to `FUN_001fefdc` to construct source camera rays. The pinhole ray path uses `x=(px-cx)/fx`, `y=-(py-cy)/fy`, `z=-1`; another mode dispatches through a camera pixel-to-ray virtual method. The selected source gradient samples are divided by `16.0f` and multiplied by the positive `fx` and `fy` returned via virtual slot `+0x28`. The resulting two coefficients are frozen in the source constraint set. `FUN_001ffab0` later samples target intensity and compacts it with those coefficients; it does not sample target gradients.

At raw VA `0xfdcc0`, `FUN_001fdcc0` validates matching row counts for the ray, residual, and gradient arrays, then emits one 3-float equation row per retained sample and one right-hand-side value. In the register/data order visible in the loop, its row is:

```text
A0 = gy*(-1-y*y) + x*y*gx - y*It
A1 = gx*(1+x*x) - x*y*gy - x*It
A2 = y*gx + x*gy
b  = -It
```

`It` is the compacted temporal difference `target_intensity - source_intensity` from the preceding sampling step. The solver therefore receives the linear least-squares system `A*delta ≈ b`. A mathematical normal-equation view is `H=AᵀA`, `g=Aᵀb`, and `H*delta=g`; this describes the fixture below and does not assert that the native 3x1 solver internally forms H rather than using another least-squares method.

The `It` terms inside `A0/A1` are present in the native instructions (`ldr` residual followed by `fsub` from the first two coefficients); they are part of the recovered system. They are not equivalent to the simpler image-gradient-times-rotation-Jacobian row. The existing Rust helper `camera_rotation_flow_row` carries these terms, but Rust currently obtains gradients from the target plane at rounded warped coordinates, whereas native rows carry source-plane coefficients. Thus there are two distinct parity questions: row algebra (now confirmed equal) and coefficient lifecycle/coordinate fields (still different in Rust).

## Objective/update implication

The native coordinator calls projection, target sample/compact, equation construction, 3x1 solve, and rotation update in that order. The recovered stop condition checks update norm and configured iteration bounds after applying an update. No residual-SSE candidate comparison appears in that path. The Rust helper currently evaluates full warped photometric SSE for a candidate and rejects the step when it does not improve the stored best SSE. That acceptance policy is a separate, confirmed objective/control-flow mismatch; it should not be inferred from the presence of `A` and `b` in native code. The native solve minimizes its current linearized row system, while the Rust guard compares a separate nonlinear sampled-image objective.

## Direct bounded native execution

`tools/photosphere/checkpoint180/flow_fdcc0_unicorn.py` maps the hash-guarded original ELF and executes raw `0xfdcc0` directly in Unicorn. It supplies a single valid source ray, its frozen gradient pair, a nonzero target-minus-source residual, and pre-sized output descriptors (`1×3` A and `1×1` b). Since the one-row output path avoids allocation, no native import hooks or substitutes are used; the probe fails closed if execution leaves the ELF or does not return to its sentinel. The original routine emitted:

```text
native fdcc0 row = 0.634339988 1.26997995 -0.602999985
native fdcc0 b = -0.219999999
formula expected = 0.63434 1.26998 -0.603 b=-0.22
absolute row errors = 1.18e-08 4.62e-08 1.48e-08 b=1.19e-09
```

The tested input was ray `(0.37,-0.29,-1)`, source coefficients `(1.25,-0.65)`, and `It=0.22`. This is direct numeric confirmation of one nonzero-residual row, including the `-y*It` and `-x*It` terms and the `b=-It` sign, at native float32 precision. The saved full output is `research/photosphere/checkpoint180/flow_fdcc0_unicorn.txt`. Run it with:

```sh
python3 tools/photosphere/checkpoint180/flow_fdcc0_unicorn.py
```

## Bounded equation fixture

`tools/photosphere/checkpoint180/flow_equation_probe.py` evaluates the decoded row algebra on four deterministic normalized points, source-frozen gradient pairs, and signed residuals. It prints `A`, `H=AᵀA`, `g=Aᵀb`, the least-squares delta, and linearized SSE. The same fixture with the residual-dependent terms omitted gives a different normal matrix and update:

| Row interpretation | Δx | Δy | Δz | Linearized SSE |
|---|---:|---:|---:|---:|
| Native `fdcc0` row | 0.067111078476 | -0.026809050439 | 0.388483541996 | 0.00292773700848 |
| Gradient-only comparison | 0.067995742884 | -0.026275194600 | 0.383906085737 | 0.00306281195978 |

Run the equation fixture with:

```sh
python3 tools/photosphere/checkpoint180/flow_equation_probe.py
```

The output is in `research/photosphere/checkpoint180/flow_equation_probe.txt`. `tools/photosphere/checkpoint180/flow_disasm.py` regenerates the bounded Capstone listing at `research/photosphere/checkpoint180/flow_disasm.txt` for `0xfdcc0` and `0xff1c8`.

## Limits and next test

This validates the equation assembly for one supplied row; it does not execute multi-row compaction, the 3x1 optimizer, or end-to-end Android image parity. The coordinate array passed into `fdcc0` is a projected/current ray field; the exact `ffab0` storage descriptor mapping for each compacted array should be checked before claiming all fields are source-fixed or current-pose values. Separately, removing Rust's residual-improvement guard would be a production behavior change and is not justified by this research probe alone.
