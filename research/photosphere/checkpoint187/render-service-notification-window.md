# RenderService notification window review (0.8)

## Finding

There is a narrow, concretely reachable interval in which the Activity can open the newly published JPEG while notification 42 still displays “Saving to gallery.” `RenderService.render()` persists `status=complete` and `output_uri` at `RenderService.kt:103`, then publishes `RenderProgress("complete")` at line 104. `CaptureActivity.tick` independently reloads the store and exposes Open when status is complete (`CaptureActivity.kt:52-58, 484-505`); `openPanorama()` immediately launches the URI (`:479-482`). Since the store write precedes notification publish, the UI can observe the completed record between those two service operations and the user can tap Open before the worker publishes the terminal notification.

This is a logical interleaving established from the current code, not a device reproduction. Its practical extent is bounded by the next `publish()` call: notification 42 changes to the terminal Complete state as soon as line 104 runs. The same-ID terminal guard (`RenderService.kt:162-168`) rejects a late “saving” update from an already-running progress poll. The scheduled poll is also cancelled after `stitch()` returns (`:89-92`); a poll that was already executing is still covered by the terminal guard.

After render teardown, `finally` snapshots terminal progress, closes the engine, removes the active job and progress record, and posts main-thread cleanup (`:109-129`). If the queue is empty, cleanup removes foreground notification 42 with `STOP_FOREGROUND_REMOVE` and posts the result under notification ID 43. The terminal notification is non-ongoing and auto-cancelling (`:147-160`). Thus this interval can expose a stale Saving label at the instant the external viewer opens, but it does not leave a persistent Saving notification after terminal publish/cleanup in the traced successful path. Notification 43 may remain after opening from the Activity; it is titled Complete, not Saving.

## Focused trace

`notification_window_probe.py` transcribes the ordering and terminal guard, then checks two in-flight poll orders. It is a small standalone model, not an Android instrumentation test. Results:

```text
notification while image opens={42: 'saving'}
persist-before-publish window: store complete -> UI reload exposes Open -> open image -> publish complete -> cleanup
  opened=True, progress=complete, notifications={43: 'complete'}
poll/terminal order: poll saving -> publish complete -> cleanup
  opened=False, progress=complete, notifications={43: 'complete'}
  accepted=[True, True]
poll/terminal order: publish complete -> poll saving -> cleanup
  opened=False, progress=complete, notifications={43: 'complete'}
  accepted=[True, False]
```

The first trace intentionally places the UI action in the write/publish gap; notification 42 is still Saving during `openPanorama()`, then becomes Complete and is removed during cleanup. The second trace confirms a saving poll cannot overwrite Complete regardless of which side acquires the synchronized `publish()` first.

## Queue and startId review

Valid starts come from `RenderService.start()` after the Activity has completed capture (`CaptureActivity.kt:414-435`); the service is private (`AndroidManifest.xml:21-22`). `onStartCommand()` adds the ID to the instance queue before submitting work (`RenderService.kt:30-45`). Final cleanup removes the ID, then its main-looper runnable checks queue emptiness before stopping foreground (`:117-128`). Android delivers `onStartCommand()` on the service main thread; the cleanup runnable is also posted to that looper. A queued start processed before cleanup's check makes the queue nonempty, so that cleanup preserves foreground state. A start processed after cleanup runs is a later start and re-enters `onStartCommand()` to establish foreground state for its own queued work. I found no current Activity path that replays the same ID while active: `start()` rejects IDs already in `activeIds`, and the UI also checks `RenderService.isProcessing()`.

Malformed starts call `stopSelfResult(startId)`; malformed intents are not emitted by the Activity and the service is not exported. The normal completion path uses `stopSelf()` after queue-empty check rather than `stopSelfResult()`. I found no reachable same-process UI ordering that lets this callback interleave with another `onStartCommand()` callback on the main looper. This static review does not test OEM scheduling or Android framework notification rendering.

## Scope and negative findings

- Confirmed by source: saving is the last nonterminal stage before gallery publication; durable complete state becomes visible to the Activity before notification 42 is updated to Complete.
- Confirmed by source/model: after terminal publish, a delayed same-ID saving poll is rejected; after final cleanup, 42 is removed and successful terminal state is moved to 43.
- Not found: a normal-success control path that leaves notification 42 at Saving after `publish(complete)` or after its cleanup runnable runs.
- Not tested: a physical device trace, notification shade state, notification permission denial, process death/OEM service behavior, or user-timing reproduction of the narrow UI gap.
- No application source was changed.
