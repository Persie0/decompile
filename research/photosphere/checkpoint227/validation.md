# Checkpoint 227 — original integrated AddImage camera prefix validation

## Native execution

The original GCam 8.8.225.510547499.09 ARM64 `AlignmentEstimator::AddImage` entry at `0x11d570` was executed through `0x11d5f0`, including original camera virtual clone and conditional width-normalization vcall. Four cases passed, with source-camera state unchanged.

- [Public ARM64 run 40909723533](https://github.com/Persie0/Playground/actions/runs/40909723533): 4 of 4 passed.
- [Native corpus](native-addimage-prefix.json): source, immediate clone and final clone across four cases, 108 original words plus tangent-input/return records.
- For 3024×4032 portrait, 1600-wide matcher clone becomes **1600×2133**.
- The mismatch branch **bypasses only original Android diagnostic logging** (`0x11e0b0–0x11e144`); native camera resize at `0x11e158` executes. Index/count callback and `tanf` are injected. Full original AddImage, feature descriptor extraction, rosette insertion, correction-object selection and real-device parity were not executed.

The first two attempts failed when native logging touched absent process-global logging state; their runs are retained at [40909251200](https://github.com/Persie0/Playground/actions/runs/40909251200) and [40909484712](https://github.com/Persie0/Playground/actions/runs/40909484712).

## Rust

- [Focused public Rust run 40910126521](https://github.com/Persie0/Playground/actions/runs/40910126521): 1 matched original-entry oracle test, 0 failed.
- [Full Rust run 40911175796](https://github.com/Persie0/Playground/actions/runs/40911175796): **413 passed, 0 failed, 1 ignored**, Rust 1.99.1, exact tested app PR head `d57810c5cb42a7699634d463e09070b6ba6a1969`.
- [App PR #75](https://github.com/Persie0/PhotosphereCleanroom/pull/75) merged as `a279920ef126f830a21723dda02f815ec09e31a0`.
- [decompile research PR #38](https://github.com/Persie0/decompile/pull/38) merged as `d8637850d8799ec3b50e6cb95cc16fb878cefade`.

All workflows ran in **public Playground** with `PRIVATE_REPO_TOKEN || GH_TOKEN || GH_RELEASE_TOKEN` for private checkout. No private Actions were run. No Android instrumentation rerun this checkpoint, because the camera helper remains explicit and unused by the current renderer.

**Next:** initialize the full native estimator's child vectors and feature extractor from valid original object layouts to pass `0x11d5f0`, then capture feature rays and compare their order and pixel-center arithmetic. Do not claim 1:1 physical-device parity yet.
