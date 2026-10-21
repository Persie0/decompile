# Rotational flow: audited ELF probe findings

The private ELF at `research/native/liblightcycle.so` was SHA-256 verified as `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` before inspection. This note records static AArch64 observations only; the binary was not executed.

## Established from the instruction path

- The relocation-backed `CameraRotationModel` vtable at raw VA `0x3fd398` maps `+0x10 -> 0xfd76c`, `+0x18 -> 0xfdcc0`, `+0x20 -> 0xfd9ac`, `+0x28 -> 0xfdbf0`, and `+0x30 -> 0xfdcb0`.
- `FUN_001ffc30` (raw `0xffc30`) performs the per-iteration sequence: model virtual `+0x10`, `FUN_001ffab0` sampling/compaction, model virtual `+0x18`, `FUN_001fff14` 3×1 solve, model virtual `+0x20` update, then a comparison against the model's `+0x28` value and `+0x30` threshold.
- `FUN_001fd9ac` constructs the rotation update using Rodrigues' formula with axis `(wx, -wy, -wz)`, consistent with the existing Rust `native_delta` convention.
- `FUN_001fdbf0` returns the Euclidean norm of the three-float vector supplied to it. `FUN_001fdcb0` returns float32 bits `0x3a83126f`, exactly `0.0010000000474974513` as f64-converted f32. The coordinator compares the update norm against this value after applying the update.
- `FUN_001ff7dc` samples image values bilinearly from four uint8 neighbors. It first requires projected coordinates strictly inside `1 < u < width-1`, `1 < v < height-1`; it converts coordinates with AArch64 `FCVTZS` (truncation toward zero), then weights the four pixels by the fractional x/y complements.
- `FUN_001ffab0` compacts only mask-valid rows, copies their preexisting three-float coefficients unchanged, and writes the sampled temporal intensity difference into the compacted values. There is no per-row weight multiply in this routine.
- `FUN_001fdcc0` builds the recovered three-column rotation Jacobian from float inputs. The exact row formula is already implemented and unit-tested in Rust.

## Stop-path control-flow detail

`FUN_001ffc30` initializes its local counter `w22` to zero before its first iteration. Every iteration applies the update before measuring the vector norm. If the norm is `>= 0.0010000000474974513`, it increments `w22`, then checks the maximum field at solver `+0x0c`. If the norm is below the threshold, it does not increment `w22`; it loops again only while `w22 <= [solver+0x10]`, otherwise returns with success determined by `w22 < max`.

That is the exact branch shape, but the source-level meaning of the second field and whether another caller initializes/adjusts these fields remains to be confirmed in the focused Ghidra read. I did not change Rust convergence behavior based on the threshold literal alone. In particular, the branch should not yet be paraphrased as a simple “minimum N total iterations” policy.

## Rust port status

No production code changes were made. The current model row and Rodrigues sign already match mapped behavior. Candidate gradient interpolation/scaling and exact stop-counter semantics still need end-to-end argument tracing and the Ghidra decompilation. Existing Rust uses rounded target-gradient lookup and a different residual-improvement early break; whether either is a safe replacement depends on that remaining evidence and an image-level regression.

Reproduce the raw probe with:

```sh
python3 research/rotational_flow/probe_flow.py research/native/liblightcycle.so --range sample:0xff7dc:0x2d0 --range solve:0xfff14:0x240
```
