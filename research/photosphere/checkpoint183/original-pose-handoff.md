# Original Photo Sphere pose handoff: preview, still capture, and orientation log

## Result

The Java path does not freeze one pose and pass it through the whole capture. It passes a pose-like 3×3 matrix returned by `ProcessFrame` straight to `AddImage` for the accepted preview frame, then starts an asynchronous still-capture worker. The later JPEG callback independently samples the latest live sensor-filter matrix and writes that as the row in `orientations.txt`. The two pose reads are therefore from different call sites and are not explicitly shutter-time synchronized. This is a proven handoff difference; source alone does not prove that the phone moved between those reads or that it caused any particular panorama defect.

The source also distinguishes the preview/render transform from the still-JPEG bytes. Java expands the `ProcessFrame` matrix to 4×4 for a preview texture transform, but `AddImage` receives the original 3×3 array. The JPEG callback passes camera-produced bytes to the writer; Camera2 has a separate `JPEG_ORIENTATION` request path, so the source does not justify calling every saved JPEG a raw, unrotated sensor raster. No actual source-photo metadata/session was available here to establish which backend or orientation setting applied to the uploaded panorama.

## Call sequence and matrices

1. During each render, `exp.java:435-437` calls `eyi.m8046f()`, stores its result, and passes it to `LightCycleNative.SetFilteredRotation()`.
2. In the frame-processing path, `exp.java:976-990` supplies the preview byte buffer and its dimensions to `LightCycleNative.ProcessFrame()`, saves the returned float array, and queries `TakeNewPhoto()`.
3. When that frame is accepted, `exp.java:1000-1024` clones the returned array and expands its nine elements into a 4×4 transform for the preview texture. At `exp.java:1031-1035`, the unchanged clone is passed to `LightCycleNative.AddImage()`.
4. Only after `AddImage`, `exp.java:1039-1043` starts the capture worker. The worker's exposure request is later issued through `exm.m8006d()` (`exm.java:262-264`), which calls `bnq.mo2732q(...)` with shutter and JPEG callbacks. Thus the selected preview frame and the still exposure are separate operations with autofocus/camera latency between them.
5. The JPEG callback `exk.mo2774a()` (`exk.java:20-34`) calls `eyi.m8046f()` again at callback time, extracts its 3×3 submatrix, and writes nine values plus a checksum to `orientations.txt` (`:35-43`). It posts the JPEG byte array separately to the writer (`:47-48`). There is no saved matrix argument from the accepted `ProcessFrame` passed into this callback, and no timestamp-to-frame association in this code.

`eyi.m8046f()` (`eyi.java:121-135`) refreshes its cached matrix from the sensor filter when updated, converts it to floats, applies a fixed 90° X rotation, then applies `f20974k` about Z and returns the product. `f20974k` is initialized from the device/orientation provider during Photo Sphere setup (`foc.java:624-635`). This is a sensor-to-camera/display-coordinate transform; it is not itself an instruction to rotate JPEG pixels.

## First frame, Begin, and undo

The session setup initializes the sensor-filter object and `f20974k`; render code then feeds its live matrix to native code per frame. In the inspected Java path there is no separate first-frame pose snapshot used by `ProcessFrame` or `AddImage`. The newly introduced planned-axis gate must therefore use the app's persisted initial plan pose until a first source pose exists; the first captured source pose is a later, valid anchor once stored.

Undo (`exm.m8005c`, `exm.java:226-258`) decrements the source count, removes the last capture record, truncates `orientations.txt` to the remaining rows, and sets `f20750G=true`. The capture worker checks that flag to force autofocus on the next photo; the next accepted frame and its later JPEG callback still sample the ongoing live sensor filter. The Java undo path does not reset the filter to the old first-source pose. With no retained source after undo, a target planner based only on a source row would have no anchor, which is why falling back to the persisted plan pose is appropriate.

## JPEG raster/orientation boundary

`exk.java:47-48` forwards the JPEG callback bytes. The ordinary writer (`ewo.java:176-191`) writes those bytes directly; `GalaxySZ` is a special case that decodes/recompresses them at JPEG quality 100. The writer does not apply the `eyi.m8046f()` matrix to the pixels. However, the archive's generic Camera2 implementation configures `CaptureRequest.JPEG_ORIENTATION` (`bmr.java` cases 502/503; `cwk.java:105-120` also sets the key). That is a distinct camera-output orientation control. The examined Photo Sphere Java caller does not pass its saved sensor matrix to this request; do not equate the callback orientation row with an EXIF orientation tag or assume all camera backend outputs share the same raster axes.

The Camera1 setup `ewt.m7956a()` applies a display orientation to the camera configuration (`ewt.java:113-120`), which is used for preview display. The exact device/backend behavior for still JPEG orientation cannot be recovered from this caller alone. The safe conclusion is limited to two separate transforms/paths: sensor pose used for native capture alignment and camera API orientation used for preview or JPEG output.

## Consequence for the axis-gate fix

The planned raw-camera axis is a sound no-source fallback because the original app does not persist a Java-side pose snapshot for its first accepted preview frame. Once a first source quaternion is committed, use that source pose as the reference; after undo removes it, fall back to the persisted planned pose. This avoids substituting current live pose or display rotation for the plan. The pose/log timing gap is real in the original Java path, but it is not evidence that a particular saved JPEG was captured at a different orientation than its logged row.

## Evidence limits

- The recovered Java does not expose native `ProcessFrame` internals, so the exact interpretation of its returned nine floats is bounded by the JNI boundary. The Java caller demonstrates that it is consumed as a 3×3 capture/preview matrix and passed unchanged to `AddImage`.
- The source does not latch a sensor pose at the camera shutter timestamp. The callback's later live-filter sample could match the exposure pose if the phone is stationary; no movement or mismatch magnitude is established.
- The generic Camera2 `JPEG_ORIENTATION` code proves that backend path exists, not that it was used by the device/session attached to the uploaded image. No source JPEGs or their EXIF/XMP were available for that determination.
- This Java timing observation alone does not explain the uploaded PhotoSphere image's missing regions, orientation, or coverage.
