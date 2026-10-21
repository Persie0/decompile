# Rotational flow: audited ELF probe findings

The private ELF at `research/native/liblightcycle.so` was SHA-256 verified as `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` before inspection. This note records static AArch64 observations and a bounded Unicorn run of the coordinator with controlled stubs; the binary was not run as an Android application.

## Established from the instruction path

- The relocation-backed `CameraRotationModel` vtable at raw VA `0x3fd398` maps `+0x10 -> 0xfd76c`, `+0x18 -> 0xfdcc0`, `+0x20 -> 0xfd9ac`, `+0x28 -> 0xfdbf0`, and `+0x30 -> 0xfdcb0`.
- `FUN_001ffc30` (raw `0xffc30`) performs the per-iteration sequence: model virtual `+0x10`, `FUN_001ffab0` sampling/compaction, model virtual `+0x18`, `FUN_001fff14` 3×1 solve, model virtual `+0x20` update, then a comparison against the model's `+0x28` value and `+0x30` threshold.
- `FUN_001fd9ac` constructs the rotation update using Rodrigues' formula with axis `(wx, -wy, -wz)`, consistent with the existing Rust `native_delta` convention.
- `FUN_001fdbf0` returns the Euclidean norm of the three-float vector supplied to it. `FUN_001fdcb0` returns float32 bits `0x3a83126f`, exactly `0.0010000000474974513` as f64-converted f32. The coordinator compares the update norm against this value after applying the update.
- `FUN_001ff7dc` samples image values bilinearly from four uint8 neighbors. It first requires projected coordinates strictly inside `1 < u < width-1`, `1 < v < height-1`; it converts coordinates with AArch64 `FCVTZS` (truncation toward zero), then weights the four pixels by the fractional x/y complements.
- `FUN_001ffab0` compacts only mask-valid rows, copies their preexisting three-float coefficients unchanged, and writes the sampled temporal intensity difference into the compacted values. There is no per-row weight multiply in this routine.
- `FUN_001fdcc0` builds the recovered three-column rotation Jacobian from float inputs. The exact row formula is already implemented and unit-tested in Rust.

## Stop-path control-flow detail

`FUN_001ffc30` starts its loop counter at zero. Each iteration applies the update and measures its norm. The raw branch at `0xffe9c` sends norm >= threshold to the increment block at `0xffdc0`. The strict-small path compares the current counter with the minimum field; `b.le` at `0xffea8` also targets `0xffdc0`, so every continued iteration increments the counter. The loop stops early only when `norm < threshold` and the current counter is greater than the minimum; otherwise it continues until the maximum count. The strict comparison and exact branch targets are confirmed by raw instruction bytes, Capstone, and the bounded Unicorn harness.

## Rust port status

The current model row and Rodrigues sign already match mapped behavior. The current Rust also has a residual-improvement early break and uses rounded target-gradient lookup; these behaviors remain distinct from the original and are not changed by this convergence correction.

Reproduce the raw probe with:

```sh
python3 research/rotational_flow/probe_flow.py research/native/liblightcycle.so --range sample:0xff7dc:0x2d0 --range solve:0xfff14:0x240
```

## Field initialization and bounded-loop interpretation

The constructor `FUN_001f327c` stores the 64-bit value from raw rodata VA `0x61778` (`0x0000003200000000`) at outer-object offset `+0x80` and stores integer `3` at `+0x88`. The optimizer passes `outer + 0x78` to `FUN_001ffc30` (raw `0xf44c8`), so the coordinator reads maximum `50` at subobject `+0x0c` and minimum `3` at `+0x10`.

The bounded Unicorn probe executes the original coordinator loop and original norm/threshold methods with stubs for model projection, row preparation, matrix solve, update, and scratch-vector handling. A sequence of four `0.002f` updates followed by `0.0005f` returns after five iterations. An all-`0.0005f` sequence also returns after five iterations; the first four small updates continue and increment the counter, and the fifth small update exits because the pre-increment counter is 4 > 3. Fifty consecutive `0.002f` updates hit the maximum and return false. These tests validate the native stop-control-flow only, not the model's image/update values.

The earlier isolated Ghidra export had an invalid PIC control-flow graph and misleading branch interpretation. `research/ghidra-analyzed/ffc30.c` is now an analyzed export consistent with the machine-code behavior. Raw Capstone branch targets and execution remain the source of truth.

