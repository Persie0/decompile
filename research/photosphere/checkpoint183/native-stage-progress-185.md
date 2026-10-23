# Native render-stage progress trace (checkpoint 183)

This trace follows the original `research/native/liblightcycle.so` (SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`). It records explicit native progress callbacks and their nearest visible work loop. The binary is stripped; class/function labels below use RTTI or previously recovered vtables where available. This is a partial stage trace, not proof of full pipeline parity.

## Outer render interval

JNI `RenderNextSession` at `0x0eee00` constructs a `RangeProgressUpdater` at `0x340560` with endpoints float32 `0.2` (`0x3e4ccccd`) and `0.95` (`0x3f733333`). Its update method at `0x3407e4` clamps its input `p`, maps `p` to `0.2 + 0.75*p`, multiplies by 100, adds 0.5, converts with `FCVTZS`, then forwards the integer through the base callback. The observable render interval is therefore session progress 20–95, rounded to nearest integer for nonnegative values. See `original-progress-transform.md` for the JNI and Java callback boundary.

`SessionRendererImpl` vtable slot +0x10 dispatches to `0x11a0e8`. That routine clones the supplied progress updater through virtual slot +0x10 (`0x11a108–0x11a12c`) and passes the clone to renderer factory `0x31c614` (`0x11a130–0x11a140`). The factory calls `0x341dc0` (GammaAdjuster) on one branch (`0x31c690–0x31c69c`) while building the renderer. The visible factory arguments do not include the cloned progress object at the GammaAdjuster call. Thus this trace does not establish a gamma-specific callback or gamma work weight.

The returned renderer is the `IncrementalStitcher` implementation (RTTI string `N9cityblock8portable12_GLOBAL__N_119IncrementalStitcherE`; vtable address point `0x40cf18`). Its virtual slot +0x18 enters `0x31d150` (`0x11a17c` dispatches the slot). `0x31d150` calls `0x31d3dc` at `0x31d238`. On a path through that routine, `0x31d3dc` calls helper `0x31e8ac` at `0x31dcd0`, passing its progress object in `x4`; this is a direct call edge, not a name-based inference.

## Explicit helper ranges and work-count update

At entry to `0x31e8ac`, `x4` is the progress object saved as the renderer state's field at `[x21+0x28]`. If present, the helper first invokes its virtual slot +0x18 with `p=0` (`0x31e958–0x31e970`). It then constructs two child `RangeProgressUpdater`s from that object:

| Child interval | Native constants and call | Mapped session-global interval under the RenderNextSession parent |
|---|---|---|
| `[0.01, 0.2]` | `0x31e974–0x31e994`, `0x3405c8` | 20.75–35%, approximately 21–35 after integer rounding |
| `[0.7, 0.95]` | `0x31e998–0x31e9b0`, `0x3405c8` | 72.5–91.25%, approximately 73–91 after integer rounding |

The `[0.01,0.2]` child is passed to a virtual method at slot +0x40 on the object held in `[x21+8]` (`0x31eb4c–0x31eb5c`). The object’s concrete type and the exact work represented by this callback are not resolved here. The child is constructed from the same parent updater and its range is established; the virtual consumer's semantic label remains unknown.

The `[0.7,0.95]` child is updated in a loop over the integer vector at `[x21+0x38]`. The helper obtains a denominator from virtual slot +0x50 on the object `[x21+0x18]` (`0x31e9dc–0x31ea00`, result retained in `w28`/`s8`), then loops over the vector (`0x31ec08–0x31ec48`). For each vector entry, it reads an identifier, runs a sequence of virtual lookups/processing calls (`0x31ec48–0x31ecec`), and on the successful path invokes the child updater at slot +0x18 with `(index + 1) / denominator` (`0x31ed20–0x31ed3c`). The loop index is `x27`, incremented at `0x31ec38`; the vector traversal ends by comparing that index with the vector length at `0x31ec34–0x31ec44`.

This is direct evidence of a per-entry normalized progress update whose numerator is one-based vector position and whose denominator is the value returned by the source object's slot +0x50. The structure supports interpreting the loop as item processing, but does not prove the returned count and vector are identical for every runtime input, nor that an item is a camera image rather than another source record. Some early branches reach the progress update block, and error/skip behavior is mixed into the loop; the report therefore does not claim one callback per completed blend or per source image in all paths.

## What this does and does not show

- The original render callback has a reserved 20–95 interval, and the helper allocates subranges within it. The high child explicitly scales progress using a loop position and a separately queried count.
- The low child reaches an unresolved virtual consumer. It is not safe to name it as seam finding, image alignment, gamma, or another stage from this evidence alone.
- GammaAdjuster construction is visible in the renderer factory, but the direct call does not receive this progress updater. No gamma-specific progress weight is established.
- The observed loop performs item-specific object lookups and virtual processing. Static evidence here does not identify the operations as seam selection or multiband blending, and does not connect a pyramid level or blend-pixel count to its denominator.
- The binary has calls to other helpers in `0x31d3dc` (including `0x3478b8`, `0x347c9c`, and `0x347bd4`), but this trace does not join those calls to progress subranges by data flow. No further stage weights or actionable seam/blend work counts are claimed.
- Integer Java percentages are produced only after child-local fractions are transformed by their range updater and the outer 20–95 updater. A callback value such as 73–91 is consistent with the item loop's late-range updates, but is not a direct count or stage-local percent.

The source-pass UI remains based on clean-room measured work. This native trace is not sufficient to reinterpret that UI as an original-GCam progress readout or to report full native progress parity.
