# Checkpoint 168 — Parallel native audit and corrections

Date: 2026-10-21. This checkpoint preserves all six investigation tracks, including intermediate findings, corrected assumptions, unresolved questions and independent-port boundaries. Earlier checkpoints 1–167 remain the historical record; later evidence supersedes a claim only where stated explicitly.

## Reproducible inputs

- Audited GCam: 8.8.225.510547499.09, version code 66251366.
- APK SHA-256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.
- Original ARM64 `liblightcycle.so`: 4,286,776 bytes, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
- Reassembled original JADX ZIP: 12,693,580 bytes, SHA-256 `e3893733c41acc88442424bd6649a51f62f6ad0fcc176b78c155500ccbfd0b65`. All 26 chunks were reassembled and the full archive verified, rather than assuming a selected entry proves the complete archive.
- Private reproducible native fixture branch: `research/native-fixture-878feb4a`, files `native-fixture/manifest.json` and `part-000.b64`–`part-021.b64`. Preparation [public run 39587029061](https://github.com/Persie0/Playground/actions/runs/39587029061) verified both APK and ELF before storing the fixture privately. No public artifact or cache contains the private binary.
- Raw ELF addresses in the focused notes are distinct from Ghidra addresses; the historical Ghidra import adds image base `0x100000`.

## Investigation ledger

| Checkpoint | Scope | New evidence and current port decision |
| --- | --- | --- |
| [169](google-camera-photosphere-checkpoint-169-gyro-calibration.md) | Native gyro calibration | JNI ignores Java sample count; full-angle SO(3) residual rate uses elapsed time and exact rejection gates. Applying a learned bias to live pose is not established; see refinement 175. |
| [170](google-camera-photosphere-checkpoint-170-live-pose-mailbox.md) | Live pose and capture handoff | The nine-float pose mailbox copies the last sensor rotation. Preview processing must not be described as proven visual correction of that matrix. |
| [171](google-camera-photosphere-checkpoint-171-start-pose-targets.md) | Initial target geometry | First ring latitude is `asin(R[1,2])`; FOV axes depend on actual start-pose dominance, not display rotation alone. Ported with legacy zero-pitch ID compatibility; app wiring/validation recorded in the implementation repo. |
| [172](google-camera-photosphere-checkpoint-172-optional-gpano.md) | GPano and metadata lifecycle | Optional fields require parsed metadata. Invalid Java integers return null and are omitted. Heading uses Java wrapping `int` addition and signed remainder. |
| [173](google-camera-photosphere-checkpoint-173-flow-stop-and-sampling.md) | Flow sampling and convergence | Native sampler uses strict interior bounds/truncation. Direct bounded execution verifies float32 0.001, first possible threshold exit at update 5, and maximum 50; an earlier branch-target transcription is corrected in 173. |
| [174](google-camera-photosphere-checkpoint-174-inverse-pyramid.md) | Inverse pyramid and wrap edges | Direct original-ELF emulation verifies signed int16 edge update order. Verified interior phase/rounding and wrapped edges are ported as isolated primitives; outer borders and production float/YUV substitution remain incomplete. |

## Corrections to prior interpretations

1. A small preview stream is confirmed; continuous visual correction of the sensor pose returned by `ProcessFrame` is not. The original path calls the preview processor, then separately copies the last supplied filtered rotation. Offline captured-image alignment remains visual.
2. Start pitch affects the original spherical target lattice. Zero-centering every new session can put the first scan point away from the user's actual initial direction. This is a concrete port mismatch, distinct from camera calibration and overlap margins.
3. The native gyro-calibration result is not evidence that Java applies that result. The complete Java archive provides stronger negative search coverage; absence claims remain scoped to inspected paths and aliases.
4. The initial inferred wrap-edge vector was corrected by executing the original kernel. Differential evidence supersedes arithmetic inferred only from disassembly. Exact corrected cases and harness limitations are in checkpoint 174.
5. The optional GPano parser does not fail the stitch for a malformed integer. The exact helper catches `NumberFormatException`, logs and omits that attribute.

## Port and parity boundary

The independent implementation must contain independently written code and mathematical contracts, not original decompiled bodies or Google binaries. Original probes, recovered bodies and fixtures remain in this private research repository. A passing host regression or a synthetic emulation fixture does not prove full original-device pixel, sensor, UI, timing or end-to-end 1:1 parity. Each unresolved item remains explicit in its focused checkpoint.

Subsequent findings should update the focused Markdown note and this index, preserving superseded statements as corrections when they explain the evidence. The parallel notes below are the detailed record, not just a final summary.

## Follow-up evidence

- [175: native gyro residual refinement](google-camera-photosphere-checkpoint-175-gyro-residual-refinement.md) records exact SO(3) composition and corrects half-angle/row-major hypotheses.
- [176: independent code review](google-camera-photosphere-checkpoint-176-independent-review.md) preserves the exact-axis-tie recovery repro and verified canonicalization fix.
- Checkpoint 172 now includes complete Java date/GPS conversion and runtime Unicode-integer boundaries. Optional producers remain unidentified.
- Checkpoint 171 now records source-count-gated orientation-offset lifetime and the v2 host port, including live-before-first-photo and retained-first-source behavior.

- [177: final ports, executable contracts and verification](google-camera-photosphere-checkpoint-177-port-and-oracle-results.md) records focal-gradient scaling, the directly executed stop loop, 240 inverse/391 edge comparisons, reviewed code fixes and the exact implementation source pin.
- The gyro calibration gate getter is now identified as effective horizontal FOV (radians), with a strict >70° rejection; it is distinct from Start's 90° reference angle.

- [178: continuation audit](google-camera-photosphere-checkpoint-178-continuation-audit.md) retains full signed/byte caller execution, add-before-saturate correction, Rodrigues/storage and frozen-gradient comparisons, repeated-layout performance evidence, high-pitch startup, complete-Java producer search and passing Android20-test/camera validation.

- [179: cache/corner/full-plane integration](google-camera-photosphere-checkpoint-179-guidance-corner-plane-port.md) preserves the independent ports, full local matrix, benchmark methodology, review corrections and separate Android source pin.

- [180: native pipeline and new independent ports](google-camera-photosphere-checkpoint-180-native-pipeline-audit.md) adds exact RGB plane conversion, signed merge probes, forward image/mask distinctions, camera-mode dispatch, direct flow-row execution, capture-mode rounding, source-camera ownership, angular normal-dot fade, mask reuse and review records.

- [181: final native joins and verified0.6](google-camera-photosphere-checkpoint-181-final-native-joins-and-validation.md) preserves corrected chroma branching, actual color-pyramid/Q7 residual trace and targeted rounding tests, FOV/camera/active-mode boundaries, flow accessor negative fixture and full packaged validation.
