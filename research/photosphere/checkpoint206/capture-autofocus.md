# Checkpoint 206: forced autofocus retry after Undo

## Finding

The original Photo Sphere controller has a forced autofocus retry bit, independent of its pitch-change trigger. Original Undo (`exm.m8005c`) sets it; the next still-dispatch path (`exm.m8006d`) passes through the camera request and clears it. Autofocus is attempted only when the dynamic setting `requires_focus_on_pitch_change` is enabled, and then when either pitch changed by more than 8 degrees or the forced bit is set. This is a conditional behavior difference in the restored app: its Camera1 wrapper only tests AUTO mode plus pitch change, while Undo does not tell the camera wrapper to refocus.

## Original-source evidence

- `p000.exi.doInBackground(Object[])` is the original capture/autofocus sequence. The outer gate checks capture-active and an available camera controller (lines 20–22). Its autofocus predicate is `f20780v && (abs(pitchDelta) > 8.0d || f20750G)` (line 30); the retry path resets its AF state and makes up to three autofocus callback/wait attempts (lines 31–45). Source: [exi.java at checkpoint183](https://github.com/Persie0/decompile/blob/871d81dcdd7238f8b5b8ec52a05a737c394a8540/research/photosphere/checkpoint183/p000/exi.java).
- `exm` constructor line 189 loads `f20780v` from `dhvVar.mo6184l(din.f11643c)`. `din` maps `f11643c` to the key `requires_focus_on_pitch_change`. The constructor has no hard-coded model predicate for this gate; the dynamic-config default and concrete device value were not recovered. `exm.java` and `din.java` were read from the connected `Persie0/decompile` checkpoint183 source tree at commit `871d81dcdd7238f8b5b8ec52a05a737c394a8540`.
- `exm.m8005c()` is Undo (lines 226–258) and sets `f20750G=true` at line 257. `exm.m8006d(bnq)` invokes `bnqVar.mo2732q(...)` at line 263, passing the `exk` instance held in `f20758O` as the JPEG callback, records location/azimuth metadata, and sets `f20750G=false` at line 279. The callback ownership is confirmed by `exk.mo2774a(byte[])` (method starts at line 20), which receives JPEG bytes and posts them to source processing. Thus the original clears on still-request dispatch, not in the JPEG callback. Sources: [exm.java](https://github.com/Persie0/decompile/blob/871d81dcdd7238f8b5b8ec52a05a737c394a8540/research/photosphere/checkpoint183/p000/exm.java), [exk.java](https://github.com/Persie0/decompile/blob/871d81dcdd7238f8b5b8ec52a05a737c394a8540/research/photosphere/checkpoint183/p000/exk.java), [din.java](https://github.com/Persie0/decompile/blob/871d81dcdd7238f8b5b8ec52a05a737c394a8540/research/photosphere/checkpoint183/p000/din.java).
- The source-archive reconstruction recorded at checkpoint 40 has SHA-256 `e3893733c41acc88442424bd6649a51f62f6ad0fcc176b78c155500ccbfd0b65`. The connected checkpoint183 tree supplied the extracted Java missing from local shard 015.

## Restored-path evidence

- `engine189/android/app/src/main/java/at/persie0/photosphere/CameraCapture.kt`: `capture()` calls autofocus only in Camera1 `FOCUS_MODE_AUTO` and when `lastFocusPitch` is null or differs by more than 8 degrees. It permits three attempts and proceeds after failure. A successful autofocus callback updates `lastFocusPitch`.
- `engine189/android/app/src/main/java/at/persie0/photosphere/CaptureActivity.kt`: `undo()` updates the durable session and capture sequence, but does not notify `CameraCapture`.
- Camera capture has separate lifecycle gates: `beforeShutter()` may reject before `takePicture`; the shutter callback rechecks it and the JPEG result is delivered only if it was accepted. Session commit and engine registration then run on a worker. A failed shutter or null/error JPEG must not consume a force-retry request.

## Proposed minimal port

`capture-force-focus.patch` adds `CameraCapture.requestAutofocusRetry()`, sets it only after durable Undo succeeds, includes it in the existing AUTO-mode autofocus condition, and clears it only when the asynchronous result contains a non-null, accepted JPEG. This intentionally retains the bit across shutter rejection, capture error, timeout, and camera close. Original `m8006d` clears earlier, at dispatch; the proposal chooses successful JPEG acceptance because the restored wrapper has explicit rejection/failure paths and the requested recovery should survive a failed attempt. The 3-attempt cap, normal pitch-change predicate, and existing Camera1 mode policy remain as they are. No product source was modified here.

The original dynamic enable setting is not wired by this patch. No source-side config default or per-device value was found, so this patch preserves the restored app's existing autofocus enable/mode policy and only adds the missing force trigger.

## Regression strategy

Use an instrumented camera fake or a small extracted decision helper to cover these state transitions:

| Scenario | Expected autofocus before next still | Retry bit after result |
|---|---|---|
| Successful Undo, AUTO focus mode | Forced even when pitch delta is 0° | Cleared only after accepted non-null JPEG |
| Successful Undo, `beforeShutter()` rejects | Attempted before the rejection gate, then no still | Retained |
| Successful Undo, shutter-time gate rejects | Focus may have run; no accepted JPEG | Retained |
| Successful Undo, camera error / timeout / null JPEG | Focus may have run | Retained |
| Successful Undo, accepted JPEG | Forced focus, then still | Cleared |
| Failed Undo | Existing pitch-only decision | No new force request |
| No force request, pitch delta ≤8° / >8° | Existing behavior unchanged | Unchanged |
| Non-AUTO focus mode | No `autoFocus()` call under current app policy | Retained for a later eligible capture |

Also verify the retry loop remains capped at three callbacks and continues to the still after three failures. A physical-device comparison remains unrun; the dynamic original setting's device value is unknown.
