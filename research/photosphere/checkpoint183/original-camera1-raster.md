# Photo Sphere Camera1 display and JPEG rotation controls

## Finding

For the Camera1 implementation of the Photo Sphere `bnq` camera abstraction, the startup configuration separates the preview display orientation from the still JPEG rotation parameter. The Photo Sphere setup calls `ewt.m7956a(..., true)`, which sends the current display rotation through Camera1 message 502 with `arg2 = 0`. In the Camera1 adapter, message 502 calls `Camera.setDisplayOrientation(mappedDisplayOrientation)` and separately calls `Camera.Parameters.setRotation(0)`.

This establishes that the Photo Sphere Camera1 setup requests JPEG rotation 0 while configuring the preview for the current display. It does not establish that a particular device's driver emitted an EXIF Orientation tag, or that its JPEG raster follows that request exactly. The `foc`/`ewt` path is typed against `bnq`, so this conclusion is conditional on the supplied implementation being `bnb` (Camera1); it does not establish which backend a particular uploaded session used.

## Exact call path

- `foc.mo3774d(bnq)` wraps the supplied camera abstraction in `new ewt(bnq, handler)` (`foc.java:723-725`). On Photo Sphere startup, `foc` calls `ewt.m7956a(windowManager, ..., true)` (`foc.java:647-648`). The same configuration method chooses photo and preview sizes, sets JPEG quality 100, and applies the `boi` settings (`ewt.java:50-120`).
- During that initial configuration, `ewt.m7956a()` gets the platform display rotation via `ggi.m9211c(windowManager)` and posts `new bbt(bnq, displayRotation, 3)` (`ewt.java:113-120`). In this `bbt` Runnable's case 3, it sends `bnq.mo2718c().obtainMessage(502, displayRotation, 0)` (`bbt.java:150-152`). The final zero is the explicit “do not derive JPEG rotation” flag consumed below.
- The Camera1 implementation is `bnb extends bnq` and owns an `android.hardware.Camera` (`bnb.java:3,10,22-32`). Its camera-thread handler `bnc` handles message 502 by first calling `Camera.setDisplayOrientation(...m2788e(displayRotation, true))`, then separately setting the `Camera.Parameters` rotation to `m2787d(displayRotation)` only if `arg2 > 0`, otherwise 0 (`bnc.java:273-281`). Since Photo Sphere posted `arg2=0`, the request is `setRotation(0)` irrespective of the display-orientation value.
- The distinct Camera1 message 503 can directly call `setRotation(message.arg1)` (`bnc.java:283-287`), but the archive-wide Java source search found no `obtainMessage(503, ...)` sender and only the `bbt` sender for message 502. Thus the inspected Java Photo Sphere path does not later replace the initial zero with a sensor-derived still rotation.

## Meaning of the settings

`setDisplayOrientation(...)` is invoked on the `Camera` object and receives a display-rotation mapping. The still-image setting is an independent `Camera.Parameters.setRotation(...)` call. The Photo Sphere `boi` settings object has no dedicated JPEG-orientation member: its relevant fields cover quality, picture/preview dimensions, exposure compensation, focus/flash/scene modes, and AE/AWB flags (`boi.java:45-82`). The Camera1 parameter-application block writes the picture and preview sizes, JPEG quality, metering/focus/flash controls, and picture format, but does not call `setRotation` (`bnc.java:174-235`). The rotation parameter instead comes only from the separate message 502/503 cases.

The sensor pose used by Photo Sphere is another independent transform. `eyi.m8046f()` applies the fixed 90° X rotation followed by the sensor/display-derived `f20974k` Z rotation to the filtered sensor matrix (`eyi.java:121-135`); `foc` initializes `f20974k` from its orientation provider (`foc.java:624-635`). That matrix is used for native alignment and the orientation log, while the Camera1 JPEG rotation request comes from the Camera API adapter message described above. Java source does not apply the sensor matrix to JPEG pixels.

## Scope and limits

- The call chain proves the Camera1 behavior when `foc.mo3774d()` receives a `bnb` instance. The supplied type is the abstract `bnq`; this review does not claim that every Photo Sphere session selects Camera1.
- `Camera.Parameters.setRotation(0)` proves the requested Camera1 still rotation value. Driver compliance, resulting JPEG pixel order, and the exact EXIF Orientation tag require an actual saved source JPEG or device-level evidence.
- The current code's generic Camera2 `JPEG_ORIENTATION` path is outside this finding and is not evidence that Camera2 was active for any Photo Sphere session.
