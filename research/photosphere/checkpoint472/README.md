# Photosphere checkpoint472 — source-original Ceres AddResidualBlock caller after first residual constructor

## Verified predecessor

[Checkpoint471](../checkpoint471/README.md) [public native run #43882533539](https://github.com/Persie0/Playground/actions/runs/43882533539) passed. Its original GCam 8.8.225 ARM64 constructor executed the source `0x14d288 B 0x3fbca0`, the **existing explicitly host-substituted VM imported memmove** copied 32 bytes representing all four registered Ceres owner pointers, and original execution returned at source **`0x1348e0`** with unchanged original 192-byte Problem PImpl, registered parameter tree and original point/camera/provider state. The return was a *single residual-owner constructor*, not Ceres residual registration.

Original GCam APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

Original ARM64 `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Bounded original ARM64 caller continuation — native verified

Set `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES472=1` to enable the complete previous source-native chain through checkpoint471 and append this opt-in caller continuation. All other modes retain their earlier source stops.

`live_residual_registration_caller_frontier.py` resumes the **same original VM at `0x1348e0`** with the true source caller stack and source-constructed first residual. It follows **only original ARM64 ELF instructions** inside source Ceres AddResidualBlock body range `0x1348e0..0x134d00` and stops **before the first subsequent `BL/BLR`, `RET`, or `BR`**. The probe captures the original next instruction, registers `X0..X7`, PC/opcode trace, and selected residual-vector append instructions (if they actually execute).

Earlier static checkpoint452 locates original residual-vector operations near `0x134930`, `0x134940` and `0x134944`. The new probe uses original source opcode checks when those instructions are entered. It never synthesizes an append or calls Ceres registration on behalf of the original code; if the next dependency occurs before these stores, the receipt must say the append is **not yet verified**. All source original four parameter owner objects (80 bytes each), 48-byte RB-tree nodes, existing auxiliary four-owner vector, original four-source-pointer input, 32-byte original result array, new residual owner's copied parameter array, source cost/loss and 28-byte point observation must remain unchanged. The probe preserves the registered source PImpl region `+0x30..+0xbf`, permitting only observed changes inside the source Ceres residual vector header region `+0x00..+0x2f`; all mutations in that range are reported by exact byte offsets and hashes rather than described as registration prematurely.

## Public-only verification and limits

Use **only public `Persie0/Playground` GitHub Actions** with exact-SHA read-only `Persie0/decompile` checkout via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Recheck original APK/ELF hashes, all existing native checkpoints 454–471, this 472 source-native caller receipt, and unchanged original camera/matcher/point state. Delete original proprietary APK and ELF before uploading source-only diagnostics even on failure.

This experiment does **not** prove full Ceres residual registration, all 86 residuals, source cost/Jacobian evaluation, nonlinear solver parity, exposure equalization or panorama pixel parity unless those native stages are actually reached and tested. No PhotosphereRust behavior should be copied from this internal bookkeeping stage without an observable app-level parity requirement.

## Public original-source native validation — 16 November 2026

[Public Playground run #43886954919](https://github.com/Persie0/Playground/actions/runs/43886954919) **PASSED all stages**, including the exact original APK and ARM64 ELF SHA256 checks above, Python compilation, all prior source-native Ceres checkpoints 454–471, new checkpoint472 ARM64 caller trace, unchanged source original point/camera/provider/matcher data and native parameter-owner invariants. The job deleted the original APK/ELF before its source-only diagnostic artifact. It checked out source from private decompile commit `94a15cd1d819d0c2d0dd7e38e4f12b40bd08948e` read-only with the public `Persie0/Playground` token fallback. **No private repository Actions ran.**

The exact original ARM64 continuation contains **26 instruction entry events**, all decoded from the source GCam binary:

```text
0x1348e0  ldrb w8, [x19, #0xc]         source Problem flags
0x1348e4  str  x23, [sp, #0x30]        retain constructed residual owner
0x1348e8  cbz  w8, #0x13492c          original zero flag selects vector path
0x13492c  ldr  x25, [x19, #0x70]      original auxiliary vector owner
0x134930  ldp  x8, x9, [x25, #0x20]   residual vector end / capacity end
0x134934  cmp  x8, x9                 no spare vector capacity
0x134938  b.eq #0x13494c              branch to vector expansion
0x13494c  add  x0, x25, #0x18         source residual vector start header
0x134950  ldr  x22, [x0]             source residual begin
0x134954  sub  x23, x8, x22          existing residual vector byte length
0x134958  asr  x26, x23, #3          prior element count
0x13495c  add  x8, x26, #1           capacity growth target
0x134960  lsr  x9, x8, #0x3d
0x134964  cbnz x9, #0x134cb0         overflow guard (not taken)
0x134968  asr  x9, x23, #2
0x13496c  mov  x10, #0x7ffffffffffffff8
0x134970  cmp  x9, x8
0x134974  csel x8, x8, x9, lo
0x134978  cmp  x23, x10
0x13497c  mov  x9, #0x1fffffffffffffff
0x134980  csel x27, x8, x9, lo
0x134984  cbz  x27, #0x1349a0
0x134988  lsr  x8, x27, #0x3d
0x13498c  cbnz x8, #0x134cb4         allocation overflow guard (not taken)
0x134990  lsl  x0, x27, #3           new vector storage bytes
0x134994  bl   #0x3f19f4             STOP BEFORE original 8-byte malloc
```

At the first following native call boundary, source `X0=0x8` requests **8 bytes** of residual vector storage. The callsite is **`0x134994 BL #0x3f19f4`**, and the source-native captured registers `X0..X7` were `[0x8,0x7829dd80,0x20,0x7100ef78,0x0,0x20,0x7100e710,0x7100ec21]`. Only `X0` is asserted to be the allocation size; the remaining registers are incidental at this call and are not treated as malloc arguments.

The original residual-owner append instructions at `0x134940` and `0x134944` were **not executed**: the original condition `0x134938 b.eq` took the no-capacity branch to storage growth. The source 192-byte Problem PImpl had **no changed byte offsets**, and the auxiliary 56-byte vector header remained unchanged, so there is **no native residual registration or vector append yet**. The original Ceres parameter tree (four 48-byte nodes), four 80-byte owner objects, the original four-entry parameter owner vector, new residual owner's complete 32-byte metadata, its newly populated four-owner copy, the four original source parameter inputs, 28-byte point observation, cost/loss and source provider/camera/matcher state remained byte-for-byte unchanged.

**Next checkpoint473:** execute the original **`0x134994 BL #0x3f19f4`** 8-byte residual-vector storage allocation via the already-declared host allocator and continue the original vector growth/copy/ownership path to its next dependency. Only if native code actually appends the owner and updates the residual-vector end pointer can a first residual append be claimed. This is still not proof of all 86 registered residuals, cost/Jacobian execution, Ceres optimization, image exposure equalization or panorama pixel parity.
