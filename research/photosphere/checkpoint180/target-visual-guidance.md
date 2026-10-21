# Checkpoint 180 — original target-dot visual guidance

Scope: source-only investigation of Google Camera `8.8.225.510547499.09` Java target drawing and the Android host overlay. No engine or host implementation files were changed. The ELF hash cited in the task is `878feb4…`; this note's claims below are directly visible in the extracted Java source, so no additional native inference is required for the fade.

## Finding

The host should apply the recovered normal-dot fade to each visible active point, using **angular error between the target direction and camera forward**, not distance from screen center. Keep the persistent localized next-target corner badge and selected-target cue. The original Java renderer establishes the fade independently of current target selection: it computes the angle for each target, assigns that target's normal-dot alpha, then draws the default target sprite with that alpha. It separately projects the target to screen coordinates. It draws only targets in front of the camera (`clipW >= 0`), while GL viewport clipping handles points outside the viewport; it does not explicitly reject x/y off-screen coordinates.

This is host visual parity guidance, not a change to the native target-hit or capture gates. The original renderer's in-range target uses an activated sprite cross-faded with the default sprite; it is not evidence that every selected/in-range target is capture-active. The host overlay is deliberately restricted to `states[i] == "active"` and currently also renders its `nearest_active_target` cue on the selected active point. Preserve that active-only host policy because it is grounded in host guidance semantics and should not be weakened by the renderer's separate nearest/in-range index.

## Original Java evidence

- `exy.java:15-18` defines `f20907a = radians(22°)` (fade end) and `f20908b = radians(12°)` (full-opacity radius). `exy.java:127-159` obtains native `GetTargets` / `InitTargets`, builds a target-key-to-orientation map, and uses it for drawing.
- `exp.java:584-598` obtains `LightCycleNative.GetTargetInRange()` and updates the dynamic capture-hit angle separately. This result is used as the selected/in-range visual key later (`exp.java:676-681`); it is not used to compute each dot's opacity.
- `exp.java:598-600` constructs camera forward as `(-rotation[2], -rotation[6], -rotation[10])`. Within the target loop, `exp.java:615-619` transforms target orientation with the camera projection matrix for screen placement, then independently constructs that target's forward direction as `(-targetRotation[8], -targetRotation[9], -targetRotation[10])` and computes `acos(dot(targetForward, cameraForward))`. The angle is therefore **3D angular error to camera forward**, not 2D screen displacement. The source normalizes neither vector here; the target and camera basis vectors are rotation-matrix axes expected to be unit length.
- `exp.java:620-633` establishes normal alpha: angle `< 12°` gives `1`; angle in `[12°,22°)` linearly falls from `1` to `0`; angle `>=22°` gives `0`. The exact boundary comparison is strict in the source at both thresholds, with continuity at the endpoints.
- `exp.java:635-636` sets displayed alpha to that normal alpha except in mode codes 3/4, where it forces `1`; the separate sprite scale is initialized to `1` below 12°, then shrinks linearly to `0.4` by 22°, and remains `0.4` beyond 22°. `exp.java:637-639` has a one-target special case (minimum alpha `0.75`, scale `1`).
- `exp.java:640-665` adds a transient far-away auxiliary visibility floor during the multi-target startup pulse: `max(pulseAlpha, normalAlpha)`, with `pulseAlpha` initially `0.1`, ramping toward `0.9`, then decaying by `0.985` per frame; locked/capture modes skip this pulse. Exact behavior is not needed for a minimal port and is time/state-dependent.
- `exp.java:666-690` perspective-divides and draws only when clip `w >= 0`. The selected/in-range key is drawn with the activated sprite at alpha `normalAlpha` (or a mode override), and then the default sprite at complementary alpha; all other targets draw the default sprite at normal alpha. There is no explicit projected x/y viewport-range test, so normal raster clipping hides off-screen sprites. The 2D point projection and the angular fade are separate computations.
- `exy.java:175-181` sets the mode override for input codes 3 and 4. Calls from `exp.java:944-955` show these correspond to the latter two capture-state modes; do not assume the override applies universally.
- `eyk.java` contains the sprite shader: `uAlpha` multiplies both sampled RGB and sampled alpha. Thus this is actual sprite opacity/tint fade, not just a size change.

## Host mismatch and minimal port

The present Android host in `engine/android/app/src/main/java/at/persie0/photosphere/GuidanceOverlay.kt:46-63` filters to active targets, projects each with `ScreenGuidance.project`, skips `hint.edge`, then draws every on-screen point in blue at `paint.alpha = 255`. It gives the selected point a white ring. This demonstrates the mismatch: target points remain fully opaque at every angle while they remain onscreen, even though the engine's `engine/src/capture.rs:175-190` already exposes the recovered 12°/22° alpha contract. The corner badge / edge cue is drawn independently at lines 65-68 and is based on `selectedHint`.

Minimal recommendation for the next implementation change:

1. For each active target, use the raw camera-space direction already passed to `ScreenGuidance.project` (`right, up, forward`). Its forward axis is `+Z`, so compute `angle = acos(clamp(normalize(direction).z, -1, 1))` in degrees. This is equivalent to the original dot product of the two forward axes. Then call the existing Rust `target_dot_alpha(angle)` or mirror that scalar in Kotlin if crossing JNI is inappropriate.
2. Apply that alpha to only the ordinary dot fill. Keep the selected white ring and persistent localized badge at full opacity so the navigation cue remains readable as the dot fades. Keep edge chevron behavior unchanged; original Java does not draw points behind the camera, while the host intentionally offers an edge-direction cue even for behind-camera next targets (covered by `GuidanceOverlayTest.kt:38-50`).
3. Do not apply the fade to center-point reticle, badge, accessibility text, or capture acceptance. Do not implement the transient far-away pulse, mode 3/4 override, sprite size scaling, or activated/default sprite cross-fade in this minimal patch unless there is a separate UX decision to reproduce those original mode-specific behaviors.

This is the smallest change that closes the proven host mismatch while retaining the established persistent next-corner guidance. It does not establish stock-GCam color, bitmap, size, exact on-device projection, temporal animation, or mode-parity.

## Useful source locations

- Original Java: `research/original-java/google-camera/8.8.225.510547499.09/sources/p000/exp.java:580-690`, `exy.java:12-181`, `eyk.java`.
- Host: `engine/android/app/src/main/java/at/persie0/photosphere/GuidanceOverlay.kt:26-69`; projection: `engine/android/app/src/main/java/at/persie0/photosphere/ScreenGuidance.kt:17-47`.
- Existing scalar: `engine/src/capture.rs:175-190`; thresholds/tests in that module.

