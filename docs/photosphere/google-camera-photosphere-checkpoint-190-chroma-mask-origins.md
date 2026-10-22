# Checkpoint 190: chroma downsize, mask regions and source phases

Date: 2026-10-22. Target remains Google Camera 8.8.225 and ELF SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

The independent chroma downsize is ported and locally verified. Whole original mask/region and builder-origin measurements extend the contracts needed for later production YUV integration. Complete 1:1 app/device parity remains unverified.

## Results and implementation boundary

| Area | Evidence | Port status |
|---|---|---|
| One-channel chroma resize | 373 complete descriptor-dispatcher calls / 8,466 bytes equal the gamma/Q30 equation; all 256+1,025 table entries exact | Private checked byte-plane helper, independent strides and explicit output extents |
| Independent Rust/native resize | 28 native image fixtures / 599 samples and all 256 identity mappings; another 96 live cases / 115,831 bytes exact | Five focused regressions; remains outside production RGB stitching |
| Source mask caller | 320 primary calls / 178,240 coefficients, plus 60 fresh calls / 18,460 coefficients; exact coefficients and ordered boundary records | Complete source-space ROI contract established; no new production mask change |
| Builder coordinate and phase vectors | 18 complete original builders, positive/negative even pairs, all allocated extents exact | Existing independent builder deliberately remains zero-origin |
| Parent chroma footprint | 18 executions of original straight-line dimension/origin arithmetic, matching first-level builder extents | Full parent/render-region execution remains open |

Equal-size native resize still passes through its transfer tables: `0,1,2,3,4,5` returns `0,0,3,3,5,5`. A byte-copy shortcut would change behavior. The independent helper rejects invalid layouts and native overflowing integer domains before any output mutation; scratch storage is two output-width rows.

The complete mask caller rejects the initial zero-padding model. Neighborhood coordinates clamp to the selected region's own edges, boundary records carry `(x,y,S)` for `0<S<9`, temporary `+2` mask markers protect boundary support, and final signed coefficients use truncation toward zero of `coefficient*S/9`. Original masks and coefficient padding are restored/preserved in every case. Source-space clamping must not be substituted blindly for the renderer's output-space seam sampling.

The builder's fifth argument is a signed even coordinate pair, superseding its provisional “two options/flags words” label. Owner `+0x40` holds per-level aligned coordinates; `+0x58` holds 0/1 phases. Half coordinates truncate toward zero, their low bits supply phase, and the next extent is `floor(previous_extent/2)+1+phase`. Thus the often-recorded half-size-plus-one chroma footprint is the zero-phase case. For 9×7 at `(2,2)`, the next extent is 6×5; at zero it is 5×4. The private byte-plane helper already accepts explicit extents; the generalized owned builder is still outstanding.

## Source and validation

Numerical application source `092c8db122172bbe095d86c160d451c1e99e6804` passes local **289 default / 283 portable / 289 JNI Rust tests**, exactly 17 suites each, zero failed/ignored. Qualified source `b12589791e4ea9f2c70569ababe879efb8c67964` adds only two origin/phase documentation corrections. All Rust/Cargo/fixture bytes are unchanged. Validation commit `dc63b36357f965fb95630204c08491f35e669f85` retains 13 private evidence files / 205,215 bytes; all were downloaded and Git-blob verified, and all 123 non-validation blobs remain identical to qualified source. Both feature branches point to that validation commit; main is unchanged.

The expected missing-helper and disabled-domain-guard tests failed before the final passing checks. A separate author review checked arithmetic, bounds, allocation failure and isolation. All six requested Luna workers hit the account usage limit; no completed independent final-agent review is claimed.

**Current-source Android CI is incomplete.** The public Playground workflow/recorder are committed and byte-verified at `f6e201d1a328ecb254c2508cc31db15a49fc3d3e`, pin qualified source and retain the exact three-secret fallback/private diagnostics/no-public-artifact policy. No run has been observed for the new API commits. The Git fallback lacks credentials and the remote tunnel client is disconnected. Manual dispatch is available in the workflow. The earlier successful checkpoint-189 Android run is not reused as evidence for this source.

No new Android version, APK release or production rendering change follows from these isolated helpers. The verified 0.8.0 release remains the user-facing build. Device capture equivalence, active camera/selector, complete mask/accumulation/normalization integration and real-device speed/pixels remain open. The earlier final JPEG alone cannot identify its source poses, exposure, build or failure stage.

## Reproduction and retained corrections

- [Chroma contract and exact tables](../../research/photosphere/checkpoint190/native-chroma-resize.md)
- [Live original/Rust differential](../../research/photosphere/checkpoint190/chroma-live-differential.py)
- [Full mask caller and rejected zero-padding model](../../research/photosphere/checkpoint190/native-mask-region-boundaries.md)
- [Builder phase and chroma footprint correction](../../research/photosphere/checkpoint190/source-origin-and-chroma-footprint.md)
- [Plan and ledger](../../research/photosphere/checkpoint190/progress-ledger.md)
- [Source readback](../../research/photosphere/checkpoint190/source-readback.json)
- [CI preparation and limitation](../../research/photosphere/checkpoint190/ci-preparation.md)

The partial chroma harness's bytearray and row-count errors, the builder inspector's non-pointer coordinate pairs, the temporary-example duplicate tests and the incomplete first portable log are explicitly retained as corrections. Final numerical verdicts exclude those preliminary results. Public research contains summaries and numerical probes; private implementation, raw diagnostics and user images stay private.
