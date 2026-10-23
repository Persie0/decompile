# Checkpoint 201: mask-to-plane dataflow and capture/app parity

**Target:** Google Camera 8.8.225.510547499.09 and its pinned LightCycle implementation.

**Native ELF SHA-256:** 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1

## Scope

Six Luna investigations examined the native mask/blender join, scan guidance, exposure/orientation, seam quality and speed, gallery notification lifecycle, and an unexamined capture metadata boundary. The results were checked against the local app source snapshot and the prior decompile checkpoints. A new hash-pinned static probe asserts the instruction-level joins in this report.

This checkpoint narrows the remaining parity work. It does not establish complete image equality or 1:1 behavior.

## New native result: selector, mask view, and collapse records

Checkpoint 200 left open whether the mask-provider output reached the three accumulator records handled by collapse. The static trace now closes the direct selector-to-view path:

1. The parent operation at 0x32114c prepares a temporary vector descriptor at sp+0x88 with 0x32a6a4. It then passes that same descriptor to 0x323f2c with selectors 1, 0, and 2 at call sites 0x32139c, 0x321480, and 0x32152c. Selector 0 also runs 0x323bc4 first.
2. The 0x323f2c prologue preserves the parent in x26, the mask-vector descriptor in x23, and the input context in x29. It computes the selected state at parent + selector*0x88 + 0x50 into x27.
3. At each pyramid level, 0x32a400(x29, level) creates a view of the input context and 0x32a404(x27, level) creates a view of the selected parent plane. The views are retained in the stack frame and used by the same per-level pixel loops.
4. The loop loads the mask object at the current level from the mask vector (begin + level*8). It passes the object and clipped region to 0x3121bc and later reads mask bytes. At 0x324f80–0x324f84, a zero mask byte branches over the pixel update. The enabled path reads signed 16-bit samples from the input-context and selected-plane views; the selected-plane value participates in the update. Static instructions show the resulting halfword store to the input-context view.
5. Collapse at 0x32169c processes the parent records at +0x50, +0xd8, and +0x160—the same 0x88 stride used by selector addressing. Each record dispatches to 0x32b348 or 0x32cb18 depending on its flag byte and the collapse selector.

The new probe is checkpoint201/native-mask-plane-join.py. It checks 56 selected instructions against the pinned ELF and emits native-mask-plane-join.json. Existing parent/vtable, provider, and overlap probes also pass.

### What this closes, and what remains open

The trace now connects a mask vector and a selector-specific parent-plane view in the same accumulation path, then shows the selector-addressed records entering collapse. This supersedes checkpoint 200's statement that no mask-to-plane view join had been established.

The static trace does not identify every plane's semantic channel, which buffers the outer caller mutates, final normalization, or the final panorama bytes. It is not a reason to insert the isolated signed mask arithmetic or the YUV/i16 plane code into the current RGB renderer. Exact production blending still requires a native runtime fixture that captures the three records at collapse entry and an end-to-end output comparison.

## Capture orientation and source sidecar

The original Java still flow has two rotation snapshots. It calls native AddImage with a pose before requesting the still; p000.exk later samples a 4×4 renderer matrix in the JPEG callback, writes nine selected entries from that matrix to orientations.txt, and appends a float32 checksum. The native reader compares the tenth field with the sum of the nine values using an absolute tolerance of 0.001.

The current app keeps the pose sampled in Camera.ShutterCallback for both registration and the persisted quaternion. CaptureStore.writeOrientations() reconstructs a 3×3 matrix from that quaternion, applies D*R*D with D=diag(1,1,-1), writes nine float values and a float32 checksum. Its file shape and checksum path are covered by the existing Rust import tests. The equality of that reconstructed matrix to GCam's callback-time renderer matrix, and which GCam snapshot reaches final rendering, remain unproved. Do not switch pose timing or sidecar ownership based on this format-level match alone.

## Guidance, exposure, gallery state, and speed

### Guidance

