# Native flow update basis: Update followed by Project

## Result

The effective basis conversion is confirmed through the original `CameraRotationModel` callbacks, not inferred from the stored matrix alone. The native update vector `d=(dx,dy,dz)` builds a flat 3x3 matrix using axis `q=(dx,-dy,-dz)`. For a mixed update `(.01,.02,.03)`, `+0x20` writes row-major matrix `M`. Calling the original `+0x10` projection with that state and native rays shows its effective action is `Mᵀ` on each ray. Thus the output equals the active native rotation `R(q)`.

Native rays use `q_ray=D p_public`, where `D=diag(1,1,-1)` and `p_public` is a +Z ray. Conjugating the active native rotation into the public frame gives `D R(q) D`; its public axial rotation vector is `det(D)Dq=(-dx,+dy,-dz)`. This independently confirms the proposed public update conversion, including all three signs, at the original Update→Project boundary.

## Direct fixture

`flow-basis-native-probe.py` runs raw ELF `+0x20` (`0xfd9ac`) and then raw ELF `+0x10` (`0xfd76c`) under Unicorn. It uses a 3-ray batch because Project validates a 3x3 state matrix. For the first native ray `(.2,.3,-1)`, the mixed-update output is `(.22898325,.30352911,-.99269164)`, matching `Mᵀ ray` and differing from `M ray`. The subsequent native projection is `(.23066907,-.30576375)`, which matches `(x/-z,y/z)`. The Z-only case provides an additional noncommuting-axis-independent check. Full machine output, including matrix and all three transformed/projected rays, is in `flow-basis-native-results.json`.

The fixture passes these ABI objects to Project: `x1` is the updated 3x3 state descriptor; `x2` is the source native 3xN ray descriptor; the model's `+8` field is its 3xN transformed-ray output descriptor (with N at `+0x18`); `x3` is the projected point vector. This layout was resolved from the callback checks and stores. An earlier draft had the input and state descriptors reversed and produced zero/NaN output; that run is not used as evidence.

The original arithmetic and callback bodies execute in the probe. The harness supplies `sincosf`, allocation/free, memory-fill, and mutex stubs for Unicorn's single-threaded environment; these imports do not determine the matrix or projection values. The ELF is pinned by SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Proven facts and remaining limit

- Raw `0xfd9ac` negates `dy,dz` when forming the axis, and its row-major result is the transpose of standard active Rodrigues `R(dx,-dy,-dz)`.
- Raw `0xfd76c` passes the updated state and native rays through the matrix helper; the resulting transformed rays demonstrate `Mᵀ ray`.
- Raw projection divides x by `-z` and y by `z`.
- Consequently, the native-to-public axial-vector map is `(-dx,+dy,-dz)` for public +Z rays.
- This fixture does not exercise the complete image optimizer, camera-ray construction, or noncommuting accumulated pose order. Those remain outside this focused callback parity claim.

Run from the workspace root:

```sh
PYTHONPATH=/tmp/gcam206-python python decompile189/research/photosphere/checkpoint206/flow-basis-native-probe.py
```
