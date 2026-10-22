# Ordinary AddImage camera association after vtable dispatch

Verified artifact: `research/native/liblightcycle.so`, AArch64, 4,286,776 bytes, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. The following is static address-level evidence for ordinary Reset → AddImage; it keeps the separate calibration JNI path distinct.

## Owner `+0x40` is a camera wrapper constructed before AddImage

- Native `Init` at `0xeda20` forwards its float argument into factory `0x10efd0` when creating the manager object (direct call `0xeda80` from the null-manager branch). In `0x10efd0`, the input FOV is saved/restored as `s9`, then passed to `0x331344` with width `1600` and height `1200` (`0x10f014-0x10f024`). The resulting camera object is stored at manager offset `+0x10` (`0x10f028`). Thus the manager's baseline source camera is initialized from the Init FOV and fixed 1600×1200 dimensions.
- Ordinary Reset helper `0xed84c` stores its supplied scalar at global `0x4170f8` via the GOT relocation at `0x412018` (`0xed894-0xed8a0`). It then calls the manager's vtable slot `+0x10` (`0xed914-0xed924`). The manager object has vptr `0x3fd408` from factory `0x10efd0`; that vtable slot resolves to reset implementation `0x10f0fc`.
- `0x10f0fc` reads the baseline camera from manager `+0x10`, dispatches a camera-method `+0x10`, and, for ordinary PhotoSphere projection enum zero, calls wrapper builder `0x1109d8` with scalar constants 0.4, 0.325, 0.4 (`0x10f17c-0x10f18c`). The returned wrapper is forwarded as `x5` to outer-owner constructor `0x10f310` (`0x10f200-0x10f224`). `0x10f310` stores that pointer at owner offset `+0x40` (`0x10f340`, `0x10f398`). The owner itself is then stored in global cell `0x4170d0` by Reset (`0xed928-0xed938`), which is the cell read by normal JNI AddImage.
- `0x1109d8` constructs the camera wrapper with vptr `0x3fd7c8` (`0x110aa0-0x110aa4`). Vtable slot `+0x48` is `0x1124a8` (RELATIVE entry at `0x3fd810`). AddImage's concrete owner method `0x10f6c8` loads owner `+0x40` and calls its slot `+0x48` with the nine-float ProcessFrame transform (`0x10f780-0x10f790`). The target `0x1124a8` consumes that transform while matching/recording camera-relative pose samples in its existing arrays (`0x1124b4-0x1125b0`, then vector growth/write at `0x1125b4-0x11268c`). It does not accept JPEG bytes, a JPEG path, width, height, or FOV arguments and contains no direct camera-constructor call.

This establishes a camera association: the ordinary Reset-created owner carries a camera wrapper derived from the manager camera, and AddImage forwards the ProcessFrame pose to it. It does not establish a per-photo camera being created from the JPEG after capture.

## FOV and dimension boundary

The ordinary `ProcessFrame` JNI wrapper receives pixel bytes plus width and height; normal `AddImage` receives only the ProcessFrame nine-float array and returns a destination path. Java's later JPEG callback writes still-image bytes to that path (documented in sibling `ordinary-source-camera-followup.md`). No JPEG dimensions are passed through the ordinary AddImage owner method or its concrete `+0x48` camera target identified above.

The source-camera dimensions explicitly established by this Reset chain originate earlier at `Init`: 1600×1200 in the `0x10efd0 → 0x331344` factory call. Init's horizontal FOV is the scalar passed into that factory. The Reset FOV scalar is stored at `0x4170f8`; the manager Reset method `0x10f0fc`, wrapper builder `0x1109d8`, outer AddImage method `0x10f6c8`, and concrete transform consumer `0x1124a8` show no direct load of that global or any per-JPEG dimensions. A wider dynamic pointer trace into every delegate is outside this static call-chain proof, so this does not rule out a separate later render-time JPEG reader or indirect configuration consumer. The unresolved product question is whether the original render-side per-image accessors replace/refine these capture-time camera intrinsics after opening each JPEG.

## Calibration route remains separate

The `0xf1d48` JPEG-registration routine is reached through `CalibrateFieldOfViewDeg` (`0xf0784`) and its 55°/65°/45° sweep (`0xf1458`); it does not appear in the ordinary Reset → `0x10f6c8` → `0x1124a8` path. Its JPEG-derived dimensions/FOV trial must not be treated as ordinary per-photo camera construction or as the default capture FOV.
