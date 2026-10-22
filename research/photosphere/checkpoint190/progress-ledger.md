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
Task 2: in progress — 28 native image fixtures / 599 samples plus 256 identity mappings; stub RED observed and five focused Rust checks pass.
Task 3: pending — full validation, repository readback and PR updates.

- Corrected the partial probe's row-core hit assertion from destination height to source height. This was a harness assertion error; the original wrapper loops over all source rows. The final complete run passes the corrected assertion.
- Equal-size original resize is quantized by the transfer pair: input `0,1,2,3,4,5` returns `0,0,3,3,5,5`. The independent helper must not short-circuit identity sizes.
- The independent helper is intentionally limited to non-overflowing native dimension/product/accumulator domains. A conservative guard rejects stronger reductions; no overflowing native behavior is claimed.
