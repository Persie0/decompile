# Checkpoint 206 parity batch

Continue the pinned GCam 8.8 Photo Sphere investigation from app main `32d4b521b55362c7a7088a3628ee258a4c7252ed`. Preserve prior work and original evidence in the decompile repository. User requested Luna parallel investigations and one validation batch at the end.

- [x] Restore authoritative merged implementation without discarding surviving checkout edits.
- [x] Dispatch six independent Luna investigations: native solve, blend join, coverage, seams, capture, encoding/flow.
- [x] Port only differences established at the same native/app owner boundary; include regression fixtures with the changes.
- [x] Reduce avoidable seam scratch work while preserving the independently implemented math.
- [x] Review the complete batch and run its relevant Rust checks at the end; run Android checks for the camera changes. Initial final-batch failure exposed the update-frame bug; fixing that actual failure justified one final rerun (314 passed across 17 targets). Four new Kotlin policy checks and public Android run39961650052 passed, including 28 emulator tests.
- [x] Save all fresh findings, corrections, scripts and numerical outputs in decompile. App PR8 merged as `a2a521fbb7b48b4038eebe7fc5bd8c378fdc7947`; research PR16 contains this record and is ready to merge.

Constraints: no guessed camera calibration or metadata; preserve deliberate first-shutter exposure locks and user guidance improvements. Isolated native helper equality does not establish production YUV rendering, device behavior, or complete 1:1 parity.

Implementation candidates: sink-rooted residual partition for neutral/disconnected seam regions; native global-flow convergence without an unverified residual-improvement guard, if its return-value boundary is established. The source coverage ROI alignment belongs to per-source mask generation and must not be applied to final export cropping.

Validation ruling: defer per-feature red/green runs and broad repeated suites as the user explicitly requested. Retain meaningful regressions, perform one final batch review/check, and expand only when an actual failure requires it.
