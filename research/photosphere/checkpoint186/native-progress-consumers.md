# Native progress consumer join (checkpoint 186)

Target: `research/native/liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` (ARM64, stripped). This follow-up resolves the previously unknown *low child* consumer in `0x31e8ac`; it does not reinterpret any host UI progress.

## Result

The `[0.01, 0.2]` child is passed to the stitcher's `state+8` provider, which is a concrete mask-generator object in the renderer-factory paths inspected. For the mode-0 factory branch, its vptr is `0x40d5f8`, whose RTTI names `cityblock::portable::{anonymous}::GlobalVoronoiMaskGenerator`; for mode 1, its vptr is `0x40d680`, whose RTTI names `cityblock::portable::{anonymous}::NoMaskGenerator`. Both vtables have slot `+0x40 -> 0x3327dc`. That function treats its argument as an owned object and invokes argument-vtable slot `+0x08`, then returns. The child is a `RangeProgressUpdater` (`0x3405c8` constructor; vptr `0x40db90`); its slot `+0x08` is deleting destructor `0x34072c`. Thus those observed providers consume and destroy the child without calling its progress-update slot `+0x18`. The low child is wired to the seam-mask provider interface, but this call does not report seam work or establish a seam progress weight.

This is a more limited result than a stage percentage: it identifies the consumer object and its ownership behavior. In particular, it does not prove that the full Voronoi mask-generation work lies in `[0.01,0.2]`; the virtual call at `+0x40` drops the updater, and the provider's mask-generation methods are separate slots.

## Address-level data flow

1. In renderer factory `0x31c618`, mode value at config `+0x34` selects the provider. The mode-0 branch calls constructor `0x331cbc`, which allocates `0xc0` bytes and writes vptr `0x40d5f8` (`0x331cc0–0x331cec`). Mode 1 calls `0x331d28`, allocates 8 bytes, and writes vptr `0x40d680` (`0x331d2c–0x331d3c`). These are then held in factory local `x19` and passed as constructor argument 2 to `0x31cc5c` (`0x31caec–0x31cb08`).
2. `0x31cc5c` stores argument 2 at stitcher state offset `+8` (`stp x9,x19,[x0]` at `0x31ccd4`), installs `IncrementalStitcher` vptr `0x40cf18`, and stores the other renderer objects separately at `+0x10`, `+0x18`, and later `+0x38`.
3. `0x31d150` calls `0x31d3dc` (`0x31d224–0x31d238`); `0x31d3dc` calls `0x31e8ac` with its progress object in `x4` (`0x31dcc8–0x31dcd0`).
4. `0x31e8ac` constructs the low range child with `0x3405c8(parent,0.01,0.2)` (`0x31e974–0x31e994`). It passes the result in `x1` to `[state+8]` virtual slot `+0x40` (`0x31eb4c–0x31eb5c`). It passes a *different* child `[0.7,0.95]` into the later indexed loop; that high range is outside this finding.
5. For both observed provider vptrs, relocation-backed vtable entries resolve `+0x40` to `0x3327dc`. At `0x3327dc–0x3327ec`, the function checks `x1`, loads its vptr and tail-calls `[vptr+8]`; no `+0x18` progress update is called there.
6. `0x3405c8` allocates a 0x20-byte range updater and writes the vptr loaded from `0x4144a0 + 0x10`, resolving to address point `0x40db90`. Relocations show `0x40db90 + 0x08 -> 0x34072c` and `0x40db90 + 0x18 -> 0x3407e4` (the updater's update implementation). The called destructor `0x34072c` clears its owned parent at `+0x18` and deletes the child (`0x34072c–0x340764`). The low-range forwarding method therefore destroys this child without an update.

## Classification and negative evidence

- Positive classification: the low child reaches `GlobalVoronoiMaskGenerator` in mode 0 or `NoMaskGenerator` in mode 1. The mode-0 class name is directly present in the RTTI record associated with the vptr; its mask-producing virtual is separately visible at vtable slot `+0x28 -> 0x33262c`, which dispatches to RLE-mask crop/dilate decode helpers `0x337378` / `0x337498` (`0x33262c–0x3326a4`). This supports “seam-mask provider interface” as the consumer context.
- The consumer slot `+0x40` is not a callback implementation: it only destroys its owned argument. It neither updates the range nor names a blending operation.
- The factory's blender is a separate object at stitcher state `+0x10`; the source mapper is at `+0x18`. The low child is dispatched through state `+8`, not either of those fields. This is direct field/data-flow separation from the blender and source-mapper objects.
- No `Blend`, `Blender`, `SeamFinder`, or `SeamFinderGraphcut` type is installed at `[state+8]` in the observed mode-0/1 branches. Do not generalize this to other factory modes or runtime configurations without tracing their constructor path.
- The `[0.7,0.95]` child remains the indexed loop callback already described in checkpoint 183; this follow-up does not assign its records to blending, seams, or camera images.

## Supporting vtable facts

The binary's `.rela.dyn` entries (ARM64 relative relocations) at vtable locations resolve:

| Consumer vptr / RTTI | slot `+0x40` | Result |
|---|---:|---|
| `0x40d5f8`, `GlobalVoronoiMaskGenerator` | `0x3327dc` | destroys argument through its vtable `+0x08` |
| `0x40d680`, `NoMaskGenerator` | `0x3327dc` | same forwarding/destruction |
| child updater `0x40db90`, `RangeProgressUpdater` | `0x3407e4` at `+0x18` | update implementation; not reached by `0x3327dc` |

The RTTI/type names are encoded near `0x8b81f` (`GlobalVoronoiMaskGenerator`), `0x8b884` (`NoMaskGenerator`), and `0x8b85f` (`MaskGenerator`, their common interface). These are native RTTI facts, not source filenames or guessed labels.
