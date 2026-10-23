# Checkpoint 190 evidence index

| Files | Purpose |
|---|---|
| `native_chroma_resize_probe.py`, `native-chroma-summary.json` | Complete original descriptor dispatcher, all-table verification, per-case source/output digests and preservation/call assertions |
| `native-chroma-fixtures.json` | 28 complete numeric image cases / 599 samples and 256 constant-field identity mappings |
| `chroma-live-differential.py`, `.json` | 96 additional live original/private-Rust comparisons / 115,831 exact bytes |
| `native-mask-caller-probe.py`, `native-mask-caller-corpus.py` | Complete original source-pyramid mask caller and reproducible primary/fresh/negative comparisons |
| `native-mask-clamped-roi-comparison.json`, `native-mask-clamped-roi-fresh.json` | 320 primary + 60 fresh cases / 196,700 coefficients, ordered records, restoration and padding |
| `native-mask-zero-padding-rejected.json` | Retained rejected model rather than silent replacement |
| `native-mask-selected-fixtures.json` | 12 complete numeric cases / 1,104 coefficient positions before and after, masks and records |
| `source-origin-builder-join.py`, `.json` | 18 whole original builders + 18 original parent arithmetic-block cases, signed coordinate/phase vectors and extents |
| `native-chroma-resize.md`, `native-mask-region-boundaries.md`, `source-origin-and-chroma-footprint.md` | Recovered contracts, corrections and integration limits |
| `implementation-plan.md`, `progress-ledger.md`, `source-readback.json`, `ci-preparation.md` | Execution record, byte verification, current-source CI limitation |

The native VM requires the separately retained hash-pinned original ELF and Python pyelftools/Unicorn. The Rust live comparison additionally requires access to the independent private application and Rust/Cargo. Full synthetic raw arrays are reproducible but only selected complete fixtures and per-case summaries are published. Original binaries/full decompiled function bodies and private diagnostics/user photos are not added here.
