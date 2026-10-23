# Checkpoint 207: retained flow constraints

Baseline app main: `a2a521fbb7b48b4038eebe7fc5bd8c378fdc7947`.

The user authorized continued parity investigation, ports, evidence retention and merges, with validation grouped at the end. Work is sequential in this continuation.

- [x] Restore the authoritative merged source and preserve stale surviving checkout edits.
- [x] Execute original 0xffab0 compaction and 0xfdcc0 Jacobian callbacks with controlled image samples/storage allocation; establish retained source points and gradient metadata, f32 residuals and operation order.
- [x] Execute the complete ordinary 0xff7dc sampler with controlled camera getters; establish strict 1-pixel interior bounds and binary32 bilinear evaluation on padded/tight planes.
- [x] Port frozen source coordinates/gradients, exact row math and sampling; keep the independent normal-equation solver/pose model explicitly scoped.
- [x] Revisit blend-worker state ownership without counting failed synthetic calls as production parity.
- [x] Perform one final batch review and relevant Rust validation; expand only for actual failures. Reuse Android build evidence only when implementation bytes are unchanged; use public Playground if a fresh native package build is needed.
- [x] Save findings, input pins, probes and results in decompile; merge implementation and research.

Correction to the prior gap wording: native flow does not perform a fractional target-gradient lookup. It retains source coefficients. Checkpoint178 already traced that lifecycle, but its numeric experiment used the public rotation convention later corrected in206. This pass also follows the original source point records into the Jacobian rather than replacing only gradient reads.

Completion: app PR10 and evidence PR11 merged, main3d7e665146abfc22d6775b597b4cbfe7e2ca4e4d. Final Rust315/17 targets; public run39982077784 passes both native ABIs/APKs,16KB and28 Android tests. Larger original accumulation cases correct the prior unit-gain claim and preserve the active median/contrast estimator. No whole-renderer/device parity claim follows.
