# Foreground notification and packaged smoke final review

**Follow-up qualification:** [reachability review](service-start-race-followup.md) found no current user-flow path to the inter-job scheduling window below. It remains a defensive API/queue concern, without an observed lost job or 0.7.1 user-facing failure. Final run39706561356 passed the real service and packaged camera notification checks.

## Finding: queue-drain cleanup can stop on work already accepted by `start()`

`RenderService.start()` adds the new capture ID to the static `activeIds` set and stores its engine before calling `startForegroundService()` (`RenderService.kt:188–195`). The actual service instance adds that ID to its private `queued` set later in `onStartCommand`.

At render completion the worker removes the current ID from both sets, then posts main-thread teardown. The posted callback tests only `queued.isEmpty()` and calls unconditional `stopSelf()` (`RenderService.kt:117–128`). If another thread accepts new work between the worker removal and the service's next `onStartCommand`, `activeIds` already includes it while `queued` is still empty. The callback can therefore remove notification 42 and stop the service during the new work's dispatch. Android will usually re-deliver/recreate a started service for a pending start request, but unconditional `stopSelf()` is explicitly not protected against a newer start ID; this leaves a narrow inter-job race around engine/service ownership. A follow-up should account for work already in `activeIds` and use a start-ID-aware stop condition. No product edit was made here.

## Terminal instrumentation assertions

The lifecycle test locates ID 43, requires completion title/text, rejects `FLAG_ONGOING_EVENT` and `FLAG_FOREGROUND_SERVICE`, verifies progress max is zero, separately asserts ID 42 is absent, checks `isProcessing` is false, and opens the published content URI. The active-notification API is valid for an app's own notifications, and the test grants `POST_NOTIFICATIONS` on API 33+. These assertions cover the requested result and old foreground-card removal. I found no concrete assertion/API defect.

## Packaged camera smoke

The smoke script samples active notification text while the real two-source render runs, checks a measured blending percentage and a measured seam percentage plus completed/total count, then waits until ID 43 is listed while ID 42 is absent. It also checks session reuse, unchanged source hashes, a MediaStore URI, decodable GPano JPEG dimensions, and expected 4:2:0 layer sampling.

The shell query and key parser are compatible with Android 14/15 AOSP behavior: `cmd notification list` prints active notification keys, and `StatusBarNotification` keys have the `userId|package|id|tag|uid` shape. The script's regex selects IDs 42/43 for this package and correctly tolerates a null tag string.

One test-stability risk remains: native progress polling is at 200 ms, and the seam assertion requires at least one sampled `Finding seams … N% (n/N)` update. A short seam stage can complete between samples; the project docs already acknowledge that short stages may be missed by polling. The public camera smoke uses the full compatibility profile and two sources, which should make this a meaningful observation, but only the current emulator run can establish whether it is consistently long enough. This is a risk note, not a proposed relaxation of the gate.

## Verification scope

Read-only source review only. Parent reported Android JVM/lint and package/native build steps passed in run `39706561356`; at review time the emulator camera flow was still running, so this note does not claim that smoke passed.
