# High-child progress denominator and per-source index join (checkpoint 186)

Target: `research/native/liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` (ARM64, stripped). This follows the `[0.7,0.95]` updater in `0x31e8ac` only far enough to identify its source-count query and the integer IDs it walks. It does not label the work as seam finding or blending.

## Resolved join

The stitcher state field `+0x18` is the concrete `DirectPixelMapper` adapter (`vptr 0x40da58`, RTTI name `cityblock::portable::{anonymous}::DirectPixelMapper`). Its vtable slot `+0x50 -> 0x33fa48` delegates to the wrapped object at adapter `+8`, invoking that object's virtual slot `+0x18` (`0x33fa48–0x33fa60`). In the normal `StandardRosette` implementation (`vptr 0x40dc10`), slot `+0x18 -> 0x344818` returns `(end-begin)/8` for the owned pointer vector at rosette `+0x28`. That is a count of its indexed per-camera entries.

`0x31e8ac` stores the first slot `+0x50` result in `w28` (`0x31e9dc–0x31e9f8`) and converts it to float `s8` (`0x31ec1c`). It walks a separate `int32` vector at stitcher state `+0x38`; for each vector position `x27`, it reads one ID into `w28` (`0x31ec48–0x31ec54`) and passes that ID to the mask provider in state `+8`, virtual slot `+0x20` (`0x31ec48–0x31ec60`). Successful paths update the high child with `(x27+1)/s8` (`0x31ed20–0x31ed3c`). The numerator is vector position, while the provider lookup uses the vector's ID.

The factory creates that `int32` ID vector from the same source count. The fallback branch writes `0,1,…,N-1` (`0x31c898–0x31c8dc`). When a precomputed value vector has matching length, the factory instead inserts `{float key, int32 index}` records into a tree (`0x31c7f0–0x31c854`), walks the tree and copies each node's index field (`[node+0x28]`) into the vector (`0x31c97c–0x31c9b8`). The resulting entries are therefore source-camera indices, either in identity order or reordered by a float key. I did not identify or assign meaning to that sort key.

## Evidence and scope limits

- `0x31cc5c` installs the `IncrementalStitcher` state and copies an input integer vector to `state+0x38` (`0x31ccc8–0x31cd20`). In the processing helper, the vector's begin/end pointers are read from `state+0x38`, and the length is computed in 4-byte units (`0x31ec08–0x31ec44`).
- The mask-provider index lookup is explicit: at `0x31ec48–0x31ec60`, `w28` is loaded from `[begin + x27*4]` and passed as the 32-bit index in `w1` to state `+8` slot `+0x20`. This matches the source-camera count and index domain supplied by the rosette adapter.
- The `StandardRosette` count method `0x344818` performs only vector-size arithmetic: load begin/end from `this+0x28`, subtract, shift right three, return. The pointer stride is 8 bytes. `StandardRosette`'s virtual `+0x40` at `0x344c84` also iterates that same pointer vector and invokes element virtual `+0x68` with its argument; this is consistent with an indexed collection of camera-model entries, though not needed to infer the count.
- Existing checkpoint 71 evidence identifies `DirectPixelMapper` as an adapter whose `+8` is the rosette and `+16` is the mosaic camera. Its mapping callbacks use rosette projection slots `+0x98 -> 0x345798` and `+0xa0 -> 0x34587c`; these project/unproject through per-camera models, not dimension getters. The count call here uses a different rosette slot, `+0x18`.
- The high-child denominator is the rosette camera-entry count; the ID vector consists of indices for mask-provider lookups. This does **not** prove that the item loop does one blend or seam operation per camera, that every entry reaches the progress update, or that the resulting callback is an original per-image UI percentage. The existing checkpoint 183 notes skip/error paths.
- The per-camera object vector's elements are camera-model pointers in `StandardRosette`; the high loop's `state+0x38` values are numeric indices into the corresponding collection, not pointers or JPEG filenames.

## Address summary

| Object or operation | Evidence |
|---|---|
| `IncrementalStitcher.state+0x18` | `0x31cc5c` copies factory argument 1 to `+0x18`; factory argument is DirectPixelMapper returned by `0x33f3e0` at `0x31cabc` |
| DirectPixelMapper vptr / RTTI | `0x40da58`; RTTI string at `0x8bc5a` |
| DirectPixelMapper `+0x50` | vtable relocation to `0x33fa48`; forwards to wrapped object's `+0x18` |
| StandardRosette `+0x18` | `0x344818`; `(end-begin)>>3` over pointer vector at `+0x28` |
| High-child denominator | count captured in `w28` at `0x31e9f0`, retained as float `s8` at `0x31ec1c` |
| Source index vector | `state+0x38`; int32 elements, loaded by `0x31ec48`; provider slot `+0x20` gets each ID |
| Progress update | child slot `+0x18`, with `(vector_position+1)/camera_entry_count`, at `0x31ed20–0x31ed3c` |

The high range's association with indexed camera records is now supported by the adapter/count/vector join. The semantic operation performed per ID remains unresolved; do not call it a seam/blend work count or transfer its native bounds to host progress.
