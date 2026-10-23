# Original Google Camera PhotoSphere processing notification lifecycle

Sources below are from `research/google-camera-8.8.225.510547499.09.zip`, an Android 14 Pixel Camera 8.8.225.510547499.09 JADX source archive (11,855 Java entries; archive README records the input APK SHA-256 as `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`). JADX reports 41 reconstruction errors, so details from heavily decompiled control flow are qualified below.

## Foreground notification lifecycle

`com/google/android/apps/camera/processing/ProcessingService.java` creates the `processing` channel and an ongoing notification builder in `onCreate`. `onStartCommand` calls `startForeground(2, builder.build())`. Progress callbacks `mo4250a(kbb)` and `mo4251b(ihb)` set progress or stage text and call `m4252c()`, which updates notification ID 2 through `NotificationManager.notify(2, builder.build())`. The builder is ongoing; the callbacks update the same notification rather than creating a terminal result notification.

The service removes the foreground notification in `onDestroy` with `stopForeground(true)`. The queue manager `p000/gqq.java` tracks running/shutting-down/destroyed service state and restarts when work arrives during shutdown. In `p000/gqn.java`'s processing-thread branch, the worker pops queue tasks, runs each task's `mo7366d(context)`, and loops. When the queue is empty it marks the processing state idle/shutting down and reaches `stopSelf()`; `ProcessingService.onDestroy` then removes ID 2 when no restart is pending. The decompiled worker's `try/finally` structure is imperfect, but the queue manager's explicit shutdown/restart state and `onDestroy` empty-queue check support this lifecycle.

There is no separate complete notification in `ProcessingService` source. The user sees the ongoing progress notification while tasks are queued or running; it disappears when the processing service is actually destroyed.

## PhotoSphere finish and task handoff

The PhotoSphere UI completion path is in `p000/foa.java` and `p000/foc.java`. On handler message 104, `foa.handleMessage` obtains the temporary mosaic path, computes elapsed capture time, and calls `LightCycleNative.FinishCapture(...)` synchronously. It then clears a native capture flag, starts `new eym(localSessionStorage, new fya(foc, localSessionStorage), null).start()`, and calls `foc.m8614E()` without joining that thread.

`p000/eym.java` is that background handoff. In its normal (`!foc.f22828G`) path it constructs `p000/eyb.java` (`LightCycleStitchTask`), registers a `fnv` completion listener, and submits the task through the PhotoSphere processing manager. `eym` returns after queueing; the UI's `m8614E` capture reset/restart and the stitching worker are separate asynchronous lifecycles.

`eyb.mo7366d(context)` performs `LightCycleNative.RenderNextSession(...)` synchronously, reads the generated session metadata, and edits XMP metadata in the rendered panorama. Its normal and exceptional completion blocks both call `gxx.mo9869A()`, enqueue the session's `ImageShadowTask` with `gxl.m9930G()`, and then invoke registered task listeners. The `fnv` listener removes the session directory from the PhotoSphere's in-progress set and unregisters itself from the task. The `eyb` task callback therefore follows the native render and its local metadata edits, but it occurs after scheduling the capture-session save, not after an explicit wait for that save.

## Save/publish ordering and its limit

`gxx.mo9869A()` (`p000/gxx.java`) marks the capture session finishing and submits `gxw` to the capture-session executor. `gxw` reads the rendered JPEG from the temporary output file and calls `gxx.mo9912r(...)`; that method queues `apv` on the same executor. In the successful `apv` path, the encoded bytes are written through the session's `gyj` storage item, `gyj.m9977b()` marks the item `PUBLISH`, and the session completion future is resolved. `gyj`/`gyn` manage the backing media-group storage transaction.

After scheduling this save, `eyb` queues `grj` (`ImageShadowTask`) on the ProcessingService queue. `grj.mo7366d` waits, up to five minutes, for its `gqi` counter to reach zero. The counter is adjusted by the image-shadow association/reference machinery (`grc`, `grx`, and `grb`), which suggests the barrier covers outstanding image-shadow work. However, the decompiled source does not prove that this counter joins the specific `gxx`/`apv` storage publish future. I found no explicit `Future.get`, latch, or session-publish callback wait in `eyb` before its listener fires.

Thus, the exact source-backed order is:

1. `FinishCapture` and `RenderNextSession` return synchronously; panorama XMP editing completes inside the `eyb` task.
2. The task schedules the final capture-session save, enqueues the image-shadow barrier, and fires its task callback.
3. The ProcessingService worker drains queued work; the foreground notification is removed only when the service is destroyed after the queue is empty.
4. The separate capture-session executor writes/publishes the JPEG through its storage backend. The image-shadow barrier may transitively wait on related work, but the source does not establish that it joins the final storage publish operation.

This differs from a service that marks the product complete only after an awaited MediaStore/gallery publish. In the recovered code, the FGS teardown is queue-drain-based; its relation to the last output publication is likely coordinated through the session/shadow machinery, but cannot be stated as a verified join from the decompiled source alone.

## Relevant source paths

- `sources/com/google/android/apps/camera/processing/ProcessingService.java`
- `sources/p000/gqn.java`, `gqq.java`: serial task queue and service shutdown/restart
- `sources/p000/foa.java`, `foc.java`: PhotoSphere finish message and UI continuation
- `sources/p000/eym.java`, `eyb.java`, `fnv.java`: background handoff, stitch task, and task callback
- `sources/p000/gxx.java`, `gxw.java`, `apv.java`: capture-session final save path
- `sources/p000/grj.java`, `gqi.java`, `grc.java`, `grx.java`, `grb.java`: image-shadow task and outstanding-reference barrier
- `sources/p000/gyj.java`, `gyn.java`, `gym.java`: output-item publication state and media-group storage
