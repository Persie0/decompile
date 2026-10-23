# Flow debug: native projection confirms the coordinate-basis correction

## Diagnosis

The removed residual-improvement guard exposed an update-frame mismatch in `engine189/src/alignment.rs`. The analytic 0.012-rad Z-rotation fixture diverges under the old mapping, while `(-dx,+dy,-dz)` reduces residual each iteration and reaches the native strict step threshold on update 5. Direct execution of the original Update and Project methods now closes the native matrix action and confirms this conversion from the native solver increment into the public `+Z` quaternion frame.

## Original coordinate and update evidence

- Raw `0xfefdc` (`FUN_001fefdc`) constructs the ordinary native ray from a pixel as `q=(dx/fx, -dy/fy, -1)`. The engine's public ray is `p=(dx/fx, -dy/fy, +1)`. Thus `q = D p`, where `D=diag(1,1,-1)`.
- Raw `0xfd76c` (`CameraRotationModel` virtual `+0x10`) projects native rays with x component divided by `-z` and y component divided by `z`, consistent with this negative-Z camera frame.
- Raw `0xfd9ac` (`CameraRotationModel` virtual `+0x20`) uses `FNEG` on the second and third input components before forming a row-major 3×3 array (raw `0xfdacc..0xfdb74`). Direct execution for delta `(.01,.02,.03)` produces `M=R(q)^T`, where `q=(dx,-dy,-dz)`.
- The original Project method (`+0x10`) treats x1 as the updated 3×3 state, x2 as stored 3×N native rays, and `this+8` as the 3×N transformed-ray output. For the first input ray `(.2,.3,-1)`, it outputs `(.22898325,.30352911,-.99269164)`, which equals `M^T ray=R(q)ray`, not `M ray`. Thus the native effective column-vector action is `R(q)`.
- Native rays are `q_native=D p_public`, `D=diag(1,1,-1)`. Conjugating `R(q)` through this reflection yields the public axial rotation `det(D)Dq=(-dx,+dy,-dz)`. This matches the corrected Rust mapping.
- The native gradient preprocessor at raw `0xf3848` (Ghidra `0x1f3848`) uses derivative `[-1,0,1]` horizontally and vertically, with no sign negation in either resulting plane. Therefore native `Gy` is positive in image-down coordinates. The exact flow row recovered from raw `0xfdcc0` (Ghidra `0x1fdcc0`) matches the port's row formula when its y coordinate is the normalized image-up coordinate and the raw image-down gradient is passed unchanged; no gradient sign change is indicated by this regression.

## Controlled fixture trace

`flow-debug-rotation.py` reproduces the Rust test pattern (192×160 analytic grayscale image, 78°×64° FOV, truth `Rz(0.012)`, the same selected grid, native integer 3-tap gradients, focal scaling, row equations, normal equations and strict `<0.0010000000474974513` stop threshold). It prints per-iteration step norm, sampled residual, resulting rotation vector, and angular error against truth.

| Update mapping in public +Z basis | Iterations | Error behavior | Final angular error |
| --- | ---: | --- | ---: |
| Existing `(dx,-dy,-dz)` with improvement guard | 3 accepted | sampled error 1.780 → 1.314 → 1.047 → 0.997; next candidate worsens and is rejected | 0.00674 rad |
| Existing `(dx,-dy,-dz)` without improvement guard | 50, exhausted | sampled error starts rising after update 3; rotation diverges | 0.90677 rad |
| Basis-converted `(-dx,+dy,-dz)` without improvement guard | 5, converged | sampled error 1.780 → 1.287 → 0.943 → 0.697 → 0.522 → 0.397 | 0.00505 rad |

The corrected result satisfies the test's `< 0.7 × 0.012 = 0.0084 rad` criterion and crosses the recovered native step threshold after the fifth update. This remains a clean-room reproduction of the analytic fixture, not the full native image solver. `flow-basis-native-probe.py` separately executes the original Update and Project machine code and verifies the matrix action used in the basis derivation. `flow-native-loop-probe.py` executes the native loop control flow and verifies the five-update threshold exit.

## Minimal production patch proposal

The fixture supports changing the conversion from the solved update into the public quaternion frame to:

```rust
let public_delta = Vector3::new(-delta.x, delta.y, -delta.z);
let norm = delta.norm(); // threshold is on the native increment magnitude
let candidate = UnitQuaternion::from_scaled_axis(public_delta) * rotation;
```

The norm is invariant to this sign conversion, so the original loop threshold remains unchanged. The analytic test is a pure Z rotation, so it does not identify left- versus right-composition for noncommuting updates; that order should remain pinned to existing rotation-model evidence or be separately tested before claiming general trajectory parity. Fractional target-gradient sampling also remains unresolved.

## Validation

Run `python3 decompile189/research/photosphere/checkpoint206/flow-debug-rotation.py` for the numeric trace and `python3 decompile189/research/photosphere/checkpoint206/flow-native-inspect.py` plus `flow-native-loop-probe.py` for the pinned ELF instruction/control-flow checks. No application source or test was changed in this investigation; no broad suite was run.
