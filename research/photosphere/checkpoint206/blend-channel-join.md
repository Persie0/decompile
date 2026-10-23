# Checkpoint 206: multiband accumulation and byte-plane join

**Correction from checkpoint207:** the owner offset, store direction and unit-gain conclusions below are superseded where indicated. Complete original builder/accumulation/collapse calls now succeed; the selected canvas receives contributions and s9 can change. See [checkpoint207](../../../docs/photosphere/google-camera-photosphere-checkpoint-207-retained-flow-and-blend-owner.md).

## Result

The formerly isolated signed-`i16` weighted block is inside the native multiband render path. `0x320058` dispatches the per-channel worker at `0x32114c` through blender vtable slot `+0x50`. That worker prepares a mask-pyramid descriptor with `0x32a6a4`, then calls `0x323f2c` for selectors 1, 0, and 2; selector 0 also passes through `0x323bc4`. The weighted sample block at `0x324f80` belongs to `0x323f2c`, so its mask-gated signed-plane update is used by the actual worker path, rather than being an unrelated helper.

Corrected checkpoint207 dataflow: s8 and s9 initialize to1, but s9 is updated at0x3250e4 from two positive coefficient medians when both eligible vectors contain at least256 halfwords. It is clamped to[1,2.5] at0x325100..0x325118. The signed contribution uses q=(v*epsilon)*v and (s9+q)/(1+q), followed by native truncation/saturation and mask/sentinel handling. Original complete calls record2.3836476802825928 and both clamps. Source context remains unchanged; contributions go into the selected parent canvas. The earlier always-unit and opposite store-direction interpretations were wrong.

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

The checkpoint206 synthetic call failed before pixel updates. Checkpoint207 corrects the parent-base arithmetic: selector1 is parent+0xd8, and the old setup subtracted an extra0x50. With the right pointer, two original builders, complete0x323f2c and normal0x32b348 collapse all succeed with zero origins/phase/scratch records in the measured zero-origin examples. This does not establish real seam-mask or YUV channel provenance.

The engine helper weighted_accumulate_i16 retains its scale parameter: native complete-call evidence now proves non-unit inputs. Actual session contrast flag/cap, seam masks and channel/origin integration remain open. This evidence does not justify arbitrary weight normalization or an additive-only production replacement.