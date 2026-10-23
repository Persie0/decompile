# Isolated signed source-mask implementation plan

**Goal:** Independently apply the complete native source-space mask contract to the existing owned pyramid, without changing production rendering.

**Spec:** [Checkpoint190 whole mask caller](../checkpoint190/native-mask-region-boundaries.md), [coordinate phases](../checkpoint190/source-origin-and-chroma-footprint.md).

**Interface:** crate-private `apply_source_masks(&mut SourcePyramid, &[MaskPlane<'_>], &[(usize,usize)], i32) -> Result<Vec<Vec<BoundaryRecord>>, &'static str>`. `BoundaryRecord` retains ordered u32 x/y/occupancy triples per level. `MaskPlane` borrows binary bytes with explicit width/height/stride. Slot-zero base coefficients always hard gate; later selected levels use clamped ROI occupancy and signed truncation toward zero. Phases are 0/1. Validate every owner, mask and phase and finish output-record allocation before any mutation. Borrowed masks stay unchanged. No original implementation bodies or binary assets enter the app.

## Steps

- [x] Recover authoritative source: local continuation/191 from checkpoint190, whose 123 non-validation blobs match remote qualified source and final private evidence commit dc63b363.
- [x] Add base-only original execution to the 12 selected full native fixtures: 13 cases / 1,113 coefficient positions.
- [x] Add fixture assertions and invalid-input atomicity checks against a deliberate unimplemented stub; observe RED.
- [x] Implement the smallest checked source-mask operation, without materializing/mutating native temporary marker masks.
- [x] Retain every ordered native boundary record, not only matching coefficients; extend the fixture assertion and observe a failing coefficient-only implementation before retaining records.
- [x] Run native fixture, signed/region, base-only, padding and atomic rejection checks. Review separately from implementation; Luna remains quota blocked.
- [x] Freeze and run all-target default/portable/JNI modes; preserve full private logs and source pin.
- [x] Publish source/research, update the existing prepared public workflow's exact source/counts, and verify both open PRs. Android CI remains incomplete unless a real run starts.

## Review focus

- Whole-plane validation must precede base mutation, including errors on the final signed level.
- Base bytes are raw signed residual storage; a hard gate must preserve every nonzero byte unchanged.
- Signed −32768 and negative division remainders use i32 multiplication / truncation toward zero, not float rounding.
- Clamping is relative to each selected phase region, while positions outside it keep the hard gate.
- Binary active pixels are validated without interpreting arbitrary row-padding bytes as mask values.
- Boundary records are observable output consumed by later blending; allocation failure must not leave partial coefficients.
- Selected smoothing views smaller than 2×2 are deliberately rejected after original padding-sensitive tiny-view probes; valid constructor phases leave at least two pixels per axis.

## Final verification / persistence

Final293/287/293 all-target matrix:17suites/mode, zero failed/ignored, stable126-file source inventory. Live381/196,709/10,124 matches both coefficients and ordered records. Independent source and CI-gate reviews later completed without confirmed defects after Luna became available again. Source f66f1a06ed7505584be918ea1d3ef2958a68a8ef and private evidence bd161bd6480c1d4c6fa92f25a32226b191fd24f2 are published/downloaded/blob-verified. Public workflow5bd7956acdfbe245f6c870ab61f22f6dcf2e1fa4 is exact-source prepared and byte-verified but no run observed. Research/PR bookkeeping is completed in the checkpoint readback; Android validation remains pending actual execution.
