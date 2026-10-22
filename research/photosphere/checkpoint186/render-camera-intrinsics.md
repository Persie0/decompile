# Render-side JPEG dimensions and source-camera ownership

**Artifact:** `research/native/liblightcycle.so`, AArch64, 4,286,776 bytes, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. The evidence below uses ELF virtual addresses from the verified image. The companion probe is `render-camera-intrinsics.py`; its machine-readable output is `render-camera-intrinsics.json`.

## Finding

The JPEG accessor does read each file's pixel dimensions from its JPEG header. On the verified **AddExistingSession restoration path**, native code queries dimensions from **source index 0**, constructs one linear camera with those width/height values and the FOV supplied to AddExistingSession, then associates the remaining saved per-image paths/poses through the accessor. The inspected restore loop has no second camera-constructor call and its per-image accessor call returns a path entry. This proves a JPEG-dimension camera initialization for restoration; it does **not** prove that ordinary live capture replaces/refines its Init-created camera from every JPEG when the later render opens sources. No focal length or FOV is extracted from the JPEG header in this join.

## Address-level trace

1. The RTTI string at `0x8bea5` is `N9cityblock8portable21JpegFileImageAccessorE`. The corresponding vtable address point at `0x40dcf8` has `+0x28 → 0x346044`; `0x346044` bounds-checks the requested image index, obtains its stored path and calls `0x34753c` with two output pointers. That vtable slot is the JPEG accessor's dimensions query.
2. `0x34753c` opens the path and configures libjpeg's decompressor to read the header. It zeroes both output values on entry, reads the parsed image width and height from the decompressor structure, writes those values through the output pointers, and accepts only positive dimensions. Its error path references `portable_jpeg_dimensions.cc` at string VA `0x4f063`. The parser has no FOV, focal-length, EXIF, or camera-constructor input/output in this call signature.
3. JNI `AddExistingSession` at `0xee5d4` calls native restore setup `0x11a34c` at `0xee858`. After storage restoration succeeds, `0x11a34c` calls the accessor's virtual `+0x28` with index `0` at `0x11a3cc–0x11a3d8`, passing stack addresses for width and height. At `0x11a3e4–0x11a3f0`, it passes those returned dimensions and the saved FOV argument `s8` to linear-camera constructor `0x331344`.
4. That camera pointer is then passed into `0x11a204`. Its record loop (`0x11a420–0x11a4a0`) calls the accessor's virtual `+0x40` once per record and forwards the returned entry to the record object's virtual `+0x10`. The JPEG accessor's `+0x40` implementation, `0x345ecc`, copies the indexed stored string into the caller's output; it does not query dimensions. The loop does not call `0x331344` or another camera constructor.
5. The top-level render factory `0x31c618` compares virtual `+0x18` counts from its two image-accessor inputs (`0x31c644–0x31c678`) before creating the render graph. That entry sequence does not call the JPEG accessor's `+0x28` dimension slot. In its camera-adapter branch (`0x31c6ec–0x31c718`), the factory obtains a camera through another object's `+0x10` and sets its width through camera virtual `+0x68`, then creates the source-mapper adapter `0x33f3e0`. This is a camera/render-configuration path, not an observed JPEG-header-to-FOV update. A deeper indirect call elsewhere in the render graph is outside this negative check.

## Scope and limits

The new positive join is specific to session restoration: the first JPEG's header dimensions seed one linear camera, while FOV remains an explicit AddExistingSession input. The accessor also exposes per-image paths for restored records, but this trace finds no per-image camera construction, per-JPEG focal data, or dimension-driven camera resize in the restoration loop. The top-level renderer factory uses accessor counts and an already-owned camera object; that factory-level observation does not close every indirect render-stage join.

For ordinary live capture, the previous report [ordinary-camera-association-185.md](../checkpoint183/ordinary-camera-association-185.md) proves that Init creates the baseline camera with Init FOV and 1600×1200 dimensions, while normal AddImage records pose only. The ordinary render-side source-opening path remains unresolved: the existence of a JPEG header-dimensions accessor does not prove that the live render path invokes it to replace/refine the capture-time camera. The separate 55°/65°/45° calibration sweep remains excluded.

## Verification

`render-camera-intrinsics.py` checks the ELF hash, RTTI name, JPEG-accessor vtable slot targets, dimensions-reader call, AddExistingSession index-0 accessor call, and the one camera-constructor call before the path-attachment loop. It emits selected disassembly and branch/call references as JSON. This is static evidence; it does not execute the camera or renderer and does not prove full pixel parity.
