# Checkpoint 189: source pyramids, render cameras and blend ownership

Continuation date: 2026-10-22. Baseline application source is `47ff8006ec2d8fa33f6a54afde9b796f4d0f3782`; all 114 non-validation source blobs were restored and independently hash-checked before edits. The verified 0.8.0 release remains the current user-facing APK. Full stock-GCam parity remains unverified.

## Newly joined native paths

- [Final-render camera owner](../../research/photosphere/checkpoint189/final-render-camera-owner.md): SessionImpl virtual `+0x40` returns the two-pointer render pair. Its second member is the finalizer's `preview_rosette_`, forwarded through queue, renderer and mode-2 factory into DirectPixelMapper's indexed camera projection. The finalizer's repeated index-0 prototype semantics from checkpoint 187 remain valid; this resolves the previously unjoined consumer.
- [Mode-2 output camera owner](../../research/photosphere/checkpoint189/mode2-output-camera-owner.md): FinishCapture creates and enqueues the separate output-projection camera at work-item `+0x20`. Two distinct virtual `+0x10` calls precede the configured mapper camera. The render mode-2 field and projection-ID selector are separate; the active selector's connection to Photo Sphere's reset ID remains unresolved.
- [High-loop blender](../../research/photosphere/checkpoint189/native-high-loop-blender.md): the factory's blend-level branch creates YUVMonolithicMultibandBlender, whose virtual methods are WillItBlend and Blend. Skips can advance the high-loop source-pass counter; it is not a count of completed blend operations or a recovered stage weight.
- [NoMask gate review](../../research/photosphere/checkpoint189/native-nomask-gate-review.md): provider mode and the loop gate remain unjoined. A conditional null-sensitive path is established, not a production-reachable crash.

These reports use the original ELF of 4,286,776 bytes, SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Saved instruction evidence is limited to selected assertions; no new original binary or full function dump is published by this checkpoint.

## Independent port and local verification

The [completed port report](../../research/photosphere/checkpoint189/builder-port.md) records private application source `e6ae443ab86b77a5ececd6a8573c2ee0e73b0378`: owned zero-origin source-pyramid construction, raw signed expansion, and normal/alternate per-channel collapse. Nine whole-builder fixtures check 3,010 base bytes and 17 signed planes/1,174 samples. Twelve full residual-caller extreme/crop cases check531 samples. Eight whole builder→collapse fixtures check2,954 bytes. A separate live original/Rust comparison checks24 cases over12 shapes/N2–6 and41,028 bytes with zero differences. Local frozen all-targets tests pass284/278/284,17 suites per mode. The modules remain outside production RGB stitching; Android stays0.8.0.

Direct-helper probing corrected an attribution during implementation: `0x3a32a0` produces a sparse horizontal intermediate with interstitial rows cleared. Full two-dimensional expansion belongs to the composed residual/collapse callers. Existing whole-builder numerical equality is unaffected. The [plan](../../research/photosphere/checkpoint189/implementation-plan.md), [ledger](../../research/photosphere/checkpoint189/progress-ledger.md), probes, fixture provenance and failures remain retained.

## Capture and UI review

[Current-source audit](../../research/photosphere/checkpoint189/capture-audit.md) reran all 58 pure JVM geometry, guidance, orientation, exposure and render-progress tests successfully. The earlier local 15-test run used a stale filesystem snapshot and is explicitly superseded. Local Gradle's distribution download failed; it does not provide current Android build/device evidence.

The earlier user panorama was recovered privately. Its visible unfilled regions and brightness variation support the report, but its final JPEG lacks capture/session metadata. Source poses, FOVs, frames, exposure and application build cannot be reconstructed from that output. The image is not published here. No new specific capture-coordinate or persistent terminal-notification failure was established by this audit.

## Publication and verification limits

Repository metadata corrected prior wording: the application is private, while this research repository is public. Private source, diagnostic logs, APKs and user images remain in the private application context. Numerical probes and bounded summaries are published here as requested.

[Public CI39803603034](https://github.com/Persie0/Playground/actions/runs/39803603034) validates the exact private source; all Android/native/camera checks passed:58JVM/25Android, both JNI/16KB/lint/package, measured progress and terminal notification cleanup. See [final validation](../../research/photosphere/checkpoint189/validation.md). Full source bytes were read back and Git-hash verified. The final review was completed sequentially after agent usage became unavailable; no independent final-agent approval is claimed. The existing application PR #1 and research PR #2 remain open and unmerged. No original-phone pixel, timing or complete UI parity claim follows from these results.

The [active-selector follow-up](../../research/photosphere/checkpoint189/projection-selector-followup.md) pins the global/GOT receiver boundary and rejects extending an adjacent SessionImpl relocation into a fictitious method; active Photo Sphere subtype remains unresolved. Both final branch heads, private evidence ancestry and artifact count are recorded in the validation report.