Native capture chooses the nearest target across all target states, then requires that exact target to be active and inside the hit threshold. The app overlay independently emphasizes the nearest active target. When an inactive target is nearer, the overlay can point toward a farther active target while native capture remains gated by the inactive nearer target. This is a real semantic distinction, but it does not show that the user's reported panorama gap was caused by target placement. The letterboxed-preview direction deadzone correction from PR #5 remains the concrete scan-cue fix; no additional target-policy change is supported without the affected capture session.

### Exposure

The app locks supported AE/AWB before its first still and does not wait for an explicit convergence callback. The inspected stock GCam Camera1 path leaves these locks off. This is a plausible exposure-policy difference, not proof that it caused the darker frames. There is no paired source JPEG/EXIF set here. Orientation does not explain frame brightness on the available evidence; preserve current policy until controlled same-scene captures provide shutter, ISO and white-balance metadata.

### Foreground service

The app writes and renames local panorama.jpg before gallery publication. Opening that local image therefore does not prove the MediaStore write has finished. GalleryPublisher.publish() returns only after copying the output and clearing IS_PENDING; the service then persists complete and publishes the terminal state. No ordinary successful path leaving the foreground notification at “saving” was found. A synchronous or stalled MediaStore operation has no per-operation timeout, and API 35 can time out in the small gap after publication but before terminal state. That timeout path removes the foreground notification and can mark the task failed; it does not explain a stale saving card. A device trace that distinguishes local output from MediaStore URI is required before changing completion semantics.

### Speed and seam progress

The renderer already caches per-pixel seam-mask neighborhoods and reuses them across sources; its direct-weight oracle tests are bit-exact. This reduces repeated mask sampling, but no on-device wall-clock gain has been measured. Native progress advances by indexed source passes, including skipped/empty passes; it is not a count of successful blends or an ETA. Existing app UI reports seam work as stage-local progress. No additional safe speed change is supported without device timings split across alignment, seam solve, blending, encoding, and gallery publication.

## Branch and port status

The local app workspace had a one-commit feat/guidance-progress-performance branch based on continuation/189. It was fast-forward merged into continuation/189 at 9ab2e7612a10f9137d9c00dfe3e2e8dbe95c82e1, bringing the verified double-precision gamma LUT change into the active local branch. That merge is local to this workspace snapshot; it does not change the already reported upstream PR state.

The signed mask coefficient helper and source-pyramid builder remain isolated testable Rust helpers, not production renderer integrations. The existing compiled Rust test executable passes 244 tests. A fresh Cargo build cannot be run in this environment because Cargo is unavailable on PATH. Gradle and Android-device validation are also unavailable here.

## Reproduction and validation

From the workspace root:

    PYTHONPATH=analysis-deps python3 decompile189/research/photosphere/checkpoint201/native-mask-plane-join.py
    python3 decompile189/research/photosphere/checkpoint195/yuv-blender-parent-join.py
    PYTHONPATH=analysis-deps python3 decompile189/research/photosphere/checkpoint187/native-mask-provider-lookup.py
    PYTHONPATH=analysis-deps python3 decompile189/research/photosphere/checkpoint197/native-region-overlap-static.py
    target189/debug/deps/photosphere-550ce205097dd89a

The first four commands passed their hash-pinned static instruction assertions. The compiled Rust unit-test binary reported 244 passed, 0 failed. These checks do not replace a fresh Cargo build, Android instrumentation, native runtime plane capture, or a device image comparison.

## Remaining 1:1 requirements

- Execute the native parent/accumulator path with distinct mask and three-plane patterns and capture the exact planes at collapse entry.
- Resolve final YUV normalization and compare final native output with a controlled multi-frame fixture.
- Capture paired stock-GCam and app sessions with source JPEGs, orientation matrices, target IDs, device/FOV calibration, and EXIF exposure values.
- Reproduce the reported gallery stall and record whether the openable image is the local output or the published MediaStore item.
- Measure capture, alignment, seam, blending, encode, and gallery timing on the target phone.

Until those fixtures exist, complete 1:1 behavior and image equality remain unverified.
