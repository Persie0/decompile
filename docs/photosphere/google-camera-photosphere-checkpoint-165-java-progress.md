# Photo Sphere progress contract — checkpoint 165

Date: 2026-10-20  
Target: Google Camera 8.8.225.510547499.09 (version code 66251366)  
APK SHA-256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`  
`liblightcycle.so` SHA-256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`

This note records read-only inspection of the existing JADX source archive and the native progress evidence in the 160–164 checkpoint documents. No code, tests, device app or remote repository were changed.

## Confirmed Java callback contract

The original Java callback path is:

`LightCycleNative.Init(..., LightCycle$LightCycleProgressCallback)` → native callback `LightCycle$LightCycleProgressCallback.onProgress(sessionId, percent)` → registry lookup by stitching session ID → update that session's processing item.

- **JNI declarations:** `decompiled/google-camera/8.8.225.510547499.09/sources/com/google/android/apps/lightcycle/panorama/LightCycleNative.java`, lines 22, 40 and 52: `CreateNewStitchingSession()` returns an integer ID; `Init(..., callback)` accepts the progress callback instance; `RenderNextSession(int)` returns boolean.
- **Callback dispatch:** `.../sources/com/google/android/apps/camera/legacy/lightcycle/panorama/LightCycle$LightCycleProgressCallback.java`, lines 19–35. `onProgress(int sessionId, int progressInt)` looks up `exh.f20736c[sessionId]`; for an active `eya` record it locks the associated `eyb.f20942b` terminal flag, returns if already terminal, otherwise calls `gxx.mo9652b(kbb.m13897c(progressInt))`. It compares the current output file length with the previous length and calls `gxx.m9945K()` if the length changed, then calls `eyb.m8039h()` (a pause/semaphore gate).
- **Percent representation:** `.../sources/p000/kbb.java`, lines 8–11, 27–39. `m13897c(int)` clamps values above 99 to 99 and validates nonnegative values; the result's `toString()` is a percentage string. Thus callback input is already integer percent units. Java does not set 100 through this callback path. A separate constant `kbb.f35512a` represents 100.
- **Render-task registration and finish:** `.../sources/p000/eyb.java`, method `mo7366d(Context)`, lines 133–141: create ID, initialize progress to 0, register `new eya(task, initialOutputLength, file)` under that ID, and call `RenderNextSession(id)`. After rendering it reads `session.meta` and applies EXIF/XMP. Both normal and throwable exits (lines 515–532) set `eyb.f20942b=true`, call `gxx.mo9869A()` and `gxx.m9930G()`, then notify task listeners. The task body does not explicitly submit 100 or remove the progress-registry entry; later callbacks for that task are ignored because the terminal flag is true.
- **Meaning of task finish:** `.../sources/p000/gxx.java`, lines 28–35: `mo9869A()` is the Photosphere capture-session “finish” lifecycle transition and queues session work; `m9945K()` queues an `updatePreview` only when the capture session has started. Java source names and call position establish separate lifecycle notifications; the implementation of the UI progress consumer remains behind the task/session interfaces.
- **Final-task scheduling:** `.../sources/p000/eym.java`, lines 25–41. The non-calibration branch constructs `eyb`, attaches `fnv`, and schedules the task through `foc.f22872c.mo9647b(eyb)`. Calibration instead calls `CalibrateFieldOfViewDeg(sessionDir)` synchronously and stores a positive preference; this path bypasses stitching progress registration. `fnv.mo3483a` removes the output path from its enclosing task map and detaches itself from `eyb` (`.../sources/p000/fnv.java`, line 24 onward).
- **Global callback registry:** `.../sources/p000/exh.java`, fields `f20736c` and `f20737d`: the integer-keyed map is static; the callback instance passed to native `Init` is static. `.../sources/p000/eya.java` stores the initial output-file length, the output file and its owning `eyb`.

The Java callback runs only while the registered task is nonterminal, and it synchronizes task/UI state on the `eyb` terminal flag. The output-file-length check is a preview refresh trigger, not a documented progress equation.

## Native progress ranges: confirmed constants vs interpretation

The native checkpoint notes establish these values and boundaries:

- In native `FUN_0021b5f4` (Ghidra VA `0x0021b5f4`), `session+0x88` is called as a progress-callback receiver after a handled image, with fraction:
  `0.9f * float(aligned_count) / float(total)`.
  The count increments at `session+0x80`. This exact equation is recorded in `docs/photosphere/google-camera-photosphere-checkpoint-150-151-session-alignment-java-persistence.md`, §1, and `docs/photosphere/google-camera-photosphere-implementation.md`, §10.
