# Full-plane inverse-pyramid caller follow-up

Status: bounded signed-16 and byte reconstruction parity established for the tested descriptors; this does not claim production RGB parity.

## Inputs and descriptor diagnosis

- The private branch is `Persie0/decompile:research/photosphere-160-162` (head `39d0e53fe120ae7256dbc5f3d56de7ab8e13feb9`). Checkpoints 174 and 177 had direct oracles for the interior `FUN_0042da60` and wrapped edge stages; outer border behavior and byte reconstruction were open.
- The committed interior-only probe constructs 24-byte descriptors as `<QII4xI>` (data pointer, width, height, byte stride) and stores the image pointer at wrapper offset `+8`. That descriptor is insufficient for either full caller. `FUN_0042bf50` and `FUN_0042b438` copy the descriptor's 32-bit field at `+0x18` in `FUN_00327be0` and expect `0x80000010`. Without it, execution branches to the assertion path at `0x327c44` before segment enumeration or any interior-kernel call. Extending descriptors to 32 bytes with the required field resolves the abort. The value is recorded as an observed contract; its semantic label is unknown.
- Probes reject unknown imported calls and record the actual imported helpers used by the tested paths. Both report only `free`, `malloc`, and `memset`.

## Signed-16 upsample-add: `FUN_0042bf50`

`python3 research/blend_followup/direct_caller_probe.py` directly executes the pinned original and compares the full plane with the scalar phase reference. It passes **144 cases**: source widths/heights 2–5, both valid destination extents (`2N-2` and `2N-1`) in each dimension, padded row strides, moderate and signed-extreme inputs, and prefilled destinations. Destination padding sentinels remain unchanged. The 2×2 minimum and 3×3 interior cases pass; the probe observed 124 calls to `FUN_0042da60` across the complete sweep and clamp-order follow-ups.

The probe also resolves vertical saturation order. With all source samples `-32768`, a 2×2 source, and a destination initialized to `1`, the native output is `-32767`. It computes the raw vertical Q16 result, adds the existing destination, then clamps to `[-32767,32767]`. Clamping the interpolant before adding would produce the wrong value `-32766`. The scalar reference now models add-before-saturate and passes all 144 cases, including 2×2 and 3×3 all-`-32768` inputs with destination bases 1 and 1000.

## Signed-16-to-byte reconstruction: `FUN_0042b438`

`python3 research/blend_followup/direct_byte_probe.py` directly executes the byte path and compares all output pixels with the independent scalar oracle. It passes **144 cases** with the same 2–5 source dimensions, both output extents, padded strides, signed-extreme coefficients, and destination bytes including 128–255. The source descriptor uses int16 stride in bytes; the destination descriptor uses byte stride. Destination padding sentinels remain unchanged. The byte probe observes 128 calls to `FUN_0042d3d8`; imported helpers remain `free`, `malloc`, and `memset`.

The scalar oracle reconstructs the full signed coefficient plane, converts each coefficient with `(coefficient + 0x7f) >> 7`, interprets the preexisting byte as signed `int8_t`, adds, and clamps to `[0,255]`. A dedicated 3×4 constant-coefficient sweep for `0`, `1`, `-127`, and `-128` across both width and height extents confirms the rounding boundary and signed base behavior. For a base row `[0,1,127,128,255,…]`, the outputs are respectively `[0,1,127,0,0,…]`, `[1,2,128,0,0,…]`, `[0,1,127,0,0,…]`, and `[0,0,126,0,0,…]`; this exercises the `+0x7f` threshold and signed interpretation directly. The general differential cases exercise distinct top/bottom and interior phase inputs.

Both probes verify ELF SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. `python3 research/blend_followup/scalar_reference.py` passes its arithmetic checks.

## Findings and limits

The two outer callers match the complete plane-level scalar references over these synthetic cases, including outer border phases, minimum valid dimensions, both partial extents, signed saturation/byte conversion, accumulation, and padded strides. This establishes only these native reconstruction kernels. It does not establish forward-pyramid construction, YUV-plane mapping, alternate-mode two-pass edge integration, renderer mask behavior, or end-to-end RGB/JPEG parity.
