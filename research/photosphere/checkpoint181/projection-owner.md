# Checkpoint 181: active projection owner join

## Result

The requested join is still **unproven**. The pinned ELF proves that `ResetForPhotoSphereCapture` calls the common reset helper with capture ID `0`, and that the reset path forwards that ID into the generic session-builder factory. `FinishCapture`, however, obtains its projection-mode value by calling virtual `+0x98` on the object currently loaded from global `0x4170d0`, then virtual `+0x70` on the returned object. I did not find a concrete ownership/store path showing that this returned object is the mode-bearing object initialized by the reset call. Therefore the active output projection ID and resulting collapse kernel must remain conditional; do not infer ID `0` from the reset call alone.

## Native evidence

All disassembly below is for `research/native/liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` (4,286,776 bytes). Reproduce the bounded trace with `python3 tools/photosphere/checkpoint181/projection_owner_trace.py`.

- At Ghidra `0x001edc58..0x001edc60`, the Photo Sphere reset wrapper sets `w0=0` and calls shared helper `0x000ed84c`.
- In `0x000ed84c`, the mode argument is saved from `w0`; the common path later sets `w1=0` and calls the session-builder object's virtual `+0x10` at `0x000ed920..0x000ed924`. The builder's returned object is stored in a global at `0x000ed928..0x000ed938` whose address is derived from `0x412030`, not `0x4170d0`.
- The builder factory at Ghidra `0x0020f310` preserves its first argument as `w27`, calls `0x0011ccf4` and then `0x0011a204` with `w0=w27`. The `0x0011a204` constructor allocates an object with vptr `0x3fdb10`; the relative vtable slot at `0x3fdb80` targets `0x0011be20`. In this constructor the saved first argument `w21` is stored at object `+0x98` (`0x0021a2bc..0x0021a2c0`), while object `+8` is initialized from the 64-bit value loaded from the constructor's `x19` input (`0x0021a250..0x0021a26c`). The `+0x70` target at `0x0011be20` returns the low 32 bits of `[this+8]`. This local constructor/getter pair does not itself establish that the value returned by FinishCapture's `+0x98 → +0x70` chain is the reset ID.
- FinishCapture at Ghidra `0x001ee3f4..0x001ee414` loads the object pointer from global `0x4170d0`, invokes its vtable `+0x98`, then invokes the returned object's vtable `+0x70`. It passes that result to projection factory `0x001189d8` at `0x001ee428..0x001ee438` (the surrounding code saves the result at stack `+0xec`). The projection factory's six-ID mapping and the output-camera `+0x48` constants are already described in checkpoint 180.

The reset path and FinishCapture path thus share a known semantic notion of capture/projection ID, but the static dataflow/lifetime edge between the reset-created session object and the `0x4170d0` object's `+0x98` result is absent from the bounded trace. In particular, `0x4170d0` is read by FinishCapture and cleared later at `0x001ee51c..0x001ee524`; the reset helper's traced new-object store is to a different global slot. No runtime session execution was performed.

## Consequence for the collapse claim

If the mode returned by the `0x4170d0 +0x98` callback is capture ID `0`, the projection factory selects the ID-0 equirectangular family and its concrete camera `+0x48` getter returns `1`; the blender dispatch then selects `FUN_0042cb18` as documented in checkpoint 180. This checkpoint does not establish that antecedent for the active Photo Sphere FinishCapture. Keep the result conditional and do not use renderer configuration `+0x34 == 2` as a substitute for projection ID `2`.
