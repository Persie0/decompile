# Checkpoint 206: native seams, flow, Undo focus and reduced work

**Correction from checkpoint207:** the owner offset, store direction and unit-gain conclusions below are superseded where indicated. Complete original builder/accumulation/collapse calls now succeed; the selected canvas receives contributions and s9 can change. See [checkpoint207](google-camera-photosphere-checkpoint-207-retained-flow-and-blend-owner.md).

Date: 2026-10-23. Target: Google Camera 8.8.225.510547499.09. Original ARM64 ELF SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

This continuation used six parallel Luna investigations, with a further independent review. App baseline was merged main `32d4b521b55362c7a7088a3628ee258a4c7252ed`. Product source for the final Android batch is `e5f187e2dcc33ad7dd4dcfc66c51627ef3fdbf9e`; readback found 106 implementation files equal to the tested local checkout. [App PR8](https://github.com/Persie0/PhotosphereCleanroom/pull/8) merged to main as `a2a521fbb7b48b4038eebe7fc5bd8c378fdc7947`, including private diagnostics from PR9. Full GCam parity is not established.

## Changes integrated

### Native seam default

The original finalizer `0x33dc58` now executes directly under Unicorn on five synthetic residual graphs. A node connected only to source stays label 0, one connected to sink becomes 1, a connected terminal-free component stays 0, and a sink-connected component becomes 1. The original wrapper `0x33b910..0x33b93c` preserves the first input mask for 0 and second for 1.

The app's pair primitive used the complement of source reachability, incorrectly assigning neutral components to its second input. It now computes reverse residual reachability to sink. The checked-in native fixture and identical-overlap regression cover this correction. Upstream source ordering, general non-unique IBFS/Dinic cuts and complete seam masks remain separate gaps.

### Flow convergence and update coordinates

Direct original-loop execution, with controlled model/data callbacks, verifies success after five zero-norm updates and failure after 50 large updates. Static original code has no per-update residual-improvement veto. The independent solver now uses its recovered norm/minimum-iteration criterion, rejects unsafe solves, and avoids the separate repeated error scans. Reference rays and intensities are cached once per solve.

The final batch initially failed the known synthetic rotation fixture after removing the veto. Investigation exposed an update-frame mismatch in the independent implementation. A direct original Update→Project probe now closes the callback basis: Update writes row-major `M=R(dx,-dy,-dz)^T`, while Project applies `M^T` to the native negative-Z rays. Reflection into public positive-Z coordinates yields `(-dx,dy,-dz)`. The port applies those signs and passes aligned and three-axis synthetic image cases. The earlier apparent transpose contradiction is resolved by tracing actual matrix consumption. Native accumulated-pose multiplication order, fractional-gradient lookup and the higher-level solver-result consumer remain unverified.

### Undo autofocus

Exact original Java references recovered from checkpoint183 establish `exm.m8005c()` setting `f20750G=true` after Undo; `exi.doInBackground` combines that bit with the strict pitch-change threshold when config `requires_focus_on_pitch_change` is enabled. Three focus attempts are allowed. Stock clears the flag at still dispatch in `exm.m8006d`, rather than in the JPEG callback.

The app requests forced autofocus after successful durable Undo under its existing AUTO-mode policy. It deliberately retains the request through rejected/error captures and camera release until an accepted JPEG. A separate small Kotlin policy owns the state. The final review caught a release/rejected-capture lifecycle edge; release now resets remembered pitch while retaining the pending retry. Original configuration defaults remain unknown.

### Reduced seam work

The separable max filter uses one fewer full float scratch plane and omits the final copy. A conservative latitude-row/frustum bound skips only rows that cannot contain any source pixel, retaining unchanged per-pixel projection and sampling. The regression corpus includes actual near-polar orientations, longitude wrap, roll, wide/narrow FOV and principal-point offsets. This is an independent performance change; handset latency has not been measured.

## Findings retained without speculative ports

- Native gamma assembly/solve now covers 40 systems. Native versus existing nalgebra solutions differ by up to 9 ULP, but all double-exponent LUT bytes match in this corpus. Production already keeps f64 through LUT generation; a hypothetical f32 mismatch is not an app bug. No solver replacement was made.
- Original no-correction LinearCamera project/unproject ran on 11 cases and confirms f32 math, width-based focal and pixel-center principal point. Its final dynamic join into the Gamma thumbnail accessor remains unproved; no calibration/projection formula was guessed into the app.
- Superseded by checkpoint207: s9 changes through a positive-median ratio when both eligible vectors have at least256 samples, with clamp[1,2.5]. Original complete calls record gain2.3836476802825928 and both clamps. The failed owner-reuse probe selected the wrong pointer by0x50; corrected original builder→accumulator→collapse calls succeed. Source storage is unchanged and the selected canvas receives contributions. Real seam masks, session contrast settings and full YUV integration remain open.
- Native even ROI bounds belong to per-source mask generation, not final export cropping. The suspected crop mismatch was retracted and no crop change was made.
- The app still lacks the original preview-frame ProcessFrame/tracking-validity integration. A sensor-fed pose does not prove optical-flow pose correction. Output encoding quality/quantization and optional metadata producers remain unresolved.

## Final verification and integration

The user requested one final validation batch, with no per-feature suite repetition. The first batch exposed the flow-frame failure; fixing that actual failure justified the repeated final run.

- Rust default features, `cargo test --locked --offline --all-targets`: 314 passed, 0 failed across 17 targets, Rust 1.99.1.
- New Kotlin autofocus policy: 4 JUnit tests passed.
- Public [Playground run39961650052](https://github.com/Persie0/Playground/actions/runs/39961650052), workflow merge `02bea06db89cd8e48efcf1f7cf3db74ec1684bf1`, completed successfully: Android JVM tests and lint, arm64-v8a/x86_64 release JNI, debug APK/instrumentation, 16 KB ELF alignment and all 28 emulator tests. The workflow skips duplicate Rust suites. Its 11 private diagnostic files were merged through app PR9 into PR8.
- No original handset capture/EXIF/source-session bundle or timing comparison was obtained. The reported black gaps are not claimed resolved by these changes.

## Evidence

All fresh positive and negative reports, original-code probes, numerical outputs and patch drafts are under [research/photosphere/checkpoint206](../../research/photosphere/checkpoint206). Start with `implementation-plan.md`, `seam-finding.md`, `flow-native-parity.md`, `capture-autofocus.md`, `coverage-projection-speedup.md`, `solver-findings.md`, `gamma-sample-findings.md`, and `blend-native-owner-accumulation.md`. Selected original disassembly is regenerated from the hash-pinned ELF by the probes; original binaries and full method dumps are not republished here.
