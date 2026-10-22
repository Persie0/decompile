# Checkpoint 192: phase-aware pyramids and parallel native joins

Date: 2026-10-22. Target: Google Camera 8.8.225. ELF SHA-256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Six Luna domains investigated the original native behavior in parallel. A fresh implementer then extended the independent source-pyramid constructor and collapse, followed by source review, a correction and frozen validation. The helper remains isolated from production rendering. Full app/device 1:1 parity remains unverified.

## Phase-aware port and original execution

The original builder and normal/alternate collapse ran in 72 complete single-channel calls: 48 ramp calls and 24 varied-pattern holdouts. These represent 36 distinct builder inputs. The app fixture checks all 5,785 unique signed-i16 owner coefficients, 13,085 unique base residual bytes and 72 captured final output planes. Counting each original builder invocation for its two collapse modes gives 11,570 coefficients and 26,170 residual bytes.

For each axis, half coordinates use signed division by two toward zero; phase is `half & 1`; aligned origin is `half - phase`. Child allocation is `floor(parentExtent/2)+1+phase`. The reducer's active view begins at the phase offset, with extent `floor(parentExtent/2)+1`. Source filter centers stay at `2*k`; shifted-center hypotheses fail. The builder copies the first interior column into the leading column, then the first interior row into the leading row. Prediction and collapse read the child interior and write the full parent allocation, using the existing trailing crop contract.

Both alternate edge passes also use the child interior. All 112 observed edge calls in the 24 special-mode ramp cases obey this rule; 72 use a nonzero phase pair. For example, the coarse 7×7 allocation for 33×34 at origin (-2,-2) has a 14-byte stride; the edge operation sees a 6×6 view at byte offset 16.

Normal collapse reconstructs the 24 ramp inputs exactly, but this is not a generic identity contract. Only 4 of 12 normal holdout inputs are source-equal; checker, impulse and seeded-random inputs differ by 1–54 pixels. The port compares captured native output bytes. Every pre-collapse coefficient and residual still matches the independent reference.

The zero-origin API remains a wrapper. The explicit constructor accepts signed even origins, retains aligned origins/phases, and validates native positive signed-i32 dimensions/counts. Odd origins, unsupported geometry and malformed owners return errors. Existing fixed-point arithmetic is reused; original implementation bodies and binary assets are not copied into the app.

## Review correction and validation

The fixture test failed before implementation. Review then exposed a missing range guard: a 3×3 input at (-2,-2) stays 3×3, so `usize::MAX` levels would keep allocating metadata. The first review's assumption that geometry always shrinks was incorrect and is recorded. A safe error-precedence RED demonstrated the missing guard without executing the exhausting call. Constructor and collapse now validate native word bounds before preflight; the valid nine-byte negative-cycle regression returns immediately. No tighter level cap is inferred without native evidence.

Source `968a83ab05975c462baaa7aa8f085933b7c9bb11` passes **297 default / 291 portable / 297 JNI** Rust tests, exactly 17 suites per mode, with zero failed or ignored. All 127 product-file hashes stay unchanged before and after each mode. Formatting checks and Git whitespace checks pass. The independent scoped re-review found the native-domain defect addressed.

Private evidence child: `c12223d39df667c68d1cd8263268014dbfe842e4`. All six changed product files and the retained private evidence are downloaded and Git-blob verified; the evidence child preserves every product blob. Both app feature branches advance together. Main stays unchanged and PR #1 remains open/unmerged.

