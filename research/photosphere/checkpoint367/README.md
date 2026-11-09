# Photo Sphere checkpoints 367–369 — batched native graph gate and solver residual branch research

Pinned Google Camera 8.8.225 ARM64 `liblightcycle.so` SHA-256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

This batch advances **two independent runtime paths** without claiming completed Ceres or device pixel parity.

## 367 — original AddImage postlink pair-creation gate

Checkpoint364's 2-frame fixture executed genuine native feature matching, 550 original RANSAC iterations (test-controlled [0,24]×550 RNG stream), full native refit and bidirectional graph links; it reached postlink at `0x11dccc` but not original pair-constructor call `0x11de34`.

The source-pinned scanner `scan_original_addimage_postlink_gate.py` disassembles every original ARM64 instruction `0x11dccc..0x11de20`, with explicit pins at the `0x11dd64 CBNZ X8, 0x11e014` skip and other pair guards `0x11dd70`, `0x11dd84`, `0x11dd8c`, and source pose-getter BLRs. The companion `native_postlink_guard_branch_trace.py` reuses checkpoint364's full *original-native 2-image* stack and control flow, recording actual postlink instruction PCs and X8/X9/estimator pair-vector values **without any conditional branch overrides**.

A trace may confirm a specific guard/skip, or may show the fixture never reached it. Neither outcome is evidence of a production app error. Do not infer why an image pair was omitted from static proximity alone.

## 368 — original nonempty residual branch entry

Checkpoint366 already built four cameras and five original status5 AddImage pair records, ran real provider pose getters/solver empty-vector checks and original FOV copy.

`native_nonempty_residual_branch_join.py` extends that SAME native VM with **two strictly bounded, test-supplied nested-vector cases** on the original first status5 pair:

- One 28-byte row and an empty 36-byte vector: source checks at `0x128d84..0x128da4`, then enters `0x128da8` (stop before its body).
- One 28-byte and one 36-byte row: original native 36-byte nonempty branch at `0x128d90` wins and enters `0x129a64` (stop before any diagnostics).
- Restore the original full 128-byte pair and assert the original downstream FOV transfer is unchanged.

This confirms source branch precedence. It **does not** execute original row creation, the nonempty branch bodies, Ceres residual construction/optimization, or the original model callbacks that would have produced the rows in a real session.

## Rust companion and validation

The isolated `native_solver_empty_residual.rs` model already classifies the empty, 28-only, and 36-priority branches. Checkpoint368 adds a source-original differential test against the independent native PC traces. No production stitching/capture code is touched.

**One consolidated public `Persie0/Playground` workflow**, with both native research scripts in one source job and Rust tests in a follow-on job. The private repositories are read-only exact-SHA checkouts using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Proprietary source APK/ELF is checksum-pinned, ephemeral, and deleted before artifact creation. No private repository GitHub Actions runs.

## Next meaningful evidence

The specific original postlink branch decision, then the real 28-byte row producer and actual original model callbacks. Once a native source-generated nonempty residual is available, continue the original numeric registration/Ceres stages. Real sensor FOV/orientation correction, seam provenance, and device pixel-level output remain unverified.

## Verified public native execution

The consolidated public [Playground run #42550818258](https://github.com/Persie0/Playground/actions/runs/42550818258) passed the original ARM64 source job (the predecessor run #42550590875 also passed the source-native branch probes but had a **report-version** assertion error, corrected before rerun).

**367 — original full two-frame AddImage:** The original-native executed postlink PC order was exactly:

```text
0x11dccc → 0x11dcd0 → 0x11dce4 → 0x11dcf0 → 0x11dd40 → 0x11e014
```

At `0x11dd40`, the untouched registers had **W21=1**, **W26=0**, **X19=1** and the source bit-mask **X9=0x2**. Since `0x11dd40 B.EQ #0x11dd68` was *not* taken, `TST X11,X9` had reported a nonzero membership bit. The original `0x11dd44 CMP W21,#2; 0x11dd48 B.LO #0x11e014` therefore **skipped the pair-constructor path intentionally for this accepted index-1 fixture**. The source estimator pair header at this point already spans one 128-byte record; this experiment does not establish that record's earlier constructor provenance. The 3×3 pair input ABI at `0x11de1c` was not reached on this fixture.

The static pinned scan decoded **85 original ARM64 instructions** and verified 10 exact opcode pins in the postlink decision region, finding 15 branch/call instructions and 25 relevant X8 references. The dynamic trace proves the W21/index-1 + nonzero bit gate, not the meaning of every other skip or the correct handling of three or more images.

**368 — actual native nested-vector branch precedence:** In the same original-ELF VM that created five native status5 pairs with original pose getters, test-supplied 28-byte-only rows reached exact original branch PC trace:

```text
0x128d84 → 0x128d88 → 0x128d8c → 0x128d90 → 0x128d94
→ 0x128d98 → 0x128d9c → 0x128da0 → 0x128da4 → 0x128da8 (STOP)
```

With both 28 and 36 rows present, the original took `0x128d84 → 0x128d88 → 0x128d8c → 0x128d90 → 0x129a64 (STOP)`. All supplied row contents survived unchanged and the original 128-byte pair was restored before finalizer FOV copy. These are **branch-entry** traces, not execution of real model residual producers, Ceres, or either nonempty branch body.

The Rust differential compares these exact original PC sequences and the status5 source outcome. Production camera/renderer code remains unchanged.
