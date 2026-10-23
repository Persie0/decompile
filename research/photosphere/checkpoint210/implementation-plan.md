# Checkpoint 210: source-boundary occupancy aggregation

**Goal:** close the native source-mask boundary → shared canvas occupancy → final normalization arithmetic join, using original-code evidence before a Rust port.

**Architecture:** continue the existing private owned-pyramid path in Rust. Execute original aggregator 0x323bc4 with valid native owners/tables, determine insertion/merge and bounds control, then join confirmed Y-mask records to the existing normalizer/finish helper. The production RGB renderer remains selected until camera-derived patches and seam-mask provenance are proven.

**Baseline:** app 98d2f25fc6c7444d20c04f6dc9ae4cadd4e68611; research b9ae8c71faf81181273166e3548c8d9895f8b69f. Retain previous findings. Work sequentially in the existing linked worktree.

- [x] Recover authoritative merged source after workspace maintenance, preserving restored local changes in a named stash. Reuse checkpoint 209's passing baseline evidence rather than repeat unchanged tests.
- [x] Original aggregator: eight executed cases establish translation, repeated-key addition, selector/table scope, early return and source/record immutability. Native lookup/insertion executes with preallocated capacity; growth is not claimed.
- [x] Port the established Y domain into checked persistent src/native_occupancy.rs, preserving native order, signed wrapping and whole-call stop semantics. Reuse boundary records and raw owner origins.
- [x] Compose source masking, Y occupancy aggregation and all-channel accumulation with existing finish logic. Five full original chains compare occupancy, coefficient planes and RGB; two start from a base unit mask.
- [x] Port the confirmed base-mask producer in source_mask.rs: five original cases/20 mask planes, direct shifted world-grid sampling, zero outside, raw bytes preserved.
- [x] Final grouped Rust validation passes 332 checks / 17 targets. Private-only helpers do not require new Android/Actions work; checkpoint 209 run 40010510000 is explicitly reused rather than represented as a fresh check of this source.
- [x] Author reviews the complete diff, retains probes/findings/results/limits and merges app PR15. The research integration is the enclosing PR containing this plan and final-validation.json.

**Review focus:** signed even/phase origins and endpoints; duplicate records and occupancy overflow; records exactly outside canvas bounds and later-level processing; source immutability and validation failure atomicity; correspondence between Y-only aggregation and one-level chroma normalization offset.

**Execution ruling:** the user's established instruction groups validation at the end and authorizes merges; no per-feature matrix or new approval loop is used. Existing Rust/Python probe patterns and native ELF hash are retained. The single sequential worker performs a separate whole-diff review at the end.

**Scope ruling:** the adjacent 0x32a4fc→0x32d224 mask-pyramid producer is now directly executable with valid owners. Include its confirmed world-grid byte sampling in this same related port, plus composed cases starting from one base unit mask. Preserve arbitrary byte values at this producer; the subsequent source-mask application retains its separately established binary-input contract. Re-run the final suite only after this additional code is complete. The earlier build needed the affected package cache regenerated after an archive-mapping error; no product code was changed for that environmental build failure.