## Constraint-gradient units and the analytic-pair regression

The raw disassembly in `native_gradient_path.asm` resolves the optical-flow gradient units. In `FUN_001ff1c8` (raw `0xff1c8`), the tracker first thresholds candidate image gradients with `abs(gx)+abs(gy) > threshold*16`. It later revisits selected integer pixel coordinates, loads the two gradient planes, divides each signed gradient value by the input scale `16.0`, then multiplies the x and y values by separate scalar focal parameters returned through the virtual call at raw `0xff510` (vtable offset `+0x28`). These values become the stored per-point constraint gradients. The adjacent coordinate conversion in `FUN_001fefdc` uses separate camera intrinsics for x and y: `(pixel_x-principal_x)/fx` and `-(pixel_y-principal_y)/fy`, with `z=-1` in the pinhole path. The row gradients therefore use focal-scaled image derivatives; raw pixel gradients divided by 16 alone are dimensionally incomplete.

The Rust port now computes `fx = width/(2*tan(hfov/2))` and `fy = height/(2*tan(vfov/2))` and scales each filtered gradient by its corresponding focal length after dividing by 16. On a deterministic 192x160 analytic image pair (HFOV 78°, VFOV 64°; a known 0.012-rad roll; 255 selected interior points), removing focal scaling changed the first-step photometric SSE from 454 to 139841 and the solver returned `None`. With focal scaling, the first candidate lowers SSE from 454 to 335 and the final estimate reduces angular error by about 38% from the identity initialization. The same pair with the vertical gradient negated raises SSE from 454 to 983, supporting the positive y-gradient convention used by the recovered row algebra.

The focal-pair meaning is now confirmed for the concrete linear camera implementation. Its relocation-backed vtable is at raw `0x40d540`: `+0x28` resolves to getter `0x330eb4`, which returns the pair at camera offsets `+0x0c/+0x10`; `+0x30` resolves to `0x330ebc`, returning `+0x1c/+0x20`. The constructor `FUN_00431954` initializes the first pair as positive `fx/fy` and the second as `cx/cy`. In `FUN_001ff1c8`, the returned `s0/s1` are applied directly to `gx/16` and `gy/16`, with no vertical sign negation. The adjacent camera-coordinate path fetches `cx/cy` from `+0x30`, then maps pixel y with `-(py-cy)/fy`; this sign belongs to ray coordinates and does not add a negative sign to the image-gradient coefficients. The gradient-filter path uses derivative coefficients `[-1,0,+1]` and symmetric smoothing `[3,10,3]`; the inspected `f5564` interior loop applies its one-dimensional coefficients in left-to-right correlation order, producing `p[i+1]-p[i-1]` for that derivative pass. The exact construction path for the vertical plane is not fully recovered, but the solver-side y coefficient sign is directly established by `ff1c8`.

The mixed-axis analytic case remains unresolved: truth `(0.002,-0.003,0.012)` on the same 192x160 scene had initial SSE 794 and a first candidate SSE 1047.93, so the current residual guard rejects it. This may reflect a remaining frame/Jacobian or gradient-freezing mismatch; it is not evidence for changing the verified positive focal/sign convention. No further solver correction is justified by this fixture alone. The focal getter trace is for the linear camera vtable and does not prove all non-linear/runtime camera-model implementations use identical `+0x28` semantics.

This is a synthetic pinhole regression for the newly verified focal-gradient scaling. It shows meaningful improvement rather than full convergence. It does not establish lens-corrected camera-model parity or prove the remaining local solver choices (rounded target-gradient lookup, residual-based candidate rejection, or iteration update ordering) match the native implementation.


## Checkpoint 178: frozen source gradient lifecycle

The next static trace through 0xf3848, 0xff1c8, 0xffc30 and 0xffab0 establishes that native source points/rays and focal-scaled gradient coefficients are retained, target intensities are sampled on subsequent iterations, and coefficients are compacted without being recomputed from target gradients. The optional 32.0 gradient divisor is not applied in mode0. The current independent solver's per-iteration target-gradient reads remain a verified lifecycle difference. Do not remove the residual guard or claim this alone fixes the mixed-axis case; [checkpoint178](google-camera-photosphere-checkpoint-178-continuation-audit.md) preserves the hypothesis and bounded numerical follow-up.
