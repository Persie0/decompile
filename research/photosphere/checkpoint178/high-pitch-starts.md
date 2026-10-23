# High-pitch Photo Sphere startup parity

Date: 2026-10-21. Scope: determine whether the host's new-session `abs(pitch) > 40°` check is required for safe target initialization or diverges from GCam 8.8 Photo Sphere startup. This is a research note only; no engine files were changed.

## Finding

Remove the host-only startup rejection in `CaptureActivity.begin()` and allow the saved start pose pitch to flow into the existing target-layout path unchanged. The check is a remaining startup parity mismatch. Native startup accepts the current filtered pose, extracts pitch as `asin(R[1,2])`, and builds the first target ring around that latitude. The native `>40°` condition belongs to `DeviceOrientationStatus`, which returns orientation status `0` above 40 degrees and therefore bypasses its roll classification; it is not a startup rejection. The host already ports that distinction in `targets.rs`; only the Android startup guard blocks it.

This recommendation is safe over the supported physical pitch interval `[-90°, +90°]`: the host validates the finite range, its `asin` input is clamped to `[-1,1]`, target latitude uses bounded `sin`/`cos`, ring counts floor then clamp to at least one, and polar latitude bands terminate or collapse before allocating invalid targets. At exact poles, floating-point `cos(±π/2)` is a small finite value and the first ring still contains one target. No special-case threshold at 40°, 85°, or 90° is warranted.

## Source evidence

