# Checkpoint 180: source JPEG camera FOV producer join

## Result

The `LightCycleNative.Init` HFOV is not a direct, retained source-JPEG camera input. The JNI Init wrapper creates a **separate tracking-camera object** from the Init scalar and fixed **1600×1200** dimensions, then stores that object in an Init-owned singleton. The Java caller supplies preview dimensions to Init's other object argument, but this native path constructs the linear camera with its own fixed 1600×1200 dimensions. This confirms that preview Init geometry cannot stand in for each still JPEG's dimensions.

The requested per-JPEG factory join remains open. In native registration (`raw 0x0f1d48`), the JPEG path obtains a per-image model through an indirect image/session virtual call, supplies decoded image dimensions to it, and later registers it with the aligner. This routine has no direct argument carrying either Init HFOV or the reset HFOV. That does not exclude an indirect read from session/global state or a factory initialized earlier; no data-flow edge from either scalar to the per-image factory was found in this bounded pass. Do not infer that changing the physical/device FOV port fixes stock source-camera intrinsics.

## Address-level evidence

The examined binary is `research/native/liblightcycle.so`, size 4,286,776 bytes, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

- Java `foc.java:726–744` calls `LightCycleNative.Init(previewWidth, previewHeight, DeviceManagerHFOV, mode)` after selecting the preview size. The Init JNI export begins at raw `0x0eda20`.
- At `0x0eda70–0x0eda84`, Init calls `0x10efd0` with the HFOV in `s0`; the second float argument is a mode-derived output HFOV. The created object is stored at the singleton reached through GOT `0x412010` (`0x0eda88–0x0eda90`).
- `0x10efd0` allocates a 32-byte camera-owner record and a 56-byte camera (`0x10eff4–0x10f028`), calls linear-camera initializer `0x331344` with HFOV and literal width/height **1600 (`0x640`) × 1200 (`0x4b0`)**, stores the camera pointer at owner `+0x10`, and stores the session/context at `+8` (`0x10f02c–0x10f04c`). `0x331344` initializes/clears a camera object and tail-branches to `0x331118`.
- `0x331118` stores the supplied width/height at camera `+0x24/+0x28`, centers at `(dimension−1)/2`, stores `fx=fy=(width/2)/tan(HFOV/2)` at `+0x0c/+0x10`, inverse focal at `+0x14/+0x18`, and retains supplied HFOV at `+8`; it invokes `0x331954` for focal construction. Thus Init's native linear camera is a fixed-size tracking model, not a camera sized from a still JPEG.
- The generic camera-model wrapper at `0x3315f8` independently reads a float FOV from its input `+8`, image dimensions from `+0x24`, and builds a new 56-byte linear camera by calling `0x331118` (`0x33160c–0x33164c`). Its correction object, if present at input `+0x30`, is cloned into the new camera afterward. The bytes at vtable/relocation target `0x40d550` point to this wrapper, but this pass did not find the object/factory callsite in the JPEG registration path that populates that input record.
- In registration `0x0f1d48`, the image-path loop decodes each indexed JPEG (`0x0f1e98` calling decode helper `0x347b0c`), then obtains a per-image object through session/image virtual dispatch (`0x0f1e9c–0x0f1eb0`), invokes its virtual `+0x70` with decoded width/height (`0x0f1eb4–0x0f1ec0`), invokes another setup method `+0x68` with the image index (`0x0f1ec4–0x0f1ed4`), and passes the result to the aligner via virtual `+0x28` (`0x0f1ed8–0x0f1ef8`). This establishes the JPEG-dimension-to-per-image-registration join, but the model's FOV field producer is hidden behind those indirect calls.
- The Reset JNI scalar path remains as documented in `legacy-fov-host-proof.md`: it stores the scalar via GOT `0x412018` → BSS `0x4170f8` and calls the session builder. No direct join to the `0x3315f8` input record, Init camera, or JPEG factory was established.

## Bounded conclusion

Verified: `Init HFOV → Init-owned 1600×1200 tracking camera`; `JPEG header dimensions → per-image model setup/registration`.

Unverified: `Reset HFOV → per-JPEG camera model HFOV`, `Init camera → per-JPEG camera model`, and whether the per-image source model is created from the session's configured/default FOV, a separate calibration object, or another runtime override. No EXIF focal-length use or resolution-dependent HFOV adjustment was located in this pass. The next decisive evidence must identify the indirect factory returned during the `0x0f1d48` image loop and trace its FOV input field back to its producer.

No engine/GH source was changed, and no probe was added.