- Native helper construction near raw ELF `0x340560` receives `(0.0f, 0.2f)` during capture/session setup and `(0.2f, 0.95f)` from JNI `RenderNextSession`. The call-site constants and RTTI string `RangeProgressUpdater` are recorded in `docs/photosphere/google-camera-photosphere-reverse-engineering-log.md`, “Render progress intervals — strong inference”; the later consolidated implementation note (§15 and the clarification around lines 1311–1382) still labels these as believed progress partitions / range-plumbing. JNI float bit patterns are `0x3e4ccccd = 0.2f` and `0x3f733333 ≈ 0.95f`.
- The ordinary render-manager chain is JNI `RenderNextSession` → manager vtable `+0x20` → `SessionRendererQueueImpl` vtable `+0x18` (`0x11976c`) → owned renderer, with render executed after releasing the queue lock. See `google-camera-photosphere-checkpoint-160-162-render-manager.md`, §3. This locates the render stage but does not prove the updater callback's exact local-to-global formula.

**Not established:** the linear transform `start + (end-start) * local_fraction`; Java's percentage conversion from native float; whether the capture interval represents alignment alone; clamping, callback cadence under failures; a terminal native 100%; or a 95–100% save/metadata interval. The reverse-engineering log documents 95–100% for save/metadata as inference only. The Java callback's `kbb` converter accepts an integer percent, but does not establish how native produces that integer.

The reported incremental formula's `0.9f` is a verified fraction in that specific native alignment path. It must not be treated as a verified global Java UI percent or conflated with the .2/.95 range arguments. Likewise, native's unrelated +0x18 virtual dispatches must be typed by receiver: the progress receiver at `session+0x88`, storage writer, thumbnail creator and stitcher use different objects.

## Clean-room host implications

- Expose factual stage-local work units to the host, such as `alignment completed / total`, `render tiles or passes completed / total`, and explicit task states (`queued`, `running`, `succeeded`, `failed`, `cancelled`). Keep these independent from any stitcher/render lock so UI polling cannot block expensive work.
- Treat Java completion as a task lifecycle event, separate from the last percent update. A compatible host can mark success only after the full task returns successfully; do not fabricate a 100% callback or infer the original terminal percent from `mo9869A()`.
- Keep capture, render, save and metadata stages explicit and monotonic in the clean-room host. Do not apply original progress weights unless the host intentionally opts into a clearly labeled approximation. The native .0/.2/.95 values are stage-range evidence with incomplete updater semantics, not a validated host weighting spec.
- Keep UI-thread marshalling in the host adapter. The retrieved Java code updates processing state in the callback path but does not establish that native callbacks are dispatched on the UI thread.

## Source archive and verification record

Repository/ref: `Persie0/decompile`, `research/photosphere-160-162`. README at `decompiled/google-camera/README.md` identifies JADX 1.5.6, source-only output, 11,855 Java files and a 26-part archive; stated reconstructed ZIP size is 12,693,580 bytes and its SHA-256 is `e3893733c41acc88442424bd6649a51f62f6ad0fcc176b78c155500ccbfd0b65`.

I inspected the GitHub contents listing for the 26 archive chunks, read central-directory metadata from parts 022–025 to locate the relevant ZIP entries, and downloaded/extracted only source-bearing parts 001, 002, 003, 006, 010, 017 and 018. Base64 content was decoded, the target ZIP entries were inflated individually, and their paths, declared compressed/uncompressed sizes, Java package/class names and method bodies were checked. These are the GitHub Git blob object IDs returned for each chunk (not file SHA-256s):

| Chunk | Git blob object ID | Relevant entries |
|---|---|---|
| part-001 | `3f51d64db5f097b156bf689dcc69ddc07ef96858` | `LightCycleNative.java` |
| part-002 | `9d5a72bdda8d4146a2ef3d189b5b8bfc6f9c842e` | `LightCycle$LightCycleProgressCallback.java` |
| part-003 | `26d756a57eeb6dc294cd0fbe0f77c91e8fc06b2b` | `kbb.java`, `gxx.java` |
| part-006 | `94f8d5e638a0a844f8c75a76ae335aff7fc9db6c` | `exh.java` |
| part-010 | `c847cef621ee9eb13169ce4ad25b89d789023c69` | `eym.java`, `fnv.java` |
| part-017 | `0b9d49b8942c8dd513b954b418880d0d51384567` | `eyb.java`, `fcp.java` |
| part-018 | `fd9e25679bf30e8ac7d9ca743cac64e6eaccb43d` | `eya.java` |

For ZIP central-directory indexing only, parts 022–025 were also read: 022 `9ef634fc2e171af1d0eba5f75b190e7887d862f0`, 023 `fafc390250d6b07faedc1134cdba41d30205ba0e`, 024 `2aabe0b000f9257b8d97028013443c203b6acfac`, 025 `75ff95fe0ea68b85b4dcad7adbc523ffee5a9e7e`.

The whole 26-chunk archive was not reconstructed, so its README SHA-256 was not independently re-verified here. Native evidence is from the cited pinned-binary checkpoint notes; no native callback source file or device run was inspected in this pass.
