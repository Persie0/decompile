# Phase-aware owned source-pyramid implementation plan

> For agentic workers: use the subagent-driven-development/TDD workflow task-by-task. The user's standing instruction authorizes continuing native investigation and independent ports without a new permission gate.

**Goal:** Extend the existing isolated source-pyramid owner/build/collapse to the complete signed-even-origin native domain measured in checkpoint192.

**Architecture:** Keep the zero-origin constructor's signature as a wrapper. Add an explicit-origin constructor and per-level aligned origins/0–1 phases to the same owner. Reuse existing fixed-point reduction/expansion arithmetic; select the phase-offset child interior during construction/collapse and fill leading allocated margins by copying the first interior column then row. Production RGB rendering and Android version remain unchanged.

**Tech stack:** Existing Rust1.99.1, serde_json test fixtures, no new dependencies.

**Spec:** [origins-domain-report.md](origins-domain-report.md), [phase reference](origins-phase-filter-reference.py), complete original [48-case corpus](origins-native-collapse-cases.json), [pre-collapse numerical fixtures](origins-phase-reference-fixtures.json).

## Global constraints

- Existing isolated worktree engine191, now branch continuation/192, begins at local01a0623 (same126product blobs as remote f66f1a06 / evidence bd161bd6).
- App remains private; all new finding reports/probes remain in decompile research. No original implementation bodies/binary copies, public raw private logs, user images or APK artifacts.
- Both feature branches advance together only after frozen verification; existing PRs remain open/unmerged and mains unchanged.
- New constructor accepts signed even i32 origin pairs; reject odd origins and invalid native dimensions/layouts before owned output escapes. Preserve zero-origin APIs/results.
- Half coordinates truncate toward zero; phase=half&1; aligned=half-phase. Slotzero origin=input even pair, phase=(0,0). Child allocation floor(parentExtent/2)+1+phase; active interior view omits leading phase row/column.
- Reducer source centers stay2*k; existing five-tap two-pass arithmetic is reused. Leading column copies first interior column, then leading row copies first interior row. Expand/subtract and collapse use active child interior and entire parent allocation; trailing crop is the existing full/one-pixel contract.
- Explicit mask-phase API remains unchanged in this task; update test owner literals for added metadata without adding a production caller.

## Review focus

- Negative even origins and i32 minima: signed truncation/low-bit phases; reject odd inputs.
- Independent phases on x/y at later levels, differing full allocation versus active view dimensions/stride.
- Pre-collapse owner coefficients and base residuals must match original; roundtrip alone cannot prove phase alignment.
- Last-level invalid owner metadata/layout must return Err, with no panic or unchecked indexing; consuming collapse owns its mutation.
- Default zero-origin fixtures and all existing mask output semantics must remain byte-exact. Reject impossible level counts before unbounded preflight work/allocation.

## Task1: fixture-first phase-aware builder and collapse

Files: modify src/source_pyramid.rs, src/pyramid_collapse.rs, only required test-owner literals in src/source_mask.rs; create tests/fixtures/native_origin_pyramid.json; qualify docs/NATIVE_SOURCE_PYRAMID.md and docs/PARITY.md.

Interfaces:
- Preserve build_source_pyramid(source:&[u8],width:usize,height:usize,source_stride:usize,level_count:usize)->Result<SourcePyramid,&'static str>.
- Add build_source_pyramid_with_origin with the same arguments plus final origin:(i32,i32).
- SourcePyramid stores origins:Vec<(i32,i32)> and phases:Vec<(usize,usize)> alongside existing owned base/levels.
- Preserve collapse_source_pyramid(SourcePyramid,bool)->Result<Vec<u8>,&'static str>; validate/use owner phase metadata.

- [x] Copy only complete numeric input/base/level/metadata/output expectations from the original fixtures into a compact app fixture, deduplicating repeated builder inputs if useful; no original function code.
- [x] Write phase_builder_matches_complete_native_owners and phase_builder_collapse_matches_both_native_paths. Compare every allocated coefficient, base residual, origin/phase and all48finaloutputs.
- [x] Add phase_builder_rejects_unsupported_origin_and_layouts and phase_collapse_rejects_malformed_metadata covering odd/min origins, strides/buffers/oversized dimensions/level counts and late metadata/plane failures.
- [x] Observe expected RED against a deliberate unimplemented explicit-origin constructor and/or zero-phase collapse; retain full private RED log.
- [x] Implement minimal checked allocation/metadata/view changes; reuse existing fixed-point helpers and keep zero-origin wrapper unchanged.
- [x] Run focused tests, inspect failing output and fix root causes. New modules/files must be formatted; no wholesale unrelated formatting.
- [x] Request independent source review; fix confirmed defects with regressions.

## Task2: freeze and persist exact evidence

- [x] Root freezes all non-validation source files and runs --locked --offline --all-targets default/portable/JNI, requiring exactly17suites/mode and zero failed/ignored, with expected totals derived from final tests.
- [x] Verify inventory before/after every mode, exclude temporary examples/drivers, save full private logs.
- [x] Publish source and validation child to both feature branches, download/Git-blob verify changed files and prove all non-validation blobs equal source.
- [x] Prepare exact-source public Playground CI with fresh counts/required regression names and token fallback. Do not claim Android until actual current-source run succeeds.
- [x] Preserve all six domains' findings, negative hypotheses, reviews and native execution limits in decompile; update report/index/progress/map/PRs and read back.

## Final execution evidence

Source 968a83ab05975c462baaa7aa8f085933b7c9bb11 and private evidence child c12223d39df667c68d1cd8263268014dbfe842e4 are published. A fresh validation worker ran the frozen297/291/297 all-target matrix,17suites/mode, zero failed/ignored; root independently parsed the three committed private logs. All127 product hashes stayed fixed. Both feature branches agree, and all127 evidence-child product blobs equal source. Root's exec connection failed while agent filesystem connections remained available, so validation/export/readback were delegated without source changes or repeated tests. Exact-source CI 2bf6fa7e1d352240fdada62d5c85670da866809d is prepared and byte-verified; actual current-head Android execution is incomplete.


Checkpoint192 Android closure: [Playground run39831708960](https://github.com/Persie0/Playground/actions/runs/39831708960) completed successfully at exact public CI commit `2bf6fa7e1d352240fdada62d5c85670da866809d`, pinning private source `968a83ab05975c462baaa7aa8f085933b7c9bb11`. Fresh same-run Rust counts are297/291/297 across17suites per mode;58JVM and25emulator tests pass. Both native ABIs and16KB ELF alignment pass. The packaged two-photo flow passes capture, process-death recovery, undo/recapture, foreground rendering, session reuse, measured stitch/seam progress, terminal notification cleanup, coverage/edge guidance, gallery publication and unchanged original source hashes. The36private CI evidence files (1,061,362bytes) are retained at `fb5efb5b8d20e7f47d40ca35bfdd3f4dca6aaa4e`; all127product blobs still equal the source pin. Public artifact count is0. Earlier “no run observed” entries describe their observation time and are superseded by this closure. The0.8.0/code9 user APK is unchanged; production native-pipeline integration and original-device image/capture/speed equality remain open.
