# Photosphere checkpoint482 — original Ceres residual-parent caller after first AddResidualBlock

Checkpoint481 passed [public Playground run #44358359237](https://github.com/Persie0/Playground/actions/runs/44358359237), proving original GCam 8.8.225's `0x134bc8 RET` returned into parent `0x128e08`, whose first unexecuted instruction is `ldr x8, [x21]`. It independently resolved original `0x3f1a98` via the ARM64 ELF `.plt/.rela.plt` symbol `free`, but the inherited checkpoint188 emulator still host-substitutes that imported deallocation.

The new `live_parent_residual_caller.py` continues **the same original live ARM64 VM** beginning precisely at `0x128e08`. It executes unmodified parent instructions within `[0x128e08,0x128fc0)` until the next unexecuted BL, BLR, RET, BR, native trap, out-of-range branch, or backward branch/loop edge. The last boundary is *observed, not executed*. A backward branch is deliberately treated as an independent dependency because it could reenter Ceres residual construction under a new loop state; this checkpoint must not silently start a second residual registration.

The native code hook records exact source PCs/opcodes, the X21 owner pointer and initial dereferenced word, X0–X7, X19–X22, LR and SP at the boundary, and original native memory writes. It snapshots the exact source PImpl (192 bytes), distinct first-cost and Huber-loss 48-byte ownership nodes, and all parameter/residual/point/cost/loss/camera predecessor snapshots inherited from checkpoint474. Original root pointer, source black color and original cost/loss owner identity must be preserved; new mutations (including legitimately modified parameter and residual owners) are reported with actual byte offsets rather than guessed away. The two tree counts at the stop must remain at least one. No Ceres memory writes are synthesized by the observer.

The standalone checkpoint481 native return and receipt are preserved unless `PHOTOSPHERE_FOURTH_CERES482=1` is explicitly set, alongside prior `PHOTOSPHERE_THIRD_SHIFT407=2` and all `PHOTOSPHERE_FOURTH_CERES474` through `481` flags enabled.

## Native validation

Run only in **public `Persie0/Playground` Actions** with the read-only exact decompile research SHA and `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify original GCam APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Check source compilation, original destructor `free` relocation identity, full native predecessor chain, bounded source instructions and protections; remove original binaries before source-only artifacts. Do not merge research until native CI passes.

This source-native parent control-flow experiment does not establish registration of all 86 residuals, Android `free` behavior, numerical Ceres optimizer execution, camera autoexposure matching, blending, or panorama pixel equality. No app-visible PhotosphereRust port is justified by parent loop bookkeeping alone.


## Source-native verified receipt — 18 November 2026

Public [Playground run #44369518597](https://github.com/Persie0/Playground/actions/runs/44369518597) **PASSED every stage**, executing original GCam 8.8.225 on a read-only exact research-source commit `83e0e1e3ac6a29211f863ea89b86a6d864428bc5`. Original APK and ARM64 ELF SHA256s, Python compilation, original `free` ELF relocation identity, all 474–481 native predecessors, checkpoint482 native caller, binary cleanup and source-only artifact upload succeeded. No private repository Actions were used.

The original ARM64 parent at `0x128e08` executed 14 source instructions and stopped **before** `0x128e40 BL #0x129e80`:

```text
0x128e08 ldr  x8, [x21]                   first source parent instruction
0x128e0c mov  x9, #0x6db7
0x128e10 ldr  x28, [x19]
0x128e14 movk x9, #0xb6db, lsl #16
0x128e18 movk x9, #0xdb6d, lsl #32
0x128e1c add  x25, x25, #0x1c             advance source point pointer 28B
0x128e20 movk x9, #0x6db6, lsl #48
0x128e24 sub  x8, x8, x28
0x128e28 asr  x8, x8, #2
0x128e2c mul  x8, x8, x9                 multiply by magic index/divisor constant
0x128e30 cmp  x8, x24
0x128e34 b.ls #0x128ec8                 source condition NOT TAKEN
0x128e38 ldr  x8, [sp, #0x4e8]
0x128e3c ldr  w0, [x8, #0x20]            source W0 = 1
0x128e40 bl   #0x129e80                 STOP before source helper execution
```

The next helper is original `0x129e80`, independently named `POINT_HELPER_TARGET` in checkpoint442 source, **with verified native X0=1** at the boundary. Original X21 at entry `0x7829c068` points to a mapped source object; its first 8 bytes were `bce4227800000000`. At the call boundary: SP `0x7100f000`, X19 `0x7829c060`, X20 `0`, X21 `0x7829c068`, X22 `0x780adc40`, X8 `0x780adcc8`. The `B.LS` alternative branch to `0x128ec8` was **not executed** and remains unverified.

There were **no native memory writes** in this parent segment. All protected Ceres and parameter/residual snapshots remained bit-for-bit unchanged. The PImpl changed offsets were `[]`, both black cost/HUBER owner tree nodes changed offsets were `[]`, both tree counts remain **1**, and original `free` remains host-substituted by the older fixture.

**Next checkpoint483:** investigate and execute the original helper `0x129e80` under the source X0=1, with a bounded ARM64 PC range and explicit stop before unknown downstream calls, while preserving the source pointer/count provenance. The helper's behavior must be observed, not inferred from its historical `POINT_HELPER_TARGET` label. Complete residual registration, optimizer convergence, device exposure uniformity, blending and panorama pixels are not yet verified.
