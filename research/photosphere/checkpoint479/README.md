# Photosphere checkpoint479 — original post-rebalance Huber-loss ownership caller

## Original native predecessor

[Checkpoint478](../checkpoint478/README.md) passed public [Playground run #44215907474](https://github.com/Persie0/Playground/actions/runs/44215907474), executing original GCam 8.8.225 ARM64 Huber-loss red-black tree helper at `0x134b78 BL #0x110170`. Native `0x110178` recolored the source-created loss-owner root `+0x18` from 0 to 1, preserving both Ceres ownership trees and all source parameter/residual/camera predecessors. The helper returned to original `0x134b7c`; the distinct loss-owner PImpl tree `+0xa8/+0xb0/+0xb8` still had count 0 at that boundary, while the cost-owner tree `+0x90/+0x98/+0xa0` had count 1.

## Checkpoint479 implementation

The new `live_huber_loss_ownership_caller.py` runs the *same live original ARM64 VM* starting at `0x134b7c`. It executes only original source caller instructions within the bounded interval `0x134b7c..0x134d3f`, recording instruction PCs/opcodes and each native write to the PImpl and both 48-byte ownership nodes, until the next **unexecuted** BL, BLR, RET, BR or out-of-range unconditional branch. It records native loss-tree count at `PImpl+0xb8` and node metadata at loss-node `+0x28` before/after, first-cost tree preservation, Huber-loss pointer provenance, stack pointer and X0–X7 at the next boundary, and original byte-level PImpl changes.

Original first cost-tree `+0x90/+0x98/+0xa0`, its root, metadata and color must remain byte-for-byte unchanged. The Huber-loss tree may change only in `PImpl+0xa8..+0xbf`, and its black node retains source child links, sentinel parent, and loss-owner pointer. Four source-created Ceres parameter owners, four parameter-tree nodes, the constructed residual and first vector entry, source point/cost/loss objects, and prior camera/matcher/provider predecessors remain protected. No host-synthesized Ceres writes are used. The probe permits the native caller to execute its stack epilogue if the bounded source path reaches a RET; it still stops before executing that RET.

Run with `PHOTOSPHERE_THIRD_SHIFT407=2` and all `PHOTOSPHERE_FOURTH_CERES474` through `PHOTOSPHERE_FOURTH_CERES479` set to `1`, preserving prior standalone checkpoints when 479 is not enabled.

## Validation and limitations

Use **public `Persie0/Playground` Actions only** with exact research commit SHA checkout, `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, verified original GCam 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Delete original binaries before source-only artifacts. Merge only after exact-source native CI and protected-invariant checks succeed.

Ownership-tree counters are native Ceres bookkeeping, **not** proof that all 86 residuals have been registered, loss and cost functions evaluated, nonlinear optimization converged, or panorama brightness/exposure/pixel output matches GCam. Do not port app-visible behavior to PhotosphereRust until the original source path establishes it.


## Exact source-native validation — 18 November 2026

Public [Playground run #44219302179](https://github.com/Persie0/Playground/actions/runs/44219302179) **passed every stage**, using private-source read-only pinned commit `d01b6b0dfaa56b9a616514e4603ed31498ea4b27`. Original GCam APK and ARM64 ELF hashes, source compilation, all previous 474–478 receipts, protected-state invariants, APK/ELF cleanup and source-only diagnostic upload passed. No private repository Actions were run.

Original ARM64 caller trace, precisely **11 instruction-entry events**:

```text
0x134b7c ldr x8, [x19, #0xb8]      load distinct loss-ownership tree count
0x134b80 add x8, x8, #1
0x134b84 str x8, [x19, #0xb8]      native tree count 0 -> 1
0x134b88 ldr w8, [x21, #0x28]      load distinct Huber-loss node metadata
0x134b8c add w8, w8, #1
0x134b90 str w8, [x21, #0x28]      native node metadata 0 -> 1
0x134b94 ldr x0, [sp, #0x48]
0x134b98 ldr x19, [sp, #0x30]
0x134b9c cbz x0, #0x134ba8
0x134ba0 str x0, [sp, #0x50]
0x134ba4 bl  #0x3f1a98            STOP BEFORE unresolved native import
```

Exactly two source-native writes to the protected Ceres PImpl/node regions:

```text
0x134b84 [0x7829dc38] size=8 value=0x1    PImpl+0xb8 second tree count
0x134b90 [0x7829e088] size=4 value=0x1    Huber-loss node+0x28 metadata
```

The PImpl changed only at byte offset `184` (`0xb8`), and loss-tree and node metadata both changed **0 → 1**. The loss node remained the second tree's black root and still referenced the original source Huber-loss owner. The first black cost-function ownership root, cost tree count 1 and metadata, four verified Ceres parameter owners/native tree nodes, original constructed first residual/vector, point, cost, loss, camera, matcher and provider state remained protected.

At the unexecuted boundary `0x134ba4 BL #0x3f1a98`, original X0 is `0x7829dd80`, SP is `0x7100ef30`. The native import's ownership/cleanup semantics are **not established**; do not infer it is `free` or any particular function without checking original source evidence. The loss-node SHA256 changed from `7c105a5d92e424bde174f2a5e6ab30f0221addabb28cf9be4a6d8ca943d016f7` to `22d6b21bf4e36031feb8a5316519390c0bb77b114f4e547df0eb70dbd0455452` by native metadata write.

**Next checkpoint480:** independently identify original import `0x3f1a98` via ARM64 PLT/import-slot provenance and original evidence, then source-execute the bounded residual-registration caller beyond this boundary only if its import semantics and object-lifetime effects are verified. First cost and Huber-loss ownership trees are both now native-inserted, rebalanced and counted (1 each); complete original Ceres residual registration and numerical/pixel parity remain unverified.
