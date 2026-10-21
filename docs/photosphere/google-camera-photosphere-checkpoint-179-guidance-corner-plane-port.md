# Guidance cache, corner UI and full-plane port integration

Date: 2026-10-21. Continuation of [checkpoint178](google-camera-photosphere-checkpoint-178-continuation-audit.md). Original fixture hashes and bounded direct-execution limits remain unchanged.

## Independent implementation

Source `64d80e23c38361e176a818bbfa34145714d43f8a`, parent verified-camera evidence `2e3360b5f31c80055fb8e4acda0dafdc11925cbf`. All10 changed blobs were compared by Git blob SHA against the local final files after upload. Android preview version0.5.0/code5.

- The guidance JSON handler keeps one validated TargetManager per calling thread. Exact FOV/pitch bits, coverage policy and full ordered captured IDs are the key. Any changed key rebuilds; invalid requests leave the previous entry untouched. Every live direction, motion/exposure/orientation gate and legacy speed fallback still evaluates per request. It deliberately does not incrementally mutate a cached captured prefix.
- The UI adds a localized top-end corner badge for both in-frame and off-image targets, using the same selected projected bearing. Existing projected target ring and screen-edge chevron remain. A center target gets a center cue. The badge mirrors in RTL and clips label text before its icon when narrow or using large fonts.
- Complete signed16 and byte inverse-plane helpers support minimum2x2 sources, independent2N-2/2N-1 output axes and padded strides. They retain horizontal signed narrowing and caller border phases. Signed output adds raw vertical coefficients before final saturation; byte output follows observed signed-base/Q7 reconstruction. Invalid buffers/shapes are rejected before any output write. Five new numeric/failure-atomicity tests complement the original12 fixed-point tests.
- Plane helpers remain isolated from the productionRGB stitcher. YUV planes, forward pyramids, renderer masks and recursive dispatch still require separate verified contracts. The frozen-source-gradient experiment in checkpoint178 did not support a production solver change.

## Measured guidance work

A real3000-call release x86_64 handler benchmark compares a warm identical JSON request with alternating near-identical FOV keys forcing manager reconstruction. It includes parsing and serialization in both cases:

| Policy/FOV | Warm cache | Forced misses |
| --- | ---: | ---: |
| Production coverage,60x45degrees |1.2us/call|11.0us/call|
| Production coverage,16x45degrees |3.8us/call|222.0us/call|
| Legacy policy,60x45degrees |1.1us/call|7.1us/call|
| Legacy policy,16x45degrees |3.5us/call|91.7us/call|

Linux x86_64, rustc1.99.1,9 visible CPUs. These are host guidance-handler timings, not phone capture latency, frame pacing or stitching throughput. Earlier Gaussian-reuse host stitching measurements remain separately labeled. Full response conformance tests cover repeated calls, live pose/gates, capture/undo/non-prefix changes, both policies, pitch/FOV changes, invalid IDs/direction/geometry and recovery to valid input.

## Review and test corrections

Independent cache and broad integration reviews approve the cache and full-plane contracts. UI review found and corrected three important issues before Android validation: ROI pixel reads used bitmap-width stride with packed ROI arrays; hardcoded pixel regions ignored density; RTL label clipping could paint over its icon. The scoped follow-up then removed exact equality to a translucent canvas color (premultiplied readback can round channels) and uses a110x160dp/fontScale1.7 fixture that proves minimum text width exceeds available space. Final static UI spec and quality are approved.

The companion [implementation ledger](../../research/photosphere/checkpoint179/implementation-ledger.md), [cache report](../../research/photosphere/checkpoint179/cache-port.md), [plane report](../../research/photosphere/checkpoint179/inverse-plane-port.md), [UI report](../../research/photosphere/checkpoint179/corner-ui-port.md), [scoped cache review](../../research/photosphere/checkpoint179/cache-review.md) and [broad review with fixes](../../research/photosphere/checkpoint179/integration-review.md) preserve details, commands and limitations.

## Validation status

Local complete Rust tests passed259 default/253 portable/259 JNI-host checks, zero failures or ignored; library/integration and all example test targets are included. The unchanged pure Kotlin suite passed45 tests. Two early non-PTY JNI command logs ended before all integration summaries; those incomplete logs were not accepted as full verification. The remaining JNI integrations were rerun with explicit exit evidence and passed17/17; the combined disjoint suite totals are259. The source-pinned public validation will verify the complete matrix again.

Public [run39616414940](https://github.com/Persie0/Playground/actions/runs/39616414940), workflow commit147c551a17451351d8e9e8dbabcfbcdaad9a0783, is queued at this note's initial write. It rebuilds both JNI ABIs, APK and Android tests, checks16KB alignment, and exercises the actual camera/recovery/undo/notification/render/gallery flow. Android compilation, the three new badge drawing cases and post-change visual inspection are not yet claimed. The prior source0dc153ff passed20 Android tests and the complete camera flow in run39612046648; that result is not substituted for the new UI.

All Actions are in public Playground; source, APKs, original fixtures, screenshots and diagnostics stay private, with no public artifacts/caches. A recorder-only public follow-up tightens future finalization to exact259/253/259 suite totals without restarting the queued source-identical build.

## Continuing parity boundary

This iteration fixes concrete host geometry, UI and repeated-work defects and expands directly verified native reconstruction contracts. It does not establish complete original-device sensor/calibration behavior, optimized-pose identity, full native pixel/YUV blending, optional metadata production, stock UI/timing or every capture mode. Every further result must update this checkpoint or a linked successor and retain its source pin, hashes, reproduction and uncertainty.
