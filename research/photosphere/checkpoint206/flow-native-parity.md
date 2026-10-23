# Checkpoint 206: global-flow acceptance and target sampling

## Result

The original global-flow solver has no per-iteration residual-improvement guard. After solving an update and applying it through the `CameraRotationModel` update virtual, the solver tests the update norm against the model's `0.001f` threshold and applies the recovered minimum-iteration gate. The current `engine189/src/alignment.rs::refine_camera_rotation_model` adds an extra rule: it rejects and stops on any candidate whose sampled intensity residual is not strictly lower, then returns a result only if the final residual beats the initial residual. That policy has no matching branch in the original loop and can discard updates the original keeps.

Target *intensity* lookup is bilinear. The target projected coordinate is converted to a signed integer with `FCVTZS` (round toward zero) to choose the 2×2 cell origin, and the fractional parts weight the four neighboring grayscale bytes. This does not prove nearest-pixel target-gradient lookup: the sampled bytes in this function are grayscale intensity values, and this trace does not locate the producer/accessor for the flow gradient arrays at fractional projected coordinates. Therefore do not replace the current rounded gradient lookup on this evidence alone.

## Native control-flow evidence

Pinned original library: `decompile189/research/native/liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

In raw VA `0xffd90..0xffec8` (`GlobalFlowSolver` loop):

- `0xffdd0..0xffe04` projects the flow points, validates/sample-compacts usable points, computes the model Jacobian, and forms the update.
- `0xffe2c..0xffe3c` applies the solved update and constructs the next state.
- `0xffe70..0xffe80` invokes model virtual `+0x28`; `0xffe84..0xffe94` invokes model virtual `+0x30`.
- The sole post-update scalar comparison in the loop is `FCMP s8,s0` at `0xffe98`, followed by the loop/stop branches at `0xffe9c..0xffebc`. There is no old-vs-new photometric-error comparison in this loop.

The concrete `CameraRotationModel` vtable evidence identifies `+0x28 → FUN_001fdbf0`, which computes `sqrt(x*x + y*y + z*z)` for the three-component update vector, and `+0x30 → FUN_001fdcb0`, which returns float `0.001`. Thus the comparison at `0xffe98` is an update-norm convergence test. Its minimum-iteration control is applied before leaving early; checkpoint 173 independently recovered that the first small-step exit is update 5 and the loop maximum is 50 in the analyzed configuration.

In raw VA `0xff7dc..0xffa84` (`FUN_001ff7dc`, the per-point projection/sample helper), `FCVTZS w10,s0` and `FCVTZS w12,s1` at `0xff9c4/0xff9cc` produce the bilinear-cell integer origin. Fractional remainders are computed at `0xffa14/0xffa1c`; four adjacent bytes are loaded at `0xffa24/0xffa34/0xffa3c/0xffa60`, weighted, and the resulting grayscale sample is stored at `0xffa7c`. This is direct instruction evidence for truncation plus bilinear intensity sampling.

Run `python3 decompile189/research/photosphere/checkpoint206/flow-native-inspect.py` to verify the ELF pin and these selected disassembly facts. The probe is static; it does not execute native flow.

The additional `flow-native-loop-probe.py` runs the original loop body from raw `0xffdd0` in Unicorn with projection, point-validation, Jacobian, linear-solve, vector setup, and CameraRotationModel callbacks stubbed. It verifies the machine-code control flow returns true after **5** zero-norm updates (`min=3`, strict threshold `norm < 0.001`) and false after **50** large-norm updates exhaust the configured maximum. This confirms the boolean semantics at the solver boundary, independently of a decompiler reading. It is a control-flow fixture, not a numeric flow solve.

## Caller boundary

An instruction-level scan of executable `PT_LOAD` segments finds **zero direct `BL`/`B` branches** to raw `0xffc30`, zero dynamic relocations with addend `0xffc30`, and no literal 32/64-bit code-pointer occurrence. The surrounding tracker at `0xf3848` directly calls the flow-constraint builder at `0xff1c8`; that is a distinct function and does not establish a call to the solver. The inspected artifact therefore does not expose a direct call edge from `GlobalFlowSolver` to a higher-level residual acceptance test. I cannot close whether an indirect/directly synthesized caller uses the returned boolean or applies a separate objective guard; the solver-level return behavior is proved, the caller-side postcondition is not. Do not interpret the zero direct-reference scan as proof that the solver is unused.

## Minimal production change

In `refine_camera_rotation_model`, remove only the photometric-improvement acceptance rule. Continue to reject non-finite/undersampled/numerically unsafe updates, apply each otherwise-valid solved candidate, and stop through the existing update-norm/minimum-iteration rule. Do not use `candidate_error < best_error` to reject a step or require `best_error < initial_error` for the returned candidate. For example, retain the error/count evaluation only as a finite/sample-count check, then assign the candidate unconditionally:

```rust
// Convert the native solver vector into the engine's public +Z basis.
let public_delta = Vector3::new(-delta.x, delta.y, -delta.z);
rotation = UnitQuaternion::from_scaled_axis(public_delta) * rotation;
if camera_rotation_flow_should_stop(iteration + 1, norm) {
    return Some(rotation);
}
```

This must accompany removal of the residual-improvement veto. The native loop returns false when it exhausts its maximum iteration count; its success path is a below-threshold update after the minimum-iteration gate. Keep separate insufficient-sample/numerical-failure guards. The caller-level postcondition remains unresolved because no call edge was recovered, and composition order for noncommuting updates plus fractional-coordinate gradient lookup remain open. See the new [axis/frame debug](flow-debug-axis-frame.md) for the original `D=diag(1,1,-1)` conversion and fixture iteration trace. The norm cap is not changed by this proposal.

## Scope and limits

Proof: the original solver loop has only update-norm comparison after an update; the model methods resolve to vector norm and `0.001f`; target intensity is bilinear with truncated integer cell origins. Inference: because the port's residual-improvement branch has no native counterpart, removing that branch is the smallest parity correction. Unknown: exact target-gradient lookup at fractional coordinates; relationship of the original solver success boolean to later pose acceptance; stock-device trajectory parity. No application source was edited and no suite was run.