Original target: Google Camera `8.8.225.510547499.09`, version code `66251366`; APK SHA-256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`; ARM64 `liblightcycle.so` SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. The verified decompile archive SHA-256 is `e3893733c41acc88442424bd6649a51f62f6ad0fcc176b78c155500ccbfd0b65`.

- Private decompile branch `Persie0/decompile:research/photosphere-160-162`, checkpoint 171, [Native InitTargets start-pose and FOV-axis probe](https://github.com/Persie0/decompile/blob/research/photosphere-160-162/docs/photosphere/google-camera-photosphere-checkpoint-171-start-pose-targets.md), SHA `1bca62431f658c2d592a15e87f99aadfa9f721ae`: Java/JNI `InitTargets` passes the 3×3 pose through unchanged (`0x0efb78`, matrix copy `0xefbbc–0xefbf8`); native `FUN_001159fc` reads matrix float offset `+0x14`, calls `asinf`, and forwards that pitch into Photo Sphere ring generation (`0x115a2c–0x115a70`). Ring helper `FUN_001147c4` uses that pitch as the center latitude (`0x114804–0x114818`, `0x114a58–0x114a80`). Its pole conditions are `cos(latitude) < -0.25 * VFOV` (terminate) and `< 0.05 * VFOV` (emit one signed pole target and terminate). This confirms high-pitch values are ordinary generator inputs, with polar bands handled in the generator.
- In the same checkpoint, native `DeviceOrientationStatus` resolves to `0x10fc60` (builder vtable `+0x78`). Its pitch comparison is in `0x10fd1c–0x10fd24`; the `abs(pitch) > 40°` branch returns `0` before roll classification. This is a capture-orientation gate result, not a rejection or startup check. Exactly 40° does not take the `>` branch.
- Original Java startup path recovered in `research/implementation-map.md` sections “Photo Sphere capture flow” and target lifecycle: `p000.fnp` readiness/controller flow leads to the shutter callback without a pitch rejection; `p000.exl` resets heading and invokes `InitTargets(eyi.filteredPose)`; `p000.eyi` constructs the fixed-X/display-Z transformed pose; `p000.exy` forwards the pose to native `InitTargets`. The checkpoint 171 JNI trace independently confirms the matrix handoff and native interpretation.
- Private decompile branch checkpoint 177, [Verified ports and original-kernel oracles](https://github.com/Persie0/decompile/blob/research/photosphere-160-162/docs/photosphere/google-camera-photosphere-checkpoint-177-port-and-oracle-results.md), identifies the independently ported source pin as `622b9f7cd2d4c3a61f5eef8032875a7a4543e2ca` and confirms pitch-aware target generation is part of the app v2 port. Its parity boundary explicitly limits claims from synthetic/host tests; this note likewise does not claim complete device-level 1:1 parity.

## Host audit and high-pitch matrix

Current host sources: `engine/android/app/src/main/java/at/persie0/photosphere/CaptureActivity.kt` (`begin`, around line 230) rejects `abs(CaptureGeometry.pitch(sample.rawToWorld)) > 40` before creating a session. `CaptureGeometry.pitch` uses `asin(m[5].coerceIn(-1,1))`. `CaptureStore.create` persists this pitch from the initial pose. The production generator `engine/src/targets.rs::generate_photosphere_targets_at_pitch` centers target 0 at that pitch, and `TargetManager::activate_initial_target` activates ID 0. Target 0 at longitude zero is `[0, sin(pitch), cos(pitch)]`, the correct start-forward direction under the host convention. The host coverage policy also accepts the full physical interval, includes explicit poles when distinct from the start pole, and uses bounded target allocation.

For representative raw FOV 70°×55° (native latitude step 33°), the recovered selector-0 behavior and host first-target behavior are:

| Start pitch | Native center ring | First host target ID/state | First direction `[x,y,z]` | Polar handling / numeric result |
| ---: | --- | --- | --- | --- |
| −40° | 6 targets | `0 / Active` | `[0, −0.6428, 0.7660]` | Southern ring starts at −40°; no invalid count or trig input |
| +40° | 6 targets | `0 / Active` | `[0, +0.6428, 0.7660]` | Northern ring starts at +40°; no invalid count or trig input |
| −60° | 4 targets | `0 / Active` | `[0, −0.8660, 0.5000]` | A south pole band collapses to one target; opposite sequence terminates beyond the pole |
| +60° | 4 targets | `0 / Active` | `[0, +0.8660, 0.5000]` | A north pole band collapses to one target; opposite sequence terminates beyond the pole |
| −85° | 1 target | `0 / Active` | `[0, −0.9962, 0.0872]` | Start ring covers the near-pole cap; remaining rows terminate/cross the opposite pole safely |
| +85° | 1 target | `0 / Active` | `[0, +0.9962, 0.0872]` | Start ring covers the near-pole cap; remaining rows terminate/cross the opposite pole safely |
| −90° | 1 target | `0 / Active` | `[0, −1, ~0]` | The center target is the south pole; no duplicate pole target |
| +90° | 1 target | `0 / Active` | `[0, +1, ~0]` | The center target is the north pole; no duplicate pole target |

Signs mirror as expected. For the native generator, the center-ring count is `max(1, trunc(trunc((360/HFOV)/0.60) * cos(pitch)))`; with HFOV 70°, the inner base is 8. At poles the count therefore clamps from zero to one. Native pole-band cutoff is finite and deliberately stops attempts that go sufficiently beyond the pole, so neither `cos` nor latitude becomes non-finite. Host camera pitch derives from a proper pose matrix; malformed matrices are rejected during session pose validation.

## Minimal implementation guidance

Delete only the new-session `abs(pitch)>40` early return in `CaptureActivity.begin()`. Keep passing the unmodified initial pose to `CaptureStore.create`; do not clamp its pitch to ±40°, remap high pitch to a pole, or alter FOV axes. Retain the existing capture-time `device_orientation_status` rule: above 40° it reports `0` and skips roll classification, exactly matching the recovered native gate. Existing target generation and `TargetManager` already provide valid first-target activation and pole handling.

A regression should establish startup/layout acceptance at ±40°, ±60°, ±85° and ±90°, first active target ID 0 aligned with the initial forward vector, and finite unit target directions. For ±40°, assert the 40° boundary remains accepted by both flows; for >40°, assert startup succeeds while the orientation status is zero. This matrix distinguishes startup parity from the separate native capture-gate behavior.
