# Photosphere checkpoint488 — second original native Ceres registration dispatch

## Source-native starting point

[Checkpoint487](../checkpoint487/README.md) passed [public Playground run #44506533808](https://github.com/Persie0/Playground/actions/runs/44506533808). Original GCam 8.8.225 ARM64 took the genuine `0x128eb8 CBZ` branch for naturally null X0 and wrote the **second** point residual wrapper with vptr `0x3fe060`, cost data `0x7829e0b0`, HuberLoss(35) `0x7829e090`, parameter sizes `[4,4,2,1]` and original four camera/stack parameter-pointer arguments. The previous first residual/vector and four Ceres parameter owners were already source-native registered, both original Ceres cost/loss trees black with count=1. Checkpoint487 stopped **before** `0x128e04 BL #0x133ba0` on the continuous original second-row VM.

[Checkpoint455](../checkpoint455/README.md) independently source-executed that same original dispatch for the first observation (before any native residual registration), establishing its 31 original PC sequence through the first original Ceres scratch allocation at `0x13478c`. Checkpoint488 replays that verified instruction path **on the continuous source-native second-point state**, rather than fabricating a fresh Ceres PImpl or replacing the first residual.

## Original ARM64 execution and test gate

`live_second_residual_ceres_entry.py` executes:

```text
0x128e04 BL  #0x133ba0      original second Ceres registration call
0x133ba0 LDR X0,[X0]        source Problem wrapper -> existing 192B PImpl
0x133ba4 B   #0x134720     source Ceres registration implementation
0x134720..0x134738        original entry, PImpl and argument saves
0x13473c CBZ X1,#0x134c50  source cost owner nonnull
0x134740 LDP X9,X8,[X1,#8] native four-size parameter array bounds
0x134758 ASR X24,X27,#2   source computes size count = 4
0x134760 B.NE #0x134c70  source size count matches W4=4
0x13476c LDRB W8,[X19,#0xd] original Problem option byte
0x134770 CBNZ W8,#0x134804  original default path (flag=0)
0x13477c CBZ W22,#0x1347f4  positive count
0x134780 TBNZ W22,#31,#0x134cac source nonnegative
0x134784 LSL X26,X27,#1  native scratch byte size = 32
0x134788 MOV X0,X26        32-byte requested allocation
0x13478c BL #0x3f19f4    STOP: scratch allocation NOT executed
```

An **exact 31-PC whitelist** verifies the actual instruction sequence, including the original direct forwarding thunk. The source call arguments must refer to the source-native stack Problem wrapper `SP+0x4a0`, existing PImpl, second point owner, second HuberLoss and the four source-written parameter pointers at `SP+0x2b0`; native source size metadata must decode as `[4,4,2,1]`. The original Ceres body must naturally set `X19=PImpl`, `X21=second cost owner`, `X20=second HuberLoss`, `X23=parameter pointer array`, `X22/X24=4`, and `X26/W0=32`, with stack pointer `SP-0xd0`. The probe deliberately stops before executing the imported 32-byte allocation, native memmove and sort, and subsequent parameter-object lookup/ownership insertion.

The original CPU is allowed to write only its new native call frame. It must **not** mutate the original 192-byte PImpl, first cost/loss black owner tree nodes or counts (one each), previously registered first residual/vector or four parameter owners, first and second source point/cost data, second 56-byte cost wrapper, new HuberLoss, parameter-size bytes, caller source Problem wrapper, four parameter-pointer stack array or earlier camera/matcher/provider state. The observer records original PC/opcode trace, source stack writes, actual pointers/flags/sizes and preserved memory, but **does not synthesize a second residual**.

## Public validation

Validate only using public `Persie0/Playground` Actions and a read-only exact source SHA checkout of private `Persie0/decompile` via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify original GCam APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and original ARM64 ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, earlier original `free` import provenance, full source-native 474–488 chain and predecessor bytes. Delete proprietary binaries before uploading source-only diagnostics. No private repository Actions.

**Next checkpoint489:** execute the original `0x13478c` scratch allocator and verified imported copy/sort sequence on the second-residual state, eventually allowing an observed second parameter-owner lookup and residual insertion when every boundary is verified. This checkpoint establishes the original **second AddResidualBlock entry**, **not** completed second residual registration, Android Bionic memory semantics, complete Ceres 86-point iteration, nonlinear optimization, image exposure normalization, seam blending or pixel parity.


## Exact public source-native result — 20 November 2026

[Corrected public Playground run #44743145550](https://github.com/Persie0/Playground/actions/runs/44743145550) **PASSED every stage**, using read-only private source commit `6054323b3e6d7351bb2f56cab986d8b2c648b146`. Original GCam 8.8.225 APK/native ARM64 ELF checksums, original ELF imported `free` symbol, Python compilation, complete native predecessor chain 474–487, checkpoint488 second registration dispatch and protected-state assertions, proprietary binary removal and source-only diagnostic upload all succeeded. All GitHub Actions were in the public `Playground` repository.

The [initial public run #44741768202](https://github.com/Persie0/Playground/actions/runs/44741768202) verified original binaries/source and reached the final checks, but rejected a **diagnostic receipt bug**, not an original ARM64 opcode: checkpoint487's earlier point index and X0–X4 ABI fields were being read after the opt-in checkpoint488 native execution repurposed X24 and argument registers. Checkpoint487 now snapshots these values **at its original `0x128e04` boundary before invoking checkpoint488**; neither source registers nor original memory are modified by the observer. The corrected exact-SHA run passed.

On the same continuous native VM after the first registered residual, GCam's original **second** Ceres registration entry executed 30 ARM64 instructions and reached its 31st instruction-entry boundary, with original source PC trace:

```text
0x128e04  BL  #0x133ba0     second native Ceres callsite
0x133ba0  LDR X0,[X0]       source Problem wrapper -> PImpl
0x133ba4  B   #0x134720    source forwarding tail
0x134720  SUB SP,SP,#0xd0   genuine Ceres stack frame
0x134724  STR X30,[SP,#0x70]
0x134728  STP X28,X27,[SP,#0x80]
0x13472c  STP X26,X25,[SP,#0x90]
0x134730  STP X24,X23,[SP,#0xa0]
0x134734  STP X22,X21,[SP,#0xb0]
0x134738  STP X20,X19,[SP,#0xc0]
0x13473c..0x13476c  actual cost, four-size and PImpl option checks
0x134770  CBNZ W8,#0x134804  option flag zero, not taken
0x134774  STP XZR,XZR,[SP,#0x48]
0x134778  STR XZR,[SP,#0x58]
0x13477c  CBZ W22,#0x1347f4  positive parameter count, not taken
0x134780  TBNZ W22,#31,#0x134cac nonnegative, not taken
0x134784  LSL X26,X27,#1    source scratch bytes 32
0x134788  MOV X0,X26         source native X0=32
0x13478c  BL #0x3f19f4      STOP before allocator call
```

Native original caller arguments at `0x128e04`:

```text
X0=0x7100f4a0   native Problem wrapper
X1=0x7829e0e0   second source cost owner
X2=0x7829e090   second source HuberLoss(35)
X3=0x7100f2b0   four native parameter pointer words
W4=4           source residual parameter-block count
```

The native source forwarded to existing first-residual PImpl `0x7829db80`, read the second owner's genuine native `[4,4,2,1]` size array and chose the valid four-block/zero-flag path without rewriting X0–X4. At the stop, `X19=PImpl`, `X21=second owner`, `X20=second HuberLoss`, `X23=parameter array`, `X22=X24=4`, `X27=16`, `X26=W0=32`; the native stack pointer is `SP=0x7100ef30`.

Original native ARM64 performed **14 eight-byte stack-frame writes only**, at `0x134724..0x134738` and `0x134774..0x134778`. Its frame writes include saved original return address `0x128e08`, second owner `0x7829e0e0`, second cost-data pointer `0x7829e0b0`, second Huber pointer `0x7829e090`, and original camera/model registers. **Protected source writes: none.** The 192-byte PImpl, four native registered parameter owners/tree nodes, first original registered residual/vector, black cost/loss ownership trees (count one each), second cost owner, second Huber and 40-byte numerical cost data, original 28-byte matcher point and earlier camera/provider state remained unchanged.

**Next checkpoint489:** continue from original `0x13478c` to execute its 32-byte scratch allocation and imported parameter-pointer copy, then identify the original sort call frontier; previous checkpoint456 verified these instructions on the pre-registration first-point fixture, not on the present continuous second-residual state. No second residual has yet been inserted. Actual Android Bionic malloc/free/memmove implementations, full 86-point source residual registration, numerical Ceres optimization, exposure uniformity, stitching and panorama pixel equality remain unverified.
