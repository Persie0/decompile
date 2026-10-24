# Checkpoint 219 — preview cadence and remaining parity

Six parallel Luna investigations reviewed coverage, exposure, seams, UI/service behavior, camera integration and parity priorities. Their reports are retained here as source inspections; they do not prove handset behavior.

The concrete production port moves automatic target-hit evaluation from a 50 ms UI timer to delivered Camera1 preview callbacks. UI rendering consumes cached guidance; reservation, durable source commit and actual-shutter rechecks are retained. Review caught that Camera1 one-shot preview callbacks replace continuous callbacks: completion now restores continuous callbacks before preview restart, while generation/camera guards ignore stale delivery and close clears callbacks.

A new instrumentation regression requests two real emulator-camera JPEGs, requires a preview callback after each, and requires callbacks after camera reopen. Grouped Android validation is pending. No Rust source changed after checkpoint218's 366-pass group.

## Evidence boundaries

- Preview cadence matches the inspected original per-frame decision boundary. It does not prove the reported room gap was caused by the former timer, nor port preview-image-based native tracking.
- AE/AWB session locks differ from inspected stock behavior. Keep current policy pending source JPEG/EXIF/overlap evidence; no exposure-cause claim.
- The private no-correction camera oracle remains unselected. Production camera/correction provenance, seam masks, native YUV worker integration, large split execution/global memory and physical capture/output equality remain open.
- UI/service review found existing implementations/tests for fixed preview layout, corner direction guidance, seam progress and terminal notification cleanup. This review is not new device validation.

App PR: https://github.com/Persie0/PhotosphereCleanroom/pull/31
Source: d5851225e80ca5838e37887f1bf40d1c10900edc
