# RenderService accepted-start / queue-drain race follow-up

## Reachability in the app

The service is `android:exported="false"`. The only production caller of `RenderService.start()` is `CaptureActivity.render()`. That method sets `busy=true`, transfers its engine, and starts exactly one job for the activity's current capture. While processing, `updateControls()` disables both retry/start and new-capture actions using the static `RenderService.isProcessing(id)` check. The activity's periodic state refresh runs every 500 ms, while service cleanup is posted immediately after the worker removes its active ID. A normal user must then create a new capture and take photos before another render can start.

I found no current user-flow path that can issue a second render in the tiny interval between the final worker's `activeIds` removal and the main-thread queue-drain callback. There is one production call site, no cross-app service caller, and no exposed queue/retry entry point during processing. The race is theoretical under current app flow, though it is reachable by concurrent/direct uses of the public companion `start()` API and by a future multi-capture queue.

## Android stop semantics

Android's `Service.stopSelfResult(startId)` is designed for this case: it returns true and stops the service only when the supplied ID matches the most recent start request; otherwise it returns false. Android's service documentation also states that it avoids stopping when a client start request has not yet been observed by `onStartCommand`. See the [API reference](https://developer.android.com/reference/android/app/Service#stopSelfResult(int)) and [services guide](https://developer.android.com/develop/background-work/services#Stopping).

The worker's posted cleanup should therefore use both pieces of state: the service-local queue and the process-local accepted-work set (`activeIds`). It should then use a start-ID-aware stop, and remove foreground notification 42/post terminal notification 43 only when the stop decision confirms that no newer start request is pending. Track the newest valid `startId` in `onStartCommand`; if `stopSelfResult(latestStartId)` returns false, leave notification 42 intact and defer terminal publication until a later queue-drain callback. This closes the pre-`onStartCommand` window (`activeIds`) and protects a start request that reaches ActivityManager between the queue check and stop call (`stopSelfResult`).

The accepted ID is placed in `activeIds` before the `Context.startForegroundService()` call. If a caller registers work after the empty-set check but before the system receives the service start request, no service-side start ID can protect that instant. In that ordering, the old service may stop first, and the later explicit start should create/restart it; `pendingEngines` is process-static. The app should not lose the capture, but could briefly replace the prior terminal notification while the service restarts.

## Deterministic instrumentation-test shape

A focused real-service test is possible without exposing new production hooks. Start job A normally, then start job B on a background test thread with a small `ContextWrapper` passed to the existing `RenderService.start(context,id,engine)` API. Override only `startForegroundService()` in that wrapper: signal a latch and block before delegating. `RenderService.start()` has already inserted B into `activeIds` and `pendingEngines`, while the service has not received B's intent.

Wait for A's store to become complete and `isProcessing(A)` to become false while leaving the wrapper blocked. Then hold B's start call, allow the main looper to drain the service's completion callback, and sample `NotificationManager.activeNotifications` through a short settle window. The intended assertion is that ID 42 remains active and ID 43 is not posted while B is accepted but not dispatched. Current code instead reaches its empty-local-queue path and removes 42/posts A's terminal card. Release the wrapper, let B's start intent arrive, and assert B completes, its gallery URI opens, and after the queue drains the final result notification appears with ID 42 absent.

This exercises actual service work, notifications, gallery publication, and queued-start delivery. It does not need private-field reflection. To avoid a flaky assertion at the exact map-removal instruction, keep the main looper available while A completes and assert the forbidden notification transition remains absent for a bounded settle period; a fix that checks `activeIds` will keep the foreground ID live throughout.

## Recommendation

Because normal UI cannot generate the interleaving and there is no observed lost job or user-visible failure, classify this as a defensive queue-lifecycle gap rather than a demonstrated 0.7.1 blocker. If queueing multiple captures is intended to remain supported, add the shared-work guard plus `stopSelfResult(latestStartId)` and the controlled-`ContextWrapper` instrumentation regression. If the queue API is not a supported app path, document the assumption and defer the extra release.
