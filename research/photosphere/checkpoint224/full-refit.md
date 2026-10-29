# Checkpoint 224 — original complete RANSAC refitter executed

Date: 2026-10-29. Target: GCam 8.8.225.510547499.09,
`liblightcycle.so` SHA-256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## New evidence

The public [Playground disassembly run](https://github.com/Persie0/Playground/actions/runs/40811003883)
recovered all ARM64 instructions `0x30f588–0x30f85c` from the pinned
original ELF (APK SHA-256
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`).
The complete native refit was then **executed**, not merely inferred, by
[Playground run 40811275249](https://github.com/Persie0/Playground/actions/runs/40811275249)
using Unicorn 2.1.4, first/second 3-float ray arrays in native vector
descriptors and a nine-float output owner. All five bounded calls returned
success and valid finite 3x3 output matrices with determinants near +1.

The retained [original output words](native-full-refit.json) cover identity,
quarter-turn, a four-degree conflicting correspondence producing a two-degree
compromise, unequal-length rays and a nonsymmetric four-pair set. The probe
source is saved under `PhotosphereCleanroom/tools/native_ransac_full_refit_probe.py`
on its checkpoint224 branch, with the sha-pinned library requirement.
The original ARM values are recorded as unsigned integer **f32 bits** so
later ports can detect even one-ULP differences.

## Rotation construction

- Entry `0x30f588` validates the input vector lengths, and
  `0x30f5d8–0x30f674` accumulates nine binary32 values in support-row order.
- Those nine floats are stored as column-major `second * firstᵀ`;
  the SVD at `0x31082c` consumes them as row-major `first * secondᵀ`.
  Reusing a host row-major `second * firstᵀ` without transposition is wrong.
- Native calls the same binary32 3x3 SVD already bounded by checkpoint222.
  It forms determinants of U and V, conditionally negates U's third column,
  then emits the nine entries of `V * Uᵀ` in row-major form
  (`0x30f6c8–0x30f800`).
- The refitter does **not** visibly use the pairwise candidate model's
  `abs(det(R)-1) <= 1e-5` rejection gate.
- `0x30f804–0x30f818` returns the input lengths-equal result after
  writing the matrix.

## Limits

These are controlled original-code executions, but not a full
`0x30f860` RANSAC execution, a real camera-session sample population or
a physical-device comparison. The original sampler/seed, accepted inlier
mask, called refit flag, nonfinite behavior and integration with calibrated
source-camera projection remain open.

The app's **experimental** new refit helper is being compared directly
against these exact native fixtures before any production selection.
Do not claim port equality or merge before its Rust oracle test passes.
