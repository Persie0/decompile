# Checkpoint 181: JPEG camera identity join

## Result

The pinned native binary confirms that linear-camera virtual `+0x70` is a concrete width/height resize operation **when the receiver has the linear-camera vptr**. It recalculates dimensions, focal lengths, reciprocal focal lengths, and principal-point coordinates while retaining the camera's stored HFOV. The constructor's actual vptr is `0x40d540`; this was checked from the pointer written by `0x331344`, not inferred from a vtable relocation-table boundary.

This resolves the implementation behind one possible dynamic target for the JPEG and finalizer `+0x70(width,height)` calls. It does **not** identify the actual vptr of the object returned by either call chain. The candidate's object identity remains unjoined, so this pass cannot yet conclude that the JPEG registration object is a `LinearCamera` or that stock JPEG registration uses the resized camera. The linear-camera clone wrapper `0x3315f8` reads its input's HFOV field at `+8`, image width/height at `+0x24/+0x28`, and optional correction pointer at `+0x30`; the producer of that input record and its FOV is still unknown.

## Evidence

The artifact guard passed for `research/native/liblightcycle.so`: size 4,286,776 bytes; SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

At `0x331344`, the initializer computes `0x40d540` (`0x40d000 + 0x530 + 0x10`) and stores it directly at `[x0]`. This is the actual address point used for virtual dispatch by initialized camera objects. Its relocation-backed slots include:

| Slot from actual vptr `0x40d540` | Target | Observed operation |
|---:|---:|---|
| `+0x00` | `0x331ae8` | destructor entry |
| `+0x08` | `0x331b18` | deleting-destructor entry |
| `+0x10` | `0x3315f8` | clone into a new 56-byte linear camera |
| `+0x18` / `+0x20` | `0x330ea4` / `0x330eac` | width / height getters |
| `+0x28` | `0x330eb4` | focal-length pair getter |
| `+0x30` | `0x330ebc` | principal-point pair getter |
| `+0x38` | `0x330e14` | stored HFOV getter |
| `+0x40` | `0x330e1c` | HFOV converted to degrees |
| `+0x48` / `+0x50` | `0x31b400` / `0x31b400` | same constant-return implementation |
| `+0x58` / `+0x60` | `0x331368` / `0x330a8c` | other camera methods; not needed for this join |
| `+0x68` | `0x331690` | resize width, proportionally scaling camera geometry |
| `+0x70` | `0x3317bc` | resize width and height |
| `+0x78` | `0x331a24` | camera method; not needed for this join |

The offsets above are relative to the exact vptr stored by `0x331344`; the preceding relocation at `0x40d538` is not the object address point. The constructor `0x331118` stores supplied width/height at `+0x24/+0x28`, center coordinates at `+0x1c/+0x20`, HFOV at `+8`, and calls `0x331954` to construct focal parameters. These getter offsets agree with checkpoint 175's `+0x28` focal pair and `+0x38` FOV mapping.

Review correction: an early draft of this checkpoint misindexed the clone/getter slots at `0x40d540`. The final table above was corrected using the exact vptr store at `0x331344` and the relocation targets; it agrees with the checkpoint 175 `+0x28`/`+0x38` getter slots. No contradictory native chain remains on those offsets.

`0x3317bc` receives width in `w1` and height in `w2`. It first invokes the receiver's `+0x68` slot with the new width. For this linear-camera vptr, `0x331690` scales the old height by the width ratio, scales focal lengths by the same ratio, updates reciprocal focal lengths, and rescales the principal point with pixel-center offsets. `0x3317bc` then sets the requested height and updates the vertical center coordinate from its prior normalized position. Neither method writes the HFOV field at `+8`; the resulting focal length and width are scaled together, preserving horizontal FOV. Correction metadata at `+0x30`, if present, is also given the updated geometry.

The two indirect call paths are consistent with that interface but do not reveal the receiver type:

- JPEG registration at `0x0f1e98` decodes an indexed JPEG. At `0x0f1e9c–0x0f1eb0`, it calls an image/session object's `+0x10` and retains the returned pointer. It invokes that pointer's `+0x70` with decoded width and height, then `+0x68` with a value loaded from the registration context, before passing the pointer to the aligner.
- Session finalization at `0x11b918–0x11b958` obtains a collection from SessionImpl `+0x50`, calls collection `+0x28` at index zero, calls the returned entry's `+0x10`, and invokes the resulting pointer's `+0x70` with dimensions read from the entry path.

Neither call site reads or passes an HFOV directly. The JPEG path's dimensions reach an object with a `+0x70` method, but the indirect object's concrete vptr and its creation/field producer were not found in this bounded pass. Consequently, no path from Reset HFOV, Init HFOV, or a generic clone source's `+8` field to the JPEG object's camera FOV is established.

## Calibration-context cross-check

The adjacent calibration context methods provide a useful consistency check on the same actual address point. `0x0f29fc` receives a context in `x0` and source model in `x1`, invokes the source model's vcall `+0x10`, and replaces the context pointer at `+8` with the returned clone (destroying the old value if non-null). Thus it selects `0x3315f8` only if the source object's vptr is the linear-camera address point `0x40d540`; the method body itself does not prove that dynamic source type. `0x0f2fac` loads the context's `+8` pointer and invokes its vcall `+0x38`; if this is that same linear-camera type, the slot is the stored-radian HFOV getter `0x330e14`. The raw chain is consistent with checkpoint 175's calibration gate interpretation, while the source object's dynamic vptr still depends on caller evidence outside this bounded probe.

## Bounded conclusion

Verified: on a `LinearCamera` initialized by `0x331344`, virtual `+0x70(width,height)` is a concrete geometry resize that preserves stored HFOV. The generic clone wrapper `0x3315f8` copies an input HFOV from offset `+8` and dimensions from `+0x24/+0x28` into a new camera.

Unverified: whether either dynamically returned object in JPEG registration or finalization has the `0x40d540` vptr; which factory or constructor makes that object; and what producer supplies the source HFOV field used by `0x3315f8`. No camera default or device-FOV behavior should be changed on this evidence.

## Probe

`jpeg_camera_identity_probe.py` is a size- and SHA-guarded AArch64 disassembly/relocation probe. Its checked output is `jpeg_camera_identity_probe-verified.txt`. No engine/GH source was changed.
