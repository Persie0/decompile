# Photosphere checkpoint476 — original post-rebalance Ceres ownership caller

## Native predecessor

[Checkpoint475](../checkpoint475/README.md) passed public [Playground run #43969026102](https://github.com/Persie0/Playground/actions/runs/43969026102). The original GCam 8.8.225 ARM64 instruction at `0x110178` wrote `1` to the 48-byte cost-ownership node's color byte `+0x18`, making the first ownership-tree root black; original `0x11030c RET` returned to `0x134aac`. The verified four Ceres parameter owners, first residual-vector entry, cost/loss/point, camera, matcher, and provider state did not change.

## Source-native continuation

Use the opt-in variables `PHOTOSPHERE_THIRD_SHIFT407=2`, `PHOTOSPHERE_FOURTH_CERES474=1`, `PHOTOSPHERE_FOURTH_CERES475=1`, and `PHOTOSPHERE_FOURTH_CERES476=1`.

The new `live_cost_ownership_caller.py` enters the *same live native ARM64 VM* at `0x134aac` after 475's verified helper return. It decodes and executes only original caller instructions in `0x134aac..0x134cff`. It stops **before** any next `BL`, `BLR`, `RET`, `BR`, or unconditional branch leaving the bounded caller. The precise stop PC, opcode, call arguments, native writes, PImpl changed offsets, original cost-tree node hashes and candidate ownership count before/after are recorded. No imported call is emulated without prior verification and no Ceres memory is written by the Python observer.

The original ownership-tree header and root `PImpl +0x90/+0x98` must continue referencing the genuine allocated cost node, which retains its black root color and cost-owner payload. Mutations to the 192-byte PImpl may occur only in the independently observed ownership-tree region `+0x90..+0xbf`; the verified parameter tree and earlier PImpl prefix stay unchanged. The existing four 80-byte Ceres parameter owners, their four 48-byte parameter tree nodes, pointer arrays, first 32-byte residual metadata, first auxiliary residual-vector entry, point, cost, loss and camera/provider predecessor state must remain intact. The word `PImpl+0xa0` is recorded as **candidate ownership-tree count** by analogy with the verified parameter tree offset; do not infer its semantics until the original native trace confirms it.

An ownership map insertion is **not** proof all 86 residuals have been registered; it is not native Ceres residual evaluation or solver convergence. Nor does it imply exposure-brightness matching or panorama pixel parity. Do not modify PhotosphereRust solely to imitate internal Ceres tree bookkeeping.

## Validation policy

Use public `Persie0/Playground` GitHub Actions only, with the exact-source SHA pinned in a read-only private repository checkout and `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify GCam 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Always delete the original binaries before any artifact upload. Merge only after an exact-SHA public source-native run passes.


## Public native validation — 16 November 2026

[Public Playground run #43975233187](https://github.com/Persie0/Playground/actions/runs/43975233187) **PASSED all stages**, using read-only, exact decompile source commit `40b6229b6598bdf9a2a5b2d062cbcbd3829363c4`. The workflow verified the original GCam APK and ARM64 ELF SHA256, compiled the source probes, replayed the complete original predecessor chain through checkpoint475 and the checkpoint476 caller, checked all predecessor invariants and the bounded new source-native receipt, deleted proprietary APK/ELF, and uploaded source-only diagnostics. It used the public `Persie0/Playground` repository and the approved secrets fallback; no private repository Actions ran.

The verified **18 native instruction-entry events** are:

```text
0x134aac  ldr  x8, [x19, #0xa0]        original cost-ownership tree count
0x134ab0  add  x8, x8, #1
0x134ab4  str  x8, [x19, #0xa0]        native count 0 -> 1
0x134ab8  ldr  w8, [x22, #0x28]        original 48-byte cost owner node counter
0x134abc  add  w8, w8, #1
0x134ac0  str  w8, [x22, #0x28]        native node metadata 0 -> 1
0x134ac4  cbz  x20, #0x134b94
0x134ac8  ldr  w8, [x19, #4]
0x134acc  cmp  w8, #1
0x134ad0  b.ne #0x134b94
0x134ad4  mov  x22, x19
0x134ad8  ldr  x23, [x22, #0xb0]!
0x134adc  cbz  x23, #0x134b1c
0x134b1c  mov  x23, x22
0x134b20  ldr  x21, [x22]
0x134b24  cbnz x21, #0x134b88
0x134b28  mov  w0, #0x30
0x134b2c  bl   #0x3f19f4             STOP BEFORE second 48-byte allocation
``

Exact native writes:

```text
0x134ab4 [0x7829dc20] size=8 value=0x1    PImpl +0xa0 count 0 -> 1
0x134ac0 [0x7829e058] size=4 value=0x1    first 48-byte node +0x28 count 0 -> 1
```

The PImpl changed only at byte offset `0xa0` (=160), with candidate count `0 -> 1`; the original root/color/parent/cost-owner payload remained intact. The first 48-byte cost-ownership node SHA256 changed from `199e63bd046d843be917fe3ab46ae5ae6beb39f9a35aa94a348a1427fdb3afb2` to `30c14694373441af1714fab9a813cf423e325dd64c8ee9c3c165b8ee88377436` due to original native writes. Four Ceres parameter owners and tree nodes, first constructed residual, parameter pointer arrays, first residual-vector append, cost/loss/point, and prior camera/matcher/provider invariants passed.

At the stop, original source X0 is **0x30 (48 bytes)** and the source seeks to allocate a second 48-byte ownership-tree node with `0x134b2c BL #0x3f19f4`. No second node has been allocated or inserted in this checkpoint; no cost/residual numeric evaluation or nonlinear optimizer execution is asserted.

**Next checkpoint477:** source-execute the second 48-byte node allocator and bounded original caller, observe insertion into the original distinct `PImpl+0xb0` ownership tree without assuming its payload semantics (possibly the Huber-loss owner), and preserve the already verified first cost-node count and entire residual/parameter state. Do not infer full Ceres registration from two internal ownership nodes.
