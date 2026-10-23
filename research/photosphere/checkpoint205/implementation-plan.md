# Native gamma normal-equation port implementation plan

**Goal:** Match the measured original GammaAdjuster equation assembly and isolated-camera anchors, then publish the recovered FOV/gallery work and the new port.

**Architecture:** Keep thumbnail sampling, camera projection, native gamma LUTs and the existing LU solver. Extract equation assembly into a private function fed by valid unordered pairs. Native evidence determines float operation order and anchors; no unmeasured solver replacement is included.

**Tech stack:** Rust, Kotlin, Python/Unicorn, the digest-pinned original AArch64 ELF.

**Spec:** `native_gamma_system_probe.py` and its original-output fixture `native-gamma-system.json`; entry 0x3416ac through 0x3418d8, logging-only stubs. The public checkpoint explains scope and limits.

## Constraints and review focus

- Preserve connected matrix entries exactly; add identity only for cameras with no accepted pair.
- Keep native operation grouping and negative-zero off-diagonal values.
- Check no pairs, one pair plus isolate, connected chain, separate components, count 5 rejection and a connectivity bit crossing camera 64.
- Keep source-camera FOV distinct from controller configuration; no render-profile field supplies a camera FOV setting.
- Provider progress must not abort a gallery copy or mark success before IS_PENDING clears.
- No complete GCam parity or handset speed claim follows from these bounded changes.

## Task 1: Restore the already verified app ports

- [x] Recover current implementation files at remote main 222f37ea; preserve surviving edits in a named stash.
- [x] Pass current baseline library tests.
- [x] Add the FOV FFI regression and observe its expected unknown-operation failure.
- [x] Restore FOV policy wiring, gallery stages/byte counters, JNI and service tests; verify host and Rust behavior.

## Task 2: Match native gamma equations

- [x] Run native ordered-pair assembly and isolated anchors; preserve a ten-case numeric fixture.
- [x] Extract current equations without behavioral changes and add native-fixture tests.
- [x] Observe failure from the extra prior/no-pair result.
- [x] Match native multiplication order, off-diagonal assignment and isolated identity anchors.
- [x] Pass fixture tests and a real-image no-pair regression, then the full suite (308 tests).

## Task 3: Integrate and record

- [x] Review final changes and exact file hashes; publish app branch and merge its PR (application PRs 6–7).
- [x] Save the probe, fixture, plan, corrected findings and verification on the research branch; prepare its indexed PR.
- [x] Use public Playground only for Actions validation, with the existing token fallback (run 39942220006 passed).

Additional evidence: the original constructors zero matrix/RHS after an 0xa5 allocator prefill, and the original decomposition/solve completes for all ten systems. Seven solution vectors match Rust LU; three differ by one ULP with no LUT byte differences in the recorded cases. Solver replacement remains outside this measured equation port.

Review: self-review performed against the plan and full diff. Camera capture quality and real handset timings are unresolved; no native solver equality claim follows from the bounded fixture.
