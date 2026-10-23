# Checkpoint 191 progress ledger

Plan: [implementation-plan.md](implementation-plan.md). Existing continuous port authorization applies; Initial Luna workers were quota blocked, so implementation was sequential; six checkpoint192 Luna domains subsequently ran in parallel, including independent source/CI reviews.

Pre-flight: the existing `SourcePyramid` owns packed base/i16 coefficients. The new operation borrows masks and phase pairs and mutates only validated coefficient storage; it neither changes the source-pyramid constructor nor connects the production renderer. Native whole-caller fixtures supply expected outputs, rather than deriving expectations from the new Rust implementation.

Task 1: complete — fixture-first independent source-mask port.
Task 2: final293/287/293 matrix and source/private-evidence readback complete; research/PR readback recorded below.

The additional original 3×3 base-only mask call returned normally and joins the 12 checkpoint190 full caller fixtures, totaling 13 cases / 1,113 coefficients. The original 380-case clamped ROI evidence remains in checkpoint190; it is not represented as newly executed Rust evidence.

- Missing-helper RED observed at the deliberate `todo!`. Four focused regressions now pass, including native fixtures, signed region edges, all-one clamping/minimal rows and late-level failure atomicity.
- The newly written independent operation matches all 381 complete original/Rust comparisons / 196,709 coefficients, including the extra base-only call. Borrowed mask buffers remain unchanged. The temporary driver was removed and its absence separately verified before freezing source.
- Author review: all masks/owners/phases validate before writes; active binary pixels exclude padding; i32 signed products stay within ±294,912; integer division truncates toward zero; outside-region positions hard gate. The operation needs no scratch allocations and does not modify the constructor or production renderer. Independent agent review remains unavailable due quota.
- The full-matrix preflight guard found the temporary driver still present despite the script's successful in-process cleanup check. It halted before running any mode. The file is explicitly deleted and absence verified again; no preliminary full-matrix result is claimed.
- Frozen 126-file non-validation source matrix uses strict expected293/287/293 results and exactly17 suites per mode. Source inventory includes all untracked product files and is checked after every mode.

## Review correction before publication

Ruling: retain ordered boundary records as explicit owned output — complete native mask calls also populate owner +0x70, and the downstream boundary merge consumes them. Matching coefficients alone is insufficient for the later blender join. The first coefficient-only prototype and its matrix are preliminary; this correction preceded the final source publication. Cost: owned output records require checked allocation before any coefficient mutation, followed by ordered record application. The live comparison will verify all 10,124 records as well as 196,709 coefficients.

- Ordered-record fixture assertion produced the expected RED on the coefficient-only prototype. The corrected implementation retains row-major records, allocates all output before mutation and passes all four focused tests. The revised live original/Rust differential matches 196,709 coefficients and all 10,124 ordered records in 381 cases.
- Ruling: reject selected smoothing regions smaller than 2×2 — extra original tiny probes expose out-of-view/padding-dependent counts (507/1005), outside the clamped binary model. Cost: those synthetic tiny views are unsupported; the existing constructor's validated reducer domain always leaves a region at least two after phase subtraction. Hard-gate-only positive-size levels remain supported. The native post-read area-bound assertion is a harness limitation, not an inferred app crash.
- Thirty-two tiny original calls confirm padding dependence directly: the all-one 1×1 view's records change from S=507/1005 at padding167 to6/3 at padding0 and57/105 at padding17. A new late-input test fails before the guard is present, then the checked 2×2 minimum passes all four focused tests. Numerical supported-domain behavior and masks remain unchanged.
- The coefficient-only293/287/293 matrix is retained under preliminary filenames and excluded from final-source claims. Final validation includes retained records and the tiny-view domain guard.

## Frozen final evidence

- Final all-target default293/portable287/JNI293, exactly17suites/mode, zero failed/ignored; all126 product hashes identical.
- Source f66f1a06ed7505584be918ea1d3ef2958a68a8ef:6files/151,499bytes read back; private evidence child bd161bd6480c1d4c6fa92f25a32226b191fd24f2:20files/333,333bytes read back, all126 non-validation blobs identical.
- Final default matrix discovered17suites before a temporary example reappeared. The inventory guard found only that added file; it was moved outside the checkout, all126 hashes verified, then portable/JNI completed. Earlier preflight and coefficient-only results remain separately excluded. No product-source drift is inferred or hidden.
- Fresh independent Luna review found no confirmed code defect. A separate CI review accepted synthetic valid inputs and rejected an ignored test; it did not run Android. Review notes retained under checkpoint192.
- Public CI5bd7956acdfbe245f6c870ab61f22f6dcf2e1fa4:2files/17,499bytes read back, source pin/counts exact, no current-head run observed. Android evidence and newAPK remain incomplete/unchanged.
