# Checkpoint 183: exposure-lock final review

## CameraCapture lifecycle review

The current implementation applies the per-camera policy from `lockExposureForFirstShutter()` inside `take()`, after autofocus has returned and after the synchronous `beforeShutter()` gate succeeds, immediately before `Camera.takePicture()`. The shutter callback only rechecks the pose/gate; no camera parameters are changed after capture has started. A rejected pre-shutter gate completes without locking and restarts preview, so the camera can continue metering before a later eligible attempt.

`ExposureLockPolicy.firstShutterLocks()` checks AE and AWB support independently. If neither is supported, it records that decision and leaves automatic metering untouched. If either is supported, the camera parameter object is updated only for supported controls. The policy marks itself applied only after `setParameters()` returns; `runCatching` keeps capture running when a device reports support but rejects the update, and the next shutter retries. This is best-effort fallback behavior: no runtime device was available to check how each vendor reports or applies these controls.

The state is owned by one `CameraCapture` instance. `complete()` restarts preview on that same Camera, preserving the applied locks for later stills. `close()` releases the camera, clears `lastFocusPitch`, and resets the policy. `open()` starts by calling `close()`, then configures and starts a fresh preview. `CaptureActivity.onPause()` closes the camera; `onResume()` reopens it for an active capture session. The recovery prompt resumes capture through `begin()`, while the next first shutter makes a new lock decision after the reopened preview has been running. `newCapture()` calls `openCamera()` after clearing the previous session; `camera.open()` again closes/releases any old instance first, so the prior session's lock does not carry over.

One limit remains: Camera1 exposes support flags but no standard AE-converged state callback. The app lets the preview meter before the first shutter, but does not wait a measured duration or verify convergence. Thus the implementation preserves ordinary preview metering until the first eligible shutter and is safer than locking before preview, but cannot guarantee that AE/AWB has fully converged on every device by that shutter.

## Recovered Google Camera caller search

The recovered ZIP checksum is `e3893733c41acc88442424bd6649a51f62f6ad0fcc176b78c155500ccbfd0b65`.

- The Photo Sphere activity path constructs `exm` (`LightCycleController`) in `p000/foc.java:637`; the same start path configures the preview through `ewt.m7956a()` at `foc.java:647-648`.
- `p000/ewt.java:12-18` stores a `bnq` camera controller. In `ewt.java:50-74, 108-120`, the Photo Sphere setup writes focus mode, flash mode, scene mode, picture/preview sizes, and FPS; `ewt.java:110-112` sets JPEG quality to 100. It does not set `boi.f4006w` or `boi.f4007x` (the AE/AWB lock flags).
- The Camera1 capability reader `p000/bni.java:169-174` adds support markers for AE and AWB lock only when supported. The generic Camera1 parameter adapter `p000/bnc.java:199-205` calls `setAutoExposureLock` and `setAutoWhiteBalanceLock` only when those capability markers are present, using `boi.f4006w` and `.f4007x` as their values.
- `p000/boi.java:73-76` declares those values as booleans. Its default constructor at `:84-88` never assigns them, so Java initializes them false. The only direct writes found in the whole Java archive are the copy constructor assignments at `boi.java:183-184`; there is no Photo Sphere write that enables either value. This bounds the recovered LightCycle Camera1 path to unlocked AE/AWB by default.
- A positive lock request exists in the separate Camera2 3A controller: `p000/kik.java:170-185` sends AE/AWB lock=true when its 3A request spec asks for it, after convergence. The controller is wrapped by `kic` and operates on `CaptureRequest`/`CaptureResult`; I found no connection from the recovered legacy LightCycle path (`foc` → `exm`/`ewt` → Camera1 `bnq`) to that Camera2 request path. It is evidence that the app has generic Camera2 lock operations, not evidence that Photo Sphere enables them.

The search covered all 11,855 Java entries in the restored archive for the lock methods, lock-option enum values, Camera2 lock keys, and the two Camera1 state fields. Because JADX output can omit or mis-reconstruct code, and runtime vendor/library paths may be indirect, the conclusion is scoped to the recovered LightCycle/Camera1 path and source archive rather than all possible device behavior.

## Review outcome

The code is internally consistent with the intended capture policy: lock decisions occur before the first shutter, supported controls are handled independently, failures retain automatic capture, and camera release resets both hardware and policy state for recovery/new sessions. Google Camera's recovered Photo Sphere path does not positively set these locks, so the new policy remains an intentional quality improvement rather than a parity behavior. No code changes or test reruns were made during this final review; the root's reported Rust 271 / JVM 50 validation remains the test evidence.
