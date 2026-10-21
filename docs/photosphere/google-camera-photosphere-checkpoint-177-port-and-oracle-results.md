# Checkpoint 177 — Verified ports and original-kernel oracles

Date: 2026-10-21. This extends the [parallel ledger](google-camera-photosphere-checkpoint-168-parallel-native-audit.md) and preserves the final independent-port outcomes of the six Luna investigations and independent review.

## Inputs and separation

The original Java ZIP and ARM64 ELF retain the hashes in checkpoint 168. Original binaries, decompiled bodies, native probes and research fixtures belong in this private decompile repository. Independently written Rust/Kotlin behavior belongs in [PhotosphereCleanroom PR 1](https://github.com/Persie0/PhotosphereCleanroom/pull/1). The implementation source pin for this batch is `622b9f7cd2d4c3a61f5eef8032875a7a4543e2ca`.

## Directly executed native contracts

| Probe | Confirmed result | Scope |
| --- | --- | --- |
| Original signed-16 wrapped-edge kernel `0x32cc34` | 391 comparisons match the independent scalar contract | Widths, heights, padding, signed extremes, and ordered one/two passes; not the full blend graph |
| Original inverse interior `0x32da60` with horizontal setup `0x3a32a0` | 240 deterministic comparisons match: 120 moderate + 120 signed-extreme | Both allowed destination widths, final-row flags and padded strides; outer top/bottom rows remain caller-owned |
| Minimum-size inverse follow-up | Separate 2×3 source probes and the Rust fixture match native | Additional cases are not included in the 240 sweep count |
| Original flow coordinator `0xffc30` and norm/threshold methods | Four large then small updates: exit after 5; all small: exit after 5; 50 large: maximum exhausted/false | Projection, solve and scratch handling are controlled stubs; this proves control flow, not native image/solver output |

Root independently reran the 391, 240 and flow-control probes, not just the investigators' reports. Checkpoint 176 records a second review and additional minimum-size checks.

The exact two-pass edge oracle for input `[0,30,60,90,120,150]` is `[66,50,60,90,91,83]`. The earlier inferred vector was incorrect. Inverse horizontal scratch uses signed-16 narrowing without clamping away -32768; the vertical accumulation then clamps to [-32767,32767]. This stage boundary resolved the observed one-LSB discrepancies.

## Independent implementation outcomes

- Pitch-aware Photo Sphere APIs start the first active target at the saved starting pitch. Zero-pitch IDs/coordinates remain exact legacy equivalents. App v2 persists its initial quaternion, pitch and world FOV; v1 retains its original layout.
- Actual-pose dominant-axis selection replaces display parity for new layouts. The roll-gate choice uses current pose before a retained photo, then source 0; undo-to-zero and recovery reconstruct this state.
- An independent review reproduced exact-axis-tie recovery failure. Creation now derives geometry from and persists the same canonical quaternion once, preventing an additional conversion from flipping a strict tie by one ULP. The strict comparison is retained.
- Native flow gradient production divides by 16 and applies separate camera focal scalars. The Rust normalized-coordinate solver omitted those focal factors. Porting them changes a deterministic 192×160 z-roll image pair from a non-improving rejected step to an angular estimate improving by about 38%. This is partial convergence, not complete native trajectory parity.
- CameraRotationModel's strict float32 0.001 threshold and first possible threshold exit at update 5 are ported. Lucas–Kanade keeps its preexisting minimum 3; no unrelated iteration increase is introduced.
- GPano optional count/heading are conditional on parsed metadata in GCam compatibility mode. Invalid/out-of-range integers are omitted; heading uses Java wrapping `int` addition and signed remainder. Legacy configs retain inferred fields. Imported sessions preserve raw metadata with an explicit application helper.
- Verified signed-16 inverse interior and alternate wrapped-edge primitives are ported in isolation. They are not wired into the production float RGB renderer, which still differs from the original YUV-plane blend path. The edge port caches the old boundary samples instead of allocating a whole-row copy per pass.

## Calibration and live-pose corrections

The calibration getter is now resolved as effective horizontal camera FOV in radians, not a tracker quality score. Values strictly above 70° reject the estimate. Start's separate retained angle is 90°. Checkpoint 175 records the complete constructor/vtable/source chain and SO(3) residual-rate equation. Complete Java ownership searches find the returned vector ignored or logged, with no learned assignment into the Java bias array; no filter/bias change is justified by that API alone.

Live preview helpers may analyze/convert images, but the pose published to the target gate is the last supplied sensor matrix. Incremental AddImage consumes its queued target-hit pose; the later JPEG callback writes another sensor snapshot to orientations.txt. The separate native restore export consumes the sidecar, while the audited Java live finish path does not invoke that export. Final optimized camera identity/mapping remains an explicit question.

## Verification status

- Local complete Rust matrix: **251 default / 245 portable / 251 JNI-host tests passed**.
- Local pure Kotlin/JUnit suite: **45 tests passed**.
- New Android recovery/roll/tie instrumentation tests are included. [Playground run 39592991596](https://github.com/Persie0/Playground/actions/runs/39592991596) passed all three Rust configurations plus Android unit tests and lint, then failed because sdkmanager was absent from PATH. The source-identical Rust evidence is verified and reused by [run 39594373526](https://github.com/Persie0/Playground/actions/runs/39594373526), which provisions the SDK explicitly and continues APK/native/emulator validation. This note does not pre-claim that run's result. Screens copied by the first failed run predate its emulator stage; they must not be presented as new camera evidence. The corrected workflow clears inherited capture artifacts before validation.
- All Actions run in public Playground; implementation source, APKs, screenshots and complete diagnostics remain private. No public artifact/cache is used for private material.

Original-device calibration, sensor traces, final pixels, timing, stock UI, optional date/GPS producers, outer blend dispatch and all capture modes are still not established as 1:1. Native-kernel execution and synthetic host tests only establish their stated contracts.


## Continuation result (checkpoint178)

Run39594373526 built both release ABIs/APK and passed18/19 Android tests; the failure was a tamper fixture that wrote JSONObject.remove's returned scalar instead of the modified object. Continuation source0dc153ff76106eb5a8f015fd1bd2fbec4cd2365d fixes that fixture and allows native-supported pitched starts through the existing pose-aware layout. Run39612046648 passed45 JVM/20 emulator tests, lint, APK/alignment checks, and the complete packaged two-photo capture/recovery/undo/render/progress/gallery flow. Source JPEG hashes remained unchanged. Unchanged native inputs and the private fixture digest were verified before reusing the earlier Rust/JNI evidence. See [checkpoint178](google-camera-photosphere-checkpoint-178-continuation-audit.md) for exact artifacts, native caller corrections and subsequent work.
