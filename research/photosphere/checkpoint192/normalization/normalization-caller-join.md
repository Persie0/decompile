# Finalizer caller and mode-bit join

## Concrete caller found

`0x321c80` is a concrete caller of the `+0x58` finalizer dispatch. It operates on the three component states at `this+0x50`, `this+0xd8`, and `this+0x160`, then obtains the mode bit as follows:

1. `x22` (caller argument 1) dispatches vtable slot `+0x60` at `0x321d18`.
2. The returned object dispatches slot `+0x48` at `0x321d24`.
3. `and w1, w0, #1` at `0x321d30` forwards only the low bit.
4. `x19`'s vtable slot `+0x58` is called at `0x321d38–0x321d3c`, which resolves to `0x32169c` for the configured YUV multiband table.
5. After that call returns, the wrapper calls `x19` slot `+0x68` (`0x321d88–0x321d8c`) and `x21` slot `+0x10` (`0x321d9c–0x321da0`).

This bounds the active flag to the low bit returned by the `x22 -> slot +0x60 -> returned object slot +0x48` query chain. It is not the high-loop input-config byte `+0x28` read at `0x31d740`, nor the high-loop progress numerator/denominator. Static data does not identify the `+0x48` method's semantic name, so I cannot label this as a particular wrap policy or assert its value for the Photo Sphere output object.

## Ordering relative to source accumulation

The YUV multiband vtable identifies `0x320058` as the per-source `Blend` method and `0x32169c` as a separate `+0x58` finalization method. The high loop `0x31e8ac` dispatches `WillItBlend` (`+0x18`), mask provider (`+0x28`), and `Blend` (`+0x20`); it contains no direct call to `0x32169c`. `Blend`'s selected source merge calls remain at `0x32139c`, `0x32146c`, and `0x321480`, including boundary-record application and image merge. Thus the loop's per-source accumulation is separate from the finalizer call site found in `0x321c80`.

The ELF evidence available here does not establish the outer caller that enters `0x321c80` for a YUV multiband instance, or its call order relative to the return from `0x31e8ac`. The table relocation at `0x40d0d8` identifies `0x321c80` in the `MonolithicMultibandBlender` base table; the YUV derived table installs its own methods and shares the `+0x58` finalizer. There is no direct `BL 0x321c80`/`BL 0x32169c` in the recovered high-loop body. Therefore the concrete inner dispatch and its flag are established, while “called once after all source-loop passes” remains an open production-order join.

## Accumulator and consumer ownership

The separate boundary probe shows that `0x323bc4` consumes the source owner's boundary records and that `0x323f2c` adds signed-i16 image contributions with saturation in its selected branch (and a separate signed-byte branch). `0x32169c` does not read those boundary records; it collapses the three component accumulator states. The integration evidence supports a clean ownership boundary: the source boundary consumer and saturating accumulator merge finish writing their current target, while the finalizer owns per-component residual-pyramid reconstruction to byte output. It does not prove which internal component is Y versus Cb/Cr, or prove that every boundary record gets merged before each finalizer invocation.

## Port consequence

Do not add another copy of the already-ported common collapse/byte-conversion routine. Keep the existing Rust collapse implementation as the sole implementation of that arithmetic. The work still needed for a safe integration is a caller/ownership adapter that passes the correct three views and obtains the mode bit through the same output-policy query, plus an integration fixture proving the source loop has completed before finalization. The present source merge probe and single-channel collapse corpus validate those stages separately, not that ordering join.

## Assertion update

`normalization-assertions.py` now also checks the `0x321c80` caller chain, mode-bit register, subsequent post-finalizer calls, and absence of a direct `BL 0x32169c` in `0x31e8ac`. It passes against ELF SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
