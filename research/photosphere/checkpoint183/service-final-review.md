# Final read-only review: RenderService lifecycle

Reviewed the current service and `RenderServiceLifecycleTest` at source state 54a26a2.

## Findings

I found no concrete queue or terminal-notification defect in the reviewed implementation.

- `queued` is accessed under its monitor. Worker completion removes the finished ID and checks queue emptiness later on the main thread. `onStartCommand` also runs on main, so a newly accepted start cannot slip between the empty check and `stopForeground`/`stopSelf`; if its command wins first, cleanup observes the non-empty queue and leaves ID 42 in place.
- A single progress poll can outlive `polling.cancel(false)`, but `publish` rejects non-terminal stages after the ID leaves `activeIds`, and rejects progress after a terminal stage while the entry remains. Thus a late `saving` poll cannot recreate ID 42 after teardown.
- Final-queue cleanup removes foreground ID 42 before creating ID 43. New accepted work cancels ID 43 only after it has been added to `queued`; duplicate commands return before this cancellation. Queued captures retain the shared ID 42 and do not post an intermediate result.
- Completion becomes durable only after `GalleryPublisher.publish` returns and `CaptureStore.updateStatus("complete")` succeeds. The test checks the persisted status, `isProcessing`, ID 42 removal, ordinary terminal ID 43 flags/content, and opening the gallery URI.

The duplicate-command path does call `startForeground` with a queued notification before discovering that `queued.add(id)` is false. That can temporarily regress ID 42 to "Queued" for a duplicate intent, but it does not dispatch a second render and the normal progress/terminal path supersedes it. I could not establish a path from this behavior to the reported permanently stale notification, so I do not classify it as a concrete defect.

The instrumentation test performs synchronous notification queries and file-store reloads from its test thread, with 100 ms sleeps and a two-minute deadline. That is appropriate for this non-UI lifecycle test. No emulator or Android SDK was available, and the task specified no Gradle/emulator test run.

## Original Java trace status

The initial read of the restored `key-p000` extraction covered only seven helper classes and did not include service teardown. That narrow result is superseded by a full ZIP scan of all 11,855 Java entries. The follow-up trace is documented separately in [original-progress-lifecycle.md](original-progress-lifecycle.md); the original `ProcessingService` and PhotoSphere `foc`/`foa`/`eym`/`eyb` completion path are now available for comparison, with the async publication join caveat recorded there.
