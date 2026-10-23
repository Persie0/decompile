# Checkpoint 181: flow sampler / constraint-lifetime boundary

Research-only inspection of `research/native/liblightcycle.so`, pinned SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` (4,286,776 bytes). No engine or GitHub files were changed.

## What the native sampler consumes and compacts

`FUN_001ffab0` (`0xffab0`) invokes `FUN_001ff7dc` first. Its sampler arguments are assembled as `x4 = this+0xa8` and `x5 = this+0x48`, with the projected-point arguments forwarded from the caller. It then uses the returned `w22` as the candidate count and grows the output point vector to `3*n` floats and the residual vector to `n` floats. The per-candidate loop checks the `this+0xa8` mask; only mask-nonzero entries are retained.

For each retained original index `i`, ffab0 copies the corresponding 8-byte source constraint/coefficient handle from the input descriptor at `x20+0x18` into the compact output handle vector. It copies one projected/current 3-float point from the point stream (12-byte stride), and writes one temporal residual as `target_sample[i] - source_sample[i]`. Thus sample rejection compacts the current projected point and sampled residual while preserving the original source coefficient handle; it does not recompute source gradients. The assignment order in the loop is visible at `0xffbc0–0xffc08`. This is the lifecycle relationship needed to interpret the fdcc0 input arrays; it does not by itself establish how the opaque handle vector is later dereferenced by the model virtual method.

## Executable boundary probe

`tools/photosphere/checkpoint181/flow_sampler_boundary.py` hash-checks the pinned ELF and executes raw `0xffab0` in Unicorn with zero candidate rows and pre-sized descriptors. It reaches `ff7dc` but cannot return: the first attempted sampler virtual call is through the image accessor's vtable slot `+0x28` (at `0xff8ac–0xff8b0`); the companion call uses `+0x30` at `0xff8c4–0xff8c8`. In the fixture the sampler subobject at `this+0x48` has no valid native vptr, so execution enters an unmapped/non-code target and stops at PC `0x4161f8`. Zero sample counts do not bypass the accessor calls. Captured output is `research/photosphere/checkpoint181/flow-sampler-boundary.txt`.

This is an explicit setup boundary, not a completed tiny-image sample. A valid fixture must supply the native image-accessor vtable/object ABI for both `this+0x48` and `this+0xa8`, including meaningful `+0x28`/`+0x30` implementations and ff7dc's inherited image-view descriptor. The available research notes identify the sampler geometry (strict one-pixel inner border, bilinear intensity and per-sample 0/1 mask), but do not specify that concrete accessor layout. No residual vector value is claimed from this failed call. The source/target lifetime result above is recovered directly from ffab0's native copy/subtract instructions.

Run the boundary probe with:

```sh
python3 tools/photosphere/checkpoint181/flow_sampler_boundary.py
```

The numerical `fdcc0` one-row fixture from checkpoint 180 remains independent; this checkpoint does not rerun its algebra or claim end-to-end optimizer parity.
