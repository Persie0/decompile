# Checkpoint 215: GCam OUTPUT projection camera chain

Target ELF: `decompile189/research/native/liblightcycle.so`, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` (4,286,776 bytes). All addresses below are ELF virtual addresses. Probe: [`output_camera_chain.py`](output_camera_chain.py); machine-readable extraction: [`output_camera_chain.json`](output_camera_chain.json).

## Concrete producer-to-consumer chain

`FinishCapture` at `0xee3f4` loads the active capture object from global `0x4170d0`. It invokes that object's vtable `+0x98`, then invokes the returned object's vtable `+0x70`; the latter's 32-bit return is saved as the projection selector. `FinishCapture` passes a pointer to that local selector to factory `0x1189d8` at `0xee4b8`. The factory reads `[selector_ptr]`, uses its six-byte jump table at `0x62e27`, and returns the selected output camera. That camera becomes queue item `+0x20`, then renderer arg 3, as proved in checkpoint 189 `mode2-output-camera-owner`.

For render-factory mode 2, the output-camera object is cloned twice through separate virtual `+0x10` calls. The second returned object receives `+0x68(output_width)` and becomes DirectPixelMapper constructor arg 0 (`0x31c6f4–0x31c718`). DirectPixelMapper's callbacks treat this as the output projection: forward uses its camera virtual `+0x88` after panorama-ray generation; reverse uses `+0x80` before panorama-ray inversion. The rosette/source-camera path is independent and dispatches source models' `+0x80/+0x88` through StandardRosette.

## Factory selector cases and constructor values

| Selector | Output camera | Constructor call | Native initialization |
|---:|---|---|---|
| 0, 1, 5 | Equirectangular | `0x3305bc` | Constructor is given storage for a 16-byte camera and initial width 512; later mode-2 width setter configures the render width. |
| 2 | Rotated vertical equirectangular | `0x31b154` | Initial width 512; later configured with render width. |
| 3 | Linear/perspective | `0x331344` | Initial dimensions `(512, 682)` if the incoming flag is false, `(512, 384)` if true; FOV is 120° if false and 160° if true. |
| 4 | Fisheye | `0x330978` | Initial dimensions `(512, 512)`, FOV 180°. |

The flag supplied to this factory is computed by `FinishCapture` from a float-vector test at `0xee480–0xee4b4`; it is separate from the projection selector. Cases 0/1/5 alias the same constructor, so selector identity is not always recoverable from the resulting camera class. The mode-2 width setter can alter initial dimensions before DirectPixelMapper sees the camera.

## Ordinary capture dynamic join and remaining boundary

An ordinary Photo Sphere reset sends capture ID 0 through `0xedb8c -> 0xed84c`. The helper encodes that ID and calls the provider vtable `+0x10`; implementation `0x10f0fc` switches on the encoded ID. Case 0 constructs the camera-mode configuration through `0x1109d8`, and `0xed84c` stores the resulting active capture object at global `0x4170d0`. Thus reset ID 0 is proven to select the provider's case-0 capture configuration.

That capture ID is still not the output-camera factory selector. At FinishCapture, the object at `0x4170d0` dispatches `+0x98`, then the returned object dispatches `+0x70` (`0x10fc50` for the constructed mode object). Case-0 static tracing shows that this method forwards to the configured object at vtable `+0x20` (implementation `0x112384`, which writes a cosine result into configuration state). Static inspection does not establish the resulting `w0` as a discrete selector accepted by factory `0x1189d8`, so I do not infer that ordinary Photo Sphere reaches output selector 0. The remaining join requires a dynamic observation of `w0` after the `+0x70` call at `0xee414` or execution of the complete capture setup.

## Native factory and Rust numerical comparison

Probe [`native_camera_oracle_probe.py`](native_camera_oracle_probe.py) calls the ELF factory and its actual camera vtables for selectors 0–5 and both factory flags. The concise results are in [`native-camera-oracle.json`](native-camera-oracle.json). The concrete type/vptr mapping is the table above; selector 2 is the rotated vertical equirectangular subtype. Width 512 was applied through the actual `+0x68` setter before collecting projections.

[`compare_native_rust.py`](compare_native_rust.py) compares the native camera methods against the current Rust projection reference. Across 64 supported records, maximum pixel and ray absolute errors are 0.0. All 228 valid scalar f32 comparisons match bit-for-bit, with 64 explicit validity checks; invalid fisheye corners contribute validity checks only, not numeric comparisons. The rotated-vertical subtype has no corresponding Rust API and is explicitly left un-compared.

Scope: Unicorn executes the hash-pinned ELF factory, constructors, vtables, width setters, and camera projection methods. Imported libm PLT calls (`sincosf`, `acosf`, `sinf`, `asinf`, `atan2f`, `cosf`, `hypotf`, `atanf`, `tanf`) are Python-host `math` stubs rounded to f32. The zero-error and bit-equality result is therefore against those host-math stubs; it is not a bitwise comparison against Android/bionic libm.

## Rust port guidance

Model the output camera as its own `OutputProjection` enum and preserve this factory mapping. In the normal equirectangular path, port camera virtual `+0x88/+0x80` behavior and the subsequent configured render width; do not substitute an indexed source camera model or infer an output focal length from the source lens. Implement selector 3 and 4 constructor parameters only when those modes are explicitly selected. A focused differential oracle should record `(selector, flag, output_width, camera_vptr, forward(pixel), reverse(ray))`; selector+flag+width is enough to reproduce factory construction, while camera projection properties require the vptr or native projection output.
