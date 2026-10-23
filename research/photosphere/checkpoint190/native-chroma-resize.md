# One-channel chroma resize: complete dispatcher evidence

The complete original descriptor-level entry `0x11fb6c` selects the gamma/Q30 downsize path when neither destination axis exceeds its source axis. The channel count is one. Its two established multilevel callers are `0x3212c8` and `0x321318`. Their zero-phase pre-pyramid footprint is `floor(W/2)+1` by `floor(H/2)+1`; the later [complete-builder origin investigation](source-origin-and-chroma-footprint.md) establishes a 0/1 phase which adds one on the corresponding axis. The slice helper takes explicit output extents and does not hard-code the zero-phase footprint.

`native_chroma_resize_probe.py` executes the original dispatcher, initializer `0x39e5c8`, wrapper `0x39e91c`, and every source-row invocation of `0x39e718`. It maps the digest-pinned ELF and applies its AArch64 RELATIVE relocations. Only allocation, free and memset scaffolding is replaced; no transfer, integration, rounding, source scan or destination store is hooked.

## Measurements

- 373 complete original calls, 8,466 destination bytes, all exactly equal to the independently expressed gamma/Q30 equation.
- Both independent row strides are padded. All source bytes and destination padding remain unchanged. Every call reaches the final return sentinel, one initializer/wrapper, `H` source-row calls and one allocation/free/memset each.
- Actual chroma footprints cover tiny and odd/even shapes, including equal-width/equal-height axes. Other cases cover asymmetric reductions, constants, extremes, random fields and edge/center impulses.
- All 256 forward entries and 1,025 inverse entries equal the generated positive-rounding power formulas. Serialized table hashes: forward LE-u32 `68cd756899d441e1ce398980c4489723e4abdfd2aa04b0466a59bb2212cdb9eb`; inverse bytes `05422da9b8eaffb581a97d1b34ad537d387d1b1ab89f49090f280107b6b54b50`.
- The private fixture contains 28 complete image cases / 599 output samples and all 256 constant-field identity mappings. The fixture is numeric data only and is reproduced here as `native-chroma-fixtures.json`.

## Contract

The forward transfer is `round(8186 * (byte/255)^1.6)`. The inverse entry at index `i` is `round(255 * (max(i-1,0)/1024)^0.625)`. Horizontal spill, vertical row carry and final area normalization each follow their own Q30 rounding step; a single rational-area sum is not a substitute. The inverse lookup uses `(linear+5)>>3`, followed by index offset one.

Equal-size resize is **not** a byte copy. Original constant values `0,1,2,3,4,5` return `0,0,3,3,5,5`. A helper which returns early on matching dimensions would therefore change native behavior. No chroma recentering by subtracting 128 occurs before this resize.

The private slice implementation deliberately rejects empty layouts, upscaling, dimensions/strides/products outside the native signed-integer domain, and reductions whose conservatively bounded accumulators could overflow native i32. This guard defines the supported safe subset; it does not claim to model native overflowing arithmetic. The chroma half-size footprint stays well inside the accumulator bound.

## Corrections and limits

The partial agent harness initially passed `bytearray` to Unicorn `mem_write`, which this runtime rejects. That first failure occurred before native entry. A second harness assertion incorrectly expected one row-core call per destination row; the original wrapper actually invokes it once per **source** row. The 57 initial numerical comparisons were exact, but their incorrect hit aggregate was false. The final 373-case run corrects both issues and passes all assertions.

The public summary stores case dimensions, patterns, source/output digests, dispatch counts and preservation results. The reproducible probe and selected complete numerical fixtures carry the evidence without duplicating every source/reference array in the summary.

This port remains separate from production RGB rendering. It does not yet join native projected ROI, source-origin masks, fixed-point accumulation/normalization or active camera selection, and cannot by itself establish full stock output parity or repair a particular final panorama.
