# Indexed mask-provider lookup and high-child outcomes (checkpoint 187)

Target: `research/native/liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` (ARM64, stripped). This continues the state+8 virtual `+0x20` call identified at `0x31ec5c–0x31ec60` for indexed IDs in state+0x38. The static probe and machine-readable details are in [native-mask-provider-lookup.py](native-mask-provider-lookup.py) and [native-mask-provider-lookup.json](native-mask-provider-lookup.json).

## Concrete provider join

The factory selects three concrete provider implementations from config `+0x34` (`0x31c6c8–0x31c758`): mode 0 constructs `GlobalVoronoiMaskGenerator` (`0x331cbc`, vptr `0x40d5f8`), mode 1 constructs `NoMaskGenerator` (`0x331d28`, vptr `0x40d680`), and mode 2 constructs `FullProjectionMaskGenerator` (`0x333294`, vptr `0x40d760`). The RTTI names are present at `0x8b81f`, `0x8b884`, and `0x8b8b9`, respectively.

For the two mask-producing providers, slot `+0x20` returns an indexed `RunLengthImage*` and copies a 16-byte per-index record to the caller's output buffer:

| Provider | Vptr `+0x20` | Indexed object vector | 16-byte record vector |
|---|---:|---|---|
| `GlobalVoronoiMaskGenerator` | `0x3325e4` | `this+0x88`, pointer stride 8 | `this+0x18`, stride 16 |
| `FullProjectionMaskGenerator` | `0x334ed8` | `this+0x60`, pointer stride 8 | `this+0x30`, stride 16 |

Both implementations pass the requested `int32` ID and vector count to bounds helper `0x33638c` before copying the record and returning the indexed pointer. The FullProjection constructor stores vptr `0x40d760` at `0x3332d0`; its lookup reads vector bounds at `this+0x60` and returns `this+0x60[index]`. GlobalVoronoi's corresponding lookup reads and returns from `this+0x88`.

`NoMaskGenerator` slot `+0x20 -> 0x332f64` returns null (`mov x0,xzr; ret`). The high loop dereferences the result at `0x31ec64`, so that provider cannot reach this body without an upstream guard. `0x31e9d8` does guard the per-ID body on the low bit of helper argument `w3`, but this investigation did not establish that the flag is tied to factory mode 1. I therefore leave that reachability relationship open.

## What the returned object does

Both producing providers return the same concrete `RunLengthImage` type (vptr `0x40ed00`, RTTI name at `0x8eb4d`). Its slot `+0x40 -> 0x39c908` is an empty-range predicate. It computes the number of `0x18`-byte records in the vector at `this+8`; it returns true for zero records, or if the first two pointer fields in every record compare equal. It returns false at the first unequal pair. This describes the observable predicate without assuming names for the record fields.

At `0x31ec64–0x31ec6c`, the high loop calls that predicate. A true result branches directly to the child progress update at `0x31ed20`; this is an empty-data fast path, not an image-fetch error. For a false result, the loop makes additional calls: a state+0x10 slot `+0x18` predicate, a per-index lookup through an object returned by `0x34698c`, provider slot `+0x28`, and state+0x10 slot `+0x20`. The latter pair are reached only after their respective checks pass. The provider's `+0x28` implementations are `0x33262c` for GlobalVoronoi and `0x334f20` for FullProjection.

## Progress, skip, and failure paths

| Path | Branch and observed effect | High-child update? |
|---|---|---|
| Empty `RunLengthImage` | Returned object `+0x40` is true at `0x31ec70`; branches to `0x31ed20` | Yes, `(vector_position+1)/count` |
| Processor slot `+0x18` returns false | `0x31ec88` branches to `0x31ed20`; no local error is logged. Why the processor declines further work is unresolved | Yes |
| Non-empty image fetched and processing path succeeds | Provider `+0x28` and processor `+0x20` run; `w24` becomes 1 at `0x31ecf0`; after cleanup, the nonzero mapper result reaches the child update | Yes |
| Per-index image lookup returns false | `0x31ecac` branches to `0x31ed44`; the error text is `Couldn't fetch image: ` (`0x4f8f0`) with the current ID appended. The output pair is cleared at `0x31ed90`; the helper result remains false | No |
| Provider ID is invalid | Provider slot `+0x20` invokes bounds helper `0x33638c` before returning an item. The bad-index failure is outside the local `Couldn't fetch image` path; this helper contains no subsequent child update on that exception path | No local update observed |

The update at `0x31ed20–0x31ed3c` uses the vector position `x27+1`, divided by the mapper/provider count held in `s8`; the provider receives the ID stored at that position. Empty-image and processor-false paths therefore still advance the item-position callback. The return value of `0x31e8ac` is separate: `w24` starts at zero (`0x31ec24`), becomes one only after provider slot `+0x28` and processor slot `+0x20` (`0x31ecf0`), and is returned at `0x31ef2c`. A successful item-position callback does not imply that this helper result becomes true.

## Limits

This resolves the provider API as indexed run-length mask retrieval, an empty-range test, and a later mask callback. It does not establish that the per-ID unit is a completed seam or blend, that the denominator equals completed image work, or that the ranges `[0.7,0.95]` and `[0.01,0.2]` are meaningful user-facing stage weights. The `state+0x10` and `0x34698c` object types remain unnamed here; only their call positions, boolean branches, and the explicit fetch-error string are asserted. Mode-1 NoMask reachability through the `w3` gate remains unresolved.

The checkpoint 186 low-child finding remains unchanged: its updater is dropped through provider slot `+0x40`; that destructor call is not a seam-progress update.
