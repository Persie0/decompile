# Checkpoints 364–365 — original AddImage matrix provenance and nonempty solver branches

Original Google Camera 8.8.225 ARM64 `liblightcycle.so`, pinned SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## 364: continue the *actual* two-frame AddImage

Start from the verified checkpoint276 source harness instead of composing independent model outputs. The native execution uses synthetic *image pixels*, but runs unchanged original descriptor extraction/matching, 550 native RANSAC trials with explicit test-only `rand()=[0,24]` values, original SVD/full-inlier refit, high-level matcher, reciprocal native owner links and original postlink tree setup.

**New boundary:** Do not stop at the original postlink candidate-loop exit `0x11dccc`. Preserve all original registers and stack, and let AddImage continue towards original `0x11de1c` (the entry immediately before its real `0x316e24` pair constructor). If reached, capture exactly the two 9×f32 stack matrices at `SP+0x1a0` and `SP+0x170`, original signed indices W26/W21 and source estimator pair-vector header. Compare bitwise to the refit output produced *earlier in the SAME VM*. No camera matrix or pair object is injected at this boundary. Record bounded native writes to relevant postlink stack offsets.

**Only if the original PC is visited:** state that the matrices have natural AddImage provenance. Even if neither matches the RANSAC output, that is valuable evidence that the original uses a different pose composition. Visiting a pair-constructor boundary does not prove executing the subsequent constructor, pair append, finalizer, Ceres or rendering.

If the branch is unreachable with the controlled synthetic image/model fixture, retain the earlier postlink result and classify the new boundary as **not reached** rather than claiming success. The original full estimator construction is still not used.

## 365: two nonempty solver residual paths

Run an independent, checksum-pinned original disassembly scan over `0x128d84..0x129b10`. Verify the eight previously established source instructions that dispatch on nested vector emptiness and record:

- nonempty 28-byte-row branch: `0x128da8`;
- nonempty 36-byte-row branch: `0x129a64`;
- control-flow calls, pair-pointer fields, and source stores for each branch.

This source-only work identifies where real model-generated residual observations would enter the native solver. **It is not a native Ceres execution or a model of any 28-/36-byte row semantics.**

## Validation policy

Use one combined public `Persie0/Playground` workflow for both research scripts and any later Rust changes, with private repository read-only checkouts and exact SHAs. No private repo Actions. Only synthetic reports may be archived. The original proprietary APK/ELF must be ephemeral and checksum-pinned.

## Remaining after this batch

Actual model callback residual creation, nonempty solver numeric evaluation, real Bionic RNG/libm, device calibration/correction, native seam/pixel comparison and end-to-end panorama output remain open until independently verified.

## Source-run results (public Playground #42544474023)

The original 128x96 synthetic-image experiment passed all source-matcher/refit/graph controls but **did not reach** AddImage pair ABI `0x11de1c`. Original postlink execution reached `0x11dccc`, and there were no observed matrix-region writes after that branch on this fixture. This is not proof that the real Android app never creates source pairs; the native input and owner state are controlled and the relevant postlink branch can skip the constructor.

Original solver disassembly validated **867 instructions**, eight exact branch pins, 82 direct/indirect calls and 38 pair-related operand references. The nonempty 28-byte path at `0x128da8` enters residual-construction instructions; the nonempty 36-byte path at `0x129a64` includes reporting/diagnostic calls. Neither numerical path was executed with genuine model-generated rows.

### New static matrix provenance from prior checkpoint362 source pins

Original pair creator matrices are **not** directly read from native RANSAC output. At `0x11ddd4..0x11de18` the ARM64 caller zero-initializes two stack 3×3 buffers and calls the concrete provider object at estimator`+0x68`, vtable slot `+0x30`, for each image index. The destinations are `SP+0x1a0` and `SP+0x170` via the original indirect-return-register `X8`. Thus the next source gap is provider pose-matrix getter execution, not another RANSAC oracle replay. Checkpoint366 investigates that native join separately, without confusing it with fully natural AddImage control flow.
