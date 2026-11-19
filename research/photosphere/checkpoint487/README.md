# Photosphere checkpoint487 — second original Ceres residual wrapper and call boundary

## Proven predecessor

[Checkpoint486](../checkpoint486/README.md) passed [public Playground run #44504338675](https://github.com/Persie0/Playground/actions/runs/44504338675) on a hash-pinned original GCam 8.8.225 ARM64 fixture. The same live VM had created one original registered residual, preserved the four native Ceres parameter owners and both original ownership trees (black, count 1 each), then constructed the **second** original matcher point's 40-byte numerical cost data, new 24-byte HuberLoss(35), and 56-byte cost owner. It verified live source stack vtable `0x3fe0b8` against original ELF GOT `[0x412180]+0x10`, copied rodata parameter-block sizes `[4,4,2,1]` into an original-native 16-byte buffer and set residual dimension `2`. Native execution stopped before `0x128eb8 CBZ X0,#0x128db4`, with **source-native X0=0**, not patched.

Earlier [checkpoint451](../checkpoint451/README.md) executed the corresponding source-native row branch and wrapper on a bounded five-pair first-observation fixture, but without the continuous first residual registration established in checkpoints 474–486.

## New bounded original ARM64 execution

`live_second_residual_wrapper_branch.py` executes original `0x128eb8 CBZ X0,#0x128db4` on the **same live, source-created second-observation Ceres VM** and then executes unmodified original ARM64 `0x128db4..0x128e00`, stopping before the next registration call at **`0x128e04 BL #0x133ba0`**. The alternate nonnull `0x128ebc..0x128ec4` destructor/free branch must not execute.

```text
0x128eb8 cbz x0,#0x128db4       source X0=0, branch expected TAKEN
0x128db4 add x8,x29,#0x10       end of native 16-byte size buffer
0x128db8 adrp x9,#0x3fe000
0x128dbc add x9,x9,#0x60
0x128dc0 add x0,sp,#0x4a0       original Ceres/problem stack wrapper
0x128dc4 add x3,sp,#0x2b0       four source-native parameter pointers
0x128dc8 mov x1,x28             second native 56-byte cost owner
0x128dcc stp x8,x8,[x28,#0x10]  original 16-byte size-buffer end/cap
0x128dd0 mov w8,#1
0x128dd4 mov x2,x26             original second HuberLoss(35)
0x128dd8 mov w4,#4              four Ceres parameter blocks
0x128ddc stp x9,x29,[x28]      final row wrapper vptr+size pointer
0x128de0 add x24,x24,#1         original second point index advance
0x128de4 str w8,[x28,#0x30]    owner flag=1
0x128de8 add x8,sp,#0x4b0
0x128dec str x27,[x28,#0x28]   second 40-byte point cost data pointer
0x128df0 str x23,[sp,#0x2b0]  original camera parameter pointer A
0x128df4 str x8,[sp,#0x2c0]
0x128df8 add x8,sp,#0x4a8
0x128dfc str x22,[sp,#0x2b8]  original camera parameter pointer B
0x128e00 str x8,[sp,#0x2c8]
0x128e04 bl  #0x133ba0         STOP; second registration NOT executed
```

The observer verifies that `SP+0x4a0` points to the **already source-constructed first Ceres PImpl**, `X0` is originally null at the branch, the owner and parameter size pointers agree with native checkpoint486 outputs, and actual preexisting native `X23/X22` camera pointers are preserved. It records the original PCs/opcodes, native writes, owner/index fields, four reconstructed parameter-pointer bytes, and X0–X4 at the stopped original `BL` boundary. It verifies the native second cost owner contains final wrapper vptr `0x3fe060`, buffer pointer `+8`, end/cap pointers `+16/+24`, dimension `2` at `+32`, second cost data `+40`, and owner flag `1` at `+48`.

There must be exactly ten original source writes: six to the new second owner and four to the source stack parameter-pointer array. Existing Ceres problem state, first four parameter owners/native tree nodes, first registered residual/vector, both earlier black cost/loss ownership trees (count 1 each), second HuberLoss and 40-byte point cost data, matcher-owned 28-byte source row, original camera/provider state and any previous protected snapshots remain unchanged. No test-synthesized writes are allowed. The source-native address and argument preparation **do not constitute registration of the second residual** until the original `0x133ba0` dispatch/forwarding Ceres implementation is executed and its effects verified.

## Public validation and limitations

Check only in **public `Persie0/Playground` GitHub Actions**, never private repository Actions, using exact read-only `decompile` research commit and `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify original GCam 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, original ARM64 ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, original `free` ELF PLT identity, full checkpoint474–487 source-native chain, opcode/write/state assertions, original binary cleanup and source-only artifact upload. Merge only after this public native CI succeeds.

**Next checkpoint488:** execute the original `0x128e04 BL #0x133ba0` and forwarding thunk into the actual AddResidualBlock implementation (original `0x134720`), verifying the new second cost/huber ownership effects and residual-vector count before advancing further. Complete repeated 86-point registration, actual Bionic malloc/free, Ceres numerical optimizer, exposure brightness matching, seam/blending and final panorama pixel parity remain unverified. No PhotosphereRust port is justified solely by internal Ceres wrapper construction.


## Verified source-native checkpoint487 — 19 November 2026

[Public Playground run #44506533808](https://github.com/Persie0/Playground/actions/runs/44506533808) **PASSED every stage** using exact read-only research source commit `35f54a541be5e3e0b85dd07db6c2b547486695b8`. Original GCam 8.8.225 APK/native ELF SHA256, Python compilation, original ELF `free` import provenance, the source-native 474–486 predecessor chain, checkpoint487 ARM64 branch/owner/stack invariants, proprietary binary removal and source-only diagnostic upload all succeeded. **No private repo GitHub Actions** were used.

The original `0x128eb8 CBZ X0,#0x128db4` executed with **source X0=0** and took the branch to `0x128db4`. The original wrapper assembly executed 21 instructions after the branch, with the full PC trace `0x128eb8,0x128db4,0x128db8,...,0x128e00,0x128e04`. Execution **stopped before** source `0x128e04 BL #0x133ba0` (the forwarding thunk into underlying Ceres AddResidualBlock). The nonnull cleanup/free branch at `0x128ebc..0x128ec4` was never entered. Original point index in X24 advanced **1 → 2**. No source memory writes were synthesized.

Native ARM64 wrote precisely **ten entries**, exclusively to the new cost owner and the original stack parameter-pointer argument array:

```text
0x128dcc [0x7829e0f0] 8B 0x7829e130  size-array end
0x128dcc [0x7829e0f8] 8B 0x7829e130  size-array capacity
0x128ddc [0x7829e0e0] 8B 0x3fe060    wrapper vtable
0x128ddc [0x7829e0e8] 8B 0x7829e120  source size array pointer
0x128de4 [0x7829e110] 4B 0x1         source owner flag
0x128dec [0x7829e108] 8B 0x7829e0b0  second point cost data
0x128df0 [0x7100f2b0] 8B 0x780adc20  camera parameter block A
0x128df4 [0x7100f2c0] 8B 0x7100f4b0  stack parameter block C
0x128dfc [0x7100f2b8] 8B 0x780adc40  camera parameter block B
0x128e00 [0x7100f2c8] 8B 0x7100f4a8  stack parameter block D
```

The second 56-byte owner `0x7829e0e0` now has vptr `0x3fe060`, 16-byte size-buffer `0x7829e120`, identical end/capacity pointers `0x7829e130`, dimension=2, original second-row 40-byte cost data `0x7829e0b0`, and flag=1. The source parameter sizes remain **[4,4,2,1]**. Original camera and stack argument pointers were **already identical before** the native stores; the source still executed all four argument writes.

The actual original native Ceres Problem stack wrapper at `0x7100f4a0` contains earlier PImpl pointer `0x7829db80`. Original ARM64 call ABI at the unexecuted `0x128e04` is:

```text
X0 = 0x7100f4a0   original source stack Problem wrapper
X1 = 0x7829e0e0   second source-native 56B cost owner
X2 = 0x7829e090   second source-native 24B HuberLoss(35)
X3 = 0x7100f2b0   four source-native parameter pointers
W4 = 4            original Ceres parameter-block count
```

Previously registered first residual/vector, four parameter owners/tree nodes, first cost/loss ownership trees (black/count=1 each), second HuberLoss(35), second 40-byte cost-data object, original matcher row, camera and provider predecessor snapshots stayed byte-for-byte unchanged; there were **no unexpected source writes**.

**Next checkpoint488** can source-execute original `0x128e04 BL #0x133ba0` and its PImpl forwarding branch `0x133ba4 B #0x134720` into the second AddResidualBlock implementation, bounded to its next unresolved Ceres dependency. It must verify actual Ceres side effects before calling the second residual registered. Original Android malloc/free remained host-substituted; complete 86-point residual registration, numerical optimizer, exposure/brightness balancing, seam blending and panorama-pixel equality are still unverified.