Public Playground CI `2bf6fa7e1d352240fdada62d5c85670da866809d` pins the exact source and requires the new counts and four phase regressions, plus the existing 58 JVM/25 instrumentation, capture/recovery/progress/notification/gallery and ABI/16KB gates. The exact token fallback and no-public-artifact policy remain. **[Exact-source Android run39831708960](https://github.com/Persie0/Playground/actions/runs/39831708960) passed.** The fresh same-run Rust297/291/297,58JVM,25emulator, both ABI/16KB alignment and complete two-photo flow checks pass. Private CI evidence is retained at `fb5efb5b8d20e7f47d40ca35bfdd3f4dca6aaa4e`; public artifact count is0. A fresh CI review accepted the updated synthetic 297/291/297 inputs with all 29 required regression names and rejected an ignored test; no workflow/recorder defect was found. The latest user APK remains 0.8.0/code 9.

## Other parallel findings

| Domain | Evidence | Limit |
|---|---|---|
| Signed accumulation | 98 original instruction-block cases: zero source preserves destination; nonzero sums clamp to symmetric signed ranges | Full merge ABI and weighted branch remain unexecuted |
| Boundary arithmetic | Five coordinate and five occupancy cases confirm two-word keys and u32 wrapping | Signed ROI acceptance and full map traversal remain separate |
| Ordinary output selector | Concrete manager → builder → session chain carries mode 0 to selector 0 and equirectangular constructor 0x3305bc | Process-global overwrite timing was not sampled |
| Finalization | Three component offsets, normal/alternate collapse and inner 0x321c80 output-policy query are joined | Outer source-loop ordering and policy meaning remain open |
| ROI work partition | Ten original scalar-block cases and 44 selected instruction assertions | Full pathological loop/helper behavior and phone timing remain unverified |

The ROI threshold uses the greater of 5,000,000 and the truncated f32 product of signed-wrapped image area and f32(0.05). ROI span products also wrap to signed i32 before comparison. Chunk width uses a separate fixed 5,000,000 budget divided by inclusive ROI height. Initial readings of 19,520 and a minimum threshold were rejected and retained. The f32 product is not always integer `area/20`; native overflow cases also reject unbounded `usize` products as equivalent. A pathological selected-block probe yields a zero-width first chunk, but stops before the helper and outer loop. No complete-native failure or speed improvement is inferred.

## Evidence

- [Phase domain](../../research/photosphere/checkpoint192/origins-domain-report.md), [holdout limits](../../research/photosphere/checkpoint192/origins-holdout-findings.md), [holdout summaries](../../research/photosphere/checkpoint192/origins-holdout-summary.json).
- [Complete 48-call corpus](../../research/photosphere/checkpoint192/origins-native-collapse-cases.json), [phase reference](../../research/photosphere/checkpoint192/origins-phase-filter-reference.py), [owner expectations](../../research/photosphere/checkpoint192/origins-phase-reference-fixtures.json).
- [Accumulation](../../research/photosphere/checkpoint192/accumulation-boundary/findings.md) and [review](../../research/photosphere/checkpoint192/review192-accumulation.md).
- [Selector join](../../research/photosphere/checkpoint192/selector-runtime-provider-join.md).
- [Finalization](../../research/photosphere/checkpoint192/normalization/normalization-findings.md) and [inner caller](../../research/photosphere/checkpoint192/normalization/normalization-caller-join.md).
- [ROI work contract](../../research/photosphere/checkpoint192/performance-work-contracts.md) and [review/correction](../../research/photosphere/checkpoint192/review192-performance.md).
- [Plan](../../research/photosphere/checkpoint192/implementation-plan.md), [ledger](../../research/photosphere/checkpoint192/progress-ledger.md), [source review](../../research/photosphere/checkpoint192/phase-port-review.md).

Production YUV ownership, complete mask/accumulate/normalize execution, runtime calibration, device capture/pixel/speed equality and the user's gap/darkness cause remain open. The recovered image lacks build/pose/exposure metadata. Numerical component agreement does not attribute its gaps. Public additions contain independent probes, selected assertions, numerical captures and summaries; private app source/logs and user images are not republished.


Checkpoint192 Android closure: [Playground run39831708960](https://github.com/Persie0/Playground/actions/runs/39831708960) completed successfully at exact public CI commit `2bf6fa7e1d352240fdada62d5c85670da866809d`, pinning private source `968a83ab05975c462baaa7aa8f085933b7c9bb11`. Fresh same-run Rust counts are297/291/297 across17suites per mode;58JVM and25emulator tests pass. Both native ABIs and16KB ELF alignment pass. The packaged two-photo flow passes capture, process-death recovery, undo/recapture, foreground rendering, session reuse, measured stitch/seam progress, terminal notification cleanup, coverage/edge guidance, gallery publication and unchanged original source hashes. The36private CI evidence files (1,061,362bytes) are retained at `fb5efb5b8d20e7f47d40ca35bfdd3f4dca6aaa4e`; all127product blobs still equal the source pin. Public artifact count is0. Earlier “no run observed” entries describe their observation time and are superseded by this closure. The0.8.0/code9 user APK is unchanged; production native-pipeline integration and original-device image/capture/speed equality remain open.
