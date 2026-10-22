# Checkpoint 191: checked source masks and observable boundary records

Date: 2026-10-22. Target: Google Camera8.8.225; pinned ELF SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

The independent source-mask helper is implemented and locally verified. It preserves the native operation's coefficient changes and ordered boundary output within an explicit safe domain. Full app/device1:1 parity remains unverified.

## Native contract and port

| Operation | Evidence | Independent implementation |
|---|---|---|
| Complete mask caller |13 whole original fixtures /1,113 coefficient positions | Checked binary mask views, explicit strides/phases and signed threshold |
| Live original/Rust comparison |381 calls /196,709 coefficients /10,124 ordered records, all exact | Base hard gate, selected signed levels, row-major boundary triples |
| Boundary consumer join | Source owner+0x70 loaded by0x323bc4 | Return owned records; matching coefficients alone is insufficient |
| Tiny selected smoothing views |32 original calls;1x1 counts change with mapped padding | Reject selected smoothing regions below2x2 before mutation |
| Final local Rust matrix |293default /287portable /293JNI,17suites each, zero failed/ignored | Isolated helper; no production renderer or APK change |

The mask scans each phase-selected region with3x3 coordinates clamped to that region's edges. For0<S<9 it emits full-plane(x,y,S), then attenuates signed coefficients with truncation toward zero of coefficient*S/9. These records must be applied before the center-mask hard gate so boundary support survives at an originally-zero mask center. All other zero-mask coefficients are cleared; base bytes always hard gate. Mask padding is unrestricted and borrowed buffers stay unchanged. Every owner, active mask pixel, stride, phase and dimension validates and every output allocation finishes before any coefficient write.

The source-owner data+0x70 is distinct from the nearby vtable dispatch+0x70. Selected instructions retain x1 through x20 and then read the actual data field at0x323ca8. The downstream accumulation/map formula is still a separate investigation.

The clamped model is bounded to selected smoothing regions at least2x2. Original1x1 synthetic calls return occupancy507/1005 with padding167,6/3 with padding0 and57/105 with padding17. These are logical out-of-view reads inside a mapped padded arena; no device crash is inferred. Hard-gate-only positive sizes remain supported. The current validated builder's reducer leaves at least2 after phase subtraction. This qualifies checkpoint190's broader mask wording.

## Verification, review and corrections

Three deliberate REDs are retained privately: missing helper; missing ordered output on a coefficient-only prototype; and missing rejection of an invalid late tiny region. Four focused regressions pass after corrections. The13 committed fixtures come from the original whole caller, and the separate live comparison checks all381 complete calls and records.

An initial coefficient-only293/287/293 matrix is explicitly preliminary: it passed coefficient assertions while omitting observable boundary vectors. Its logs and inventory are renamed and excluded from the final source evidence. The final matrix includes records and the2x2 domain guard.

The temporary differential Cargo example was absent at the script's in-process cleanup check but reappeared in a later checkout inventory. The first full-matrix preflight stopped before tests. After the final differential rerun, final default still discovered17suites/293tests; the inventory guard found only the added example, with all126 product-file hashes unchanged. Moving it outside the checkout and verifying absence allowed portable287/17 andJNI293/17 to complete. Final source hashes are stable across the three retained modes. No unexplained source drift is hidden by aggregate counts.

Author review and a later independent Luna source review found no confirmed correctness defects. The independent review did not rerun Cargo/native fixtures. Its scope and assumptions are retained at[review191-findings.md](../../research/photosphere/checkpoint192/review191-findings.md). A separate CI review tested synthetic acceptance/rejection gates only; it is not Android execution.

## Source, persistence and current CI limit

Application source:`f66f1a06ed7505584be918ea1d3ef2958a68a8ef`. All six changed/new source/docs/fixture files were downloaded and Git-blob verified:151,499bytes. Private evidence child:`bd161bd6480c1d4c6fa92f25a32226b191fd24f2`;20files/333,333bytes downloaded and verified. All126 non-validation blobs are identical to the source pin. Both app feature branches advance together; main remains unchanged and PR#1 stays open/unmerged.

Public Playground workflow/recorder:`5bd7956acdfbe245f6c870ab61f22f6dcf2e1fa4`, pinned to the exact source, two files/17,499bytes downloaded and Git-blob verified. Gates require293/287/293,17suites each, zero failed/ignored, four source-mask regressions,58JVM/25instrumentation tests, capture/recovery/progress/notification/gallery flow, both JNI ABIs and16KB alignment. The exact three-secret fallback and no-public-artifact policy remain. **No run has been observed for this current head; Android CI is incomplete.** Older checkpoint189 results do not validate this source.

The latest user APK remains[0.8.0/code9](https://github.com/Persie0/PhotosphereCleanroom/releases/download/capture-start-pose-830a8efc077d/PhotoSphere-preview.apk). This isolated helper does not establish phone speed, fix attribution for the recovered gaps/darkness image, production native blending or complete1:1 behavior. General source phases, accumulator/normalization and runtime projection/calibration remain open.

## Retained evidence

- [Implementation plan](../../research/photosphere/checkpoint191/implementation-plan.md) and[progress ledger](../../research/photosphere/checkpoint191/progress-ledger.md).
- [Whole-caller numerical fixtures](../../research/photosphere/checkpoint191/source-mask-fixtures.json).
- [Live original/Rust summary](../../research/photosphere/checkpoint191/source-mask-live-differential.json) and[driver](../../research/photosphere/checkpoint191/source-mask-live-differential.py).
- [Tiny-region ruling](../../research/photosphere/checkpoint191/native-mask-tiny-regions.md),[numerical output](../../research/photosphere/checkpoint191/native-mask-tiny-regions.json) and[probe](../../research/photosphere/checkpoint191/native-mask-tiny-regions.py).
- [Boundary consumer join](../../research/photosphere/checkpoint191/boundary-output-consumer.md) and[selected assertions](../../research/photosphere/checkpoint191/boundary-output-consumer.json).
- [Source readback](../../research/photosphere/checkpoint191/source-readback.json),[private-evidence readback](../../research/photosphere/checkpoint191/private-evidence-readback.json) and[CI readback](../../research/photosphere/checkpoint191/ci-readback.json).

Only independently written probes, numerical fixtures, selected assertions and summaries are added here. Full private logs, user photo, native binary, full original function bodies and APKs are not republished.
