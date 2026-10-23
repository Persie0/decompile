# Render service terminal notification lifecycle

## Finding

`RenderService` publishes a terminal `complete` or `failed` notification, then closes the native engine, removes processing/progress state, and posts foreground-service cleanup to the main thread. The foreground notification uses one shared ID for every queued capture, and engine progress polling runs on another executor. Detaching that shared notification can retain a stale foreground "Saving to gallery" card. Completion cleanup now removes foreground ID 42 and posts the terminal state as ordinary notification ID 43. This occurs only after the queue-empty check, so the terminal card cannot replace a later capture's progress. Accepting a new job cancels any older ID 43 result.

## Change

`RenderService.kt` captures the terminal `RenderProgress` before native teardown, calls `stopForeground(STOP_FOREGROUND_REMOVE)`, and posts the captured terminal state under ID 43. The existing active-ID cleanup, queue behavior, failure handling, timeout handling, and polling cadence are unchanged.

Added `RenderServiceLifecycleTest.kt`, an instrumentation test that runs a one-image render through the actual foreground service. It waits for the persisted complete state, `isProcessing == false`, removal of notification 42, and terminal notification 43, then asserts the text/title are complete, the ongoing and foreground-service flags are clear, and the published gallery image opens.

## Verification

Attempted `bash ./gradlew :app:testDebugUnitTest :app:compileDebugAndroidTestKotlin --no-daemon` from `engine/android`. The wrapper could not download Gradle 8.9 because network access is unavailable (`java.net.SocketException: Network is unreachable`), so Android compilation and instrumentation execution remain unverified locally. The workspace has no configured Android SDK. The source edits are limited to the owned service file plus the new lifecycle test.
