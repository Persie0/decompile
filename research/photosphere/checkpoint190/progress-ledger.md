# Checkpoint 190 progress ledger

Plan: [implementation-plan.md](implementation-plan.md).

The user authorized continued GCam investigation, independent ports and recording all findings here. Checkpoint 189 remains the verified starting point: private application source `dc27d8cb95e367d659307587435acf84a9596e69`, public research `fdf0b06b9bd017c8bf3bd9754731c5a709bcdf02`, public CI workflow `cdc6d5484753b98caab1d065f5abb25c39e79563`. Both existing PRs remain open and unmerged.

## Readiness and execution

- The isolated `continuation/190` worktree starts at reconstructed local commit `d1108b4`; all 120 non-validation application blobs were compared to the remote application head with zero differences. This local reconstruction is not the remote commit identity.
- The original ELF is present and digest pinned to `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
- Six requested Luna investigations were dispatched, but all six returned the account usage-limit error. A partially written chroma probe exists; it is unverified and is being reviewed sequentially. No completed independent agent review is claimed.
- Ruling: continue sequentially under the existing implementation authorization rather than repeat blocked dispatches or request the same authorization. Cost if wrong: independent review remains unavailable; numerical original-code comparisons and a separate author review must be explicit.
- Public research is restricted to summaries and numerical probes. Private implementation, diagnostics, source images and screenshots stay in the private application repository. No new original binary or full decompiled function body will be published.

## Investigation boundary

The next bounded question is whether the descriptor-level one-channel resize at `0x11fb6c` uses the same gamma/Q30 state machine as thumbnail downsampling for the actual chroma footprint `floor(W/2)+1` by `floor(H/2)+1`. Existing RGB helper similarity alone is not evidence. Native mask origins, active projection-selector type, per-level accumulation and full production integration remain unresolved.

## Pre-flight interfaces

| Producer | Consumer | Required evidence |
|---|---|---|
| Original descriptor-level resize probe | Numeric fixtures and independent byte-plane helper | Original function return, actual inner dispatch, input/padding preservation, no math hooks |
| Byte-plane resize helper | Future Y/Cb/Cr source-pyramid owner | Explicit strides and output extents; no production renderer switch in this checkpoint |
| Frozen private source pin | Public Playground CI and private diagnostics | Fresh three-mode Rust and Android checks, exact source pin, zero public artifacts |

## Current findings

- Initial execution of the partial agent probe stopped before native entry: Unicorn `mem_write` rejects `bytearray` in this runtime. Convert descriptor/source buffers to `bytes`; this is a harness issue, not native numerical evidence.

Task 1: complete — 373 whole dispatcher calls / 8,466 bytes exact; 256+1,025 transfer table entries exact; all source/padding and call/return assertions pass.
Task 2: complete — 28 native image fixtures / 599 samples plus 256 identity mappings; fixture-first RED/GREEN, additional 96-case live comparison, author review and final 289/283/289 local matrix.
Task 3: partial — source/local evidence, indexes and PR descriptions are published and byte-verified; both PRs remain open/unmerged, main branches unchanged. Current-source Android CI has not started and remains incomplete.

- Corrected the partial probe's row-core hit assertion from destination height to source height. This was a harness assertion error; the original wrapper loops over all source rows. The final complete run passes the corrected assertion.
- Equal-size original resize is quantized by the transfer pair: input `0,1,2,3,4,5` returns `0,0,3,3,5,5`. The independent helper must not short-circuit identity sizes.
- The independent helper is intentionally limited to non-overflowing native dimension/product/accumulator domains. A conservative guard rejects stronger reductions; no overflowing native behavior is claimed.
- Additional live original/Rust comparison: 96 independent cases / 115,831 bytes exact, with source and destination padding checks.
- The first all-target default run passed 304 tests across 18 suites because the temporary live-differential example was still present and contributed 15 duplicated module tests. The strict expected-count check correctly rejected that run. It is retained privately as preliminary, excluded from final evidence; remove the temporary example and repeat the frozen matrix with all untracked non-validation files included in the source inventory.
- Complete mask caller evidence now covers 320 primary cases / 178,240 coefficients and 60 fresh cases / 18,460 coefficients. The zero-padding ROI hypothesis is rejected and retained. Clamping to the selected ROI's own edges matches all coefficients and ordered boundary records, with signed truncation toward zero, restored masks and unchanged padding. This remains research; no production seam-sampling change follows.
- The first portable invocation produced only compilation diagnostics and no Cargo summaries despite process status zero. The strict parser rejected it. A separate fresh invocation completed 283 tests across 17 suites; the incomplete log remains private and is excluded from final evidence.
- Final local results are 289/283/289 Rust tests, exactly 17 suites in each mode, zero failed/ignored. Numerical source `092c8db122172bbe095d86c160d451c1e99e6804` is published on both private feature branches. Qualified source `b12589791e4ea9f2c70569ababe879efb8c67964` adds only two origin/phase documentation corrections, with all Rust/Cargo/fixture bytes unchanged. Seven changed/new files were downloaded and byte-verified at each pin.
- Eighteen complete original builders establish `+0x40` aligned coordinate pairs, `+0x58` 0/1 phases and phase-dependent extents. Eighteen original parent arithmetic-block executions independently agree on chroma dimensions and aligned origins. The fifth builder argument is a signed even coordinate pair, superseding the provisional options/flags label; zero-phase footprint wording has been qualified.
- Public validation workflow and recorder are committed and byte-verified, preserving the exact token fallback, source pin, strict counts, both JNI builds and complete private Android evidence. No Actions run has appeared for the new API commits at the current check. A contents-API update likewise has no observed run. Git transport was attempted from an isolated worktree but cannot authenticate; the remote tunnel client is disconnected. No current-source Android CI success is claimed, and no credential is printed or requested.
- Final private local-evidence commit `dc63b36357f965fb95630204c08491f35e669f85` is a direct child of qualified source b1258979. All 13 files / 205,215 bytes are downloaded and Git-blob verified; all 123 non-validation blobs are identical. The final public workflow f6e201d1 supports manual dispatch, and both CI files / 16,915 bytes are downloaded and verified. Both feature branches advance together; application main stays unchanged.
- Final findings commit e402ee1c: all 26 selected files / 1,260,247 bytes downloaded and Git-blob verified. Both updated PRs are open, unmerged, mergeable and clean. Research/application main hashes remain unchanged. The final bookkeeping/readback files describe that immutable findings commit and preserve the incomplete CI status.

## Remaining work

- Execute the prepared current-source Android CI; no run is available in this session.
- Independently implement the established source-space clamped-mask and signed phase-aware builder contracts, then join per-level accumulation/normalization and complete YUV ownership.
- Resolve the active projection-selector/camera producer, NoMask/high-loop reachability and remaining calibration/solver/mode choices.
- Obtain original-device sessions with source JPEGs, camera calibration, poses and final output for full pixel/capture/timing comparisons. The isolated helpers and final JPEG alone cannot establish that parity.
