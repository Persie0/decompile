# Checkpoint 206: multiband accumulation and byte-plane join

## Result

The formerly isolated signed-`i16` weighted block is inside the native multiband render path. `0x320058` dispatches the per-channel worker at `0x32114c` through blender vtable slot `+0x50`. That worker prepares a mask-pyramid descriptor with `0x32a6a4`, then calls `0x323f2c` for selectors 1, 0, and 2; selector 0 also passes through `0x323bc4`. The weighted sample block at `0x324f80` belongs to `0x323f2c`, so its mask-gated signed-plane update is used by the actual worker path, rather than being an unrelated helper.

The arithmetic does not apply a free production scale. At `0x323fc8` and `0x323fd0`, `0x323f2c` sets saved `s8` and `s9` to `1.0f`; the function does not write either register again. The enabled pixel path at `0x324fa8–0x324fe0` computes `q = (v * epsilon) * v`, then `(1 + q) / (1 + q)`, multiplies `v` by that ratio, and adds the result to the existing signed halfword. The numerator and denominator are the same finite float expression, so the ratio is exactly 1.0. The operation therefore reduces to a masked signed addition with native sentinel handling and saturation to `[-32767, 32767]`; it does not normalize multi-source weights. The output plane is the input-context view, the added sample comes from the selector-addressed parent-plane view, and a zero mask byte skips the sample update.

The same vtable identifies the three-plane output path: `+0x58` is collapse (`0x32169c`) and `+0x60` is byte-plane interleave (`0x321718`). An original-ARM64 Unicorn probe dispatches through that `+0x60` slot. It joins three padded grayscale planes, crops the inclusive source rectangle `[1,1,4,3]`, and writes the 12 triplets at the destination origin with a padded 19-byte row stride. Every output byte matches the independent expected interleave; source row padding is ignored, destination row padding remains `0xcc`, and no invalid access occurs.

## Evidence and reproduction

The pinned ELF is 4,286,776 bytes, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

- Vtable relocations: `0x40cff8 + 0x20 -> 0x320058`, `+0x50 -> 0x32114c`, `+0x58 -> 0x32169c`, and `+0x60 -> 0x321718`.
- `0x320058` dispatches `+0x50` at `0x32033c–0x320344` for each of three adjacent per-channel calls.
- `0x32114c` calls `0x323f2c` at `0x32139c` (selector 1), `0x321480` (selector 0), and `0x32152c` (selector 2). Checkpoint 201's mask-to-plane trace establishes the selector-specific parent view and the level-mask byte consumed in `0x323f2c`.
- `0x324f80–0x324fe0` skips zero mask, clears the `0x8000` empty sentinel in the destination halfword, skips a zero signed input, performs the float expression above, adds, clamps, and stores.
- `0x321718` checks equal plane dimensions and copies three source bytes in argument order to destination offsets 0, 1, and 2. Its input rectangle uses inclusive endpoints and its cropped output begins at the destination origin.

Run:

```sh
PYTHONPATH=/tmp/gcam206-python python3 decompile189/research/photosphere/checkpoint206/blend-channel-join-probe.py
```

The script hash-checks the ELF, validates the static render-to-accumulator and vtable joins, then executes the native join method in Unicorn. It writes the runtime result to the sibling JSON file.

## Production boundary

This closes the callsite ownership of the masked signed-`i16` addition and confirms the native byte-plane join footprint. It does **not** capture production plane pointers at collapse entry, prove what external caller invokes `+0x60` after collapse, or establish final YUV normalization. The byte join itself does no scaling or coefficient normalization. A full native render and final-output comparison remain the evidence needed before integrating these data paths into the RGB renderer.

A direct synthetic call to `0x323f2c` was attempted, but it did not reach the pixel update: its production context also carries packed per-level origin/extent vectors initialized by the upstream `0x32114c` path (`0x32a4fc`/`0x32a6a4`). The exploratory setup did not reproduce those records and is not counted as a dynamic accumulator result. The static callsite and instruction dataflow are hash-pinned; runtime accumulation/collapse pointer capture remains open.

The engine helper `weighted_accumulate_i16` can retain a scale parameter as a standalone numerical primitive, but this call path supplies the equivalent of `scale = 1.0`; values above 1.0 are not evidenced as production inputs. The production integration decision should therefore treat this path as masked additive accumulation, not as a license to introduce arbitrary blend-weight normalization.
