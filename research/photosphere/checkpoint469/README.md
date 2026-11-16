# Photosphere checkpoint469 — source-original residual owner constructor entry

## Verified predecessor

[Checkpoint468](../checkpoint468/README.md), [public Playground native run #43782279878](https://github.com/Persie0/Playground/actions/runs/43782279878), passed the full prior original GCam four-image Ceres chain through the source **32-byte allocation** at `0x1348b8 BL 0x3f19f4`. It traced **11 instruction-entry events**, confirmed the resulting allocation pointer `0x7829dfe0` on the synthetic fixture, and stopped before the source-original `0x1348dc BL 0x14d238` call into the apparent residual owner initializer.

Original Google Camera 8.8.225 APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

Original ARM64 `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Opt-in original ARM64 constructor frontier — source-native verified

Set `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES469=1` to select the complete predecessor native chain through checkpoint468 automatically. Earlier modes remain unchanged by default.

`live_residual_owner_constructor_frontier.py` resumes the exact same original-source ARM64 VM at **`0x1348dc BL 0x14d238`**, with source-proven ABI arguments `X0` pointing to the freshly allocated 32-byte native object, `X1` the original point cost owner, `X2` the original HuberLoss owner and `X3` the source-owned four-parameter pointer vector on the caller's stack. It enters the original **`0x14d238`** function rather than substituting a Python constructor, with original ELF bytes unchanged. Its original static function region `0x14d238..0x14d3d8` was identified in checkpoint453's independently checksum-pinned disassembler.

The probe executes original source instructions until **the first nested `BL/BLR` in the constructor**, stopping before that dependency executes, or, if no nested call is encountered, until the genuine `RET` reaches the original caller **`0x1348e0`** (stop before the caller instruction). It captures the exact original path, call arguments, live stack pointer, and first nested dependency; it records SHA256 digests of the 32-byte residual candidate before and after source execution. It does not claim the constructor returned unless the original source actually returns.

The source-owned 192-byte Ceres Problem PImpl, all **four** registered 48-byte map nodes and four 80-byte parameter owners, source native auxiliary four-entry vector, original four-pointer result array, source input parameters, 28-byte point observation, cost owner and Huber loss are compared byte-for-byte to the verified checkpoint468 state. Original provider-owned cameras, match graph and all six pair records must remain unchanged. Unexpected entrypoints, source branches outside the original constructor, duplicate nested imports, premature exits and unintended owner mutations fail closed rather than being hidden.

## Public verification and limits

Run only public `Persie0/Playground` GitHub Actions with exact-SHA read-only private research checkout using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Validate original APK/ELF SHA256, predecessor native checkpoints 454–468, the source-native 469 receipt and source camera/point/matcher invariants. Remove original APK/ELF on success or failure before any source-only diagnostic upload.

Checkpoint469 is **not** proof of a fully returned residual-owner constructor if it stops at a nested call. Even a returned constructor does not prove that the residual object has been linked into the Ceres Problem, that 86 residuals have been registered, that nonlinear optimization runs, or that exposure/pixel parity has been achieved. Imported malloc in the preceding checkpoint remains an explicit VM host substitute, not Android Bionic. No PhotosphereRust app behavior should be changed from this internal bookkeeping stage without concrete output parity evidence.

## Public source-native verification — 16 November 2026

[Public Playground Actions run #43788676338](https://github.com/Persie0/Playground/actions/runs/43788676338) **PASSED** its complete job, including original APK/ELF SHA256, Python compilation, checkpoints 454–468 original-native regression chain, original six matcher pair statuses `[0,0,0,0,2,0]`, 86 source-owned 28-byte observations and their camera/provider preservation checks, original 469 constructor-entry probe, proprietary binary cleanup and source-only diagnostic upload. The public workflow checked out private decompile research source **`55465008a94214f46c2965ce09d33a0b358d60e3` read-only** with the prescribed token fallback. No private-repo Actions ran.

The live original execution reached **14 ARM64 instruction entry PCs**:

```text
0x1348dc   bl    #0x14d238                  source residual ctor call
0x14d238   stp   x30, x21, [sp, #-0x20]!   save source call state
0x14d23c   stp   x20, x19, [sp, #0x10]
0x14d240   ldp   x9, x8, [x1, #8]         cost size-vector bounds
0x14d244   mov   x21, x0                   retain 32-byte residual owner
0x14d248   mov   w19, w4                   retain source count
0x14d24c   mov   x20, x3                   retain result owner pointer vector
0x14d250   stp   x1, x2, [x21]            write cost and Huber loss pointers
0x14d254   sub   x8, x8, x9               source size-vector byte length
0x14d258   asr   x9, x8, #2               number of int32 parameter sizes
0x14d25c   lsl   x8, x8, #1               bytes for owner pointer array
0x14d260   cmp   xzr, x9, lsr #61         source oversized array guard
0x14d264   csinv x0, x8, xzr, eq          choose allocator size / error value
0x14d268   bl    #0x3f1a90                STOP BEFORE nested allocator
```

The source-original constructor did **not return**. Its first native nested dependency is **`0x14d268 BL #0x3f1a90`**; original `X0=0x20` requests another **32 bytes** for the parameter pointer array. Existing reverse-engineering fixtures identify `0x3f1a90` as a native allocation boundary, but this checkpoint deliberately **does not execute or host-substitute that second allocator call**. Original argument registers at the new call boundary were `X0..X7 = [0x20,0x7829db30,0x7829dae0,0x7100ef78,0x0,0x20,0x7100e710,0x7100ec21]`. Those pointers are source fixture values, not stable Android ABI constants.

The original 32-byte residual candidate remained at `0x7829dfe0`. Its payload SHA256 changed from `66687aadf862bd776c8fc18b8e9f8e20089714856ee233b3902a591d0d5f2925` to **`6e51e0f0d72b2f629dd03f4c0dc50bece16f11beadda15288e9f8bb6fe478e9b`** after the actual ARM64 source stored cost/loss pointers. Source code and probe never wrote those bytes directly.

All four original 48-byte Ceres map nodes, four original 80-byte parameter owners, auxiliary four-owner vector, native PImpl, caller result array with all four pointers, original 28-byte point data, cost, loss and original four parameter inputs remained byte-for-byte unchanged. The original camera/provider/matcher regressions passed.

**Next checkpoint470:** resume genuine ARM64 **`0x14d268 BL #0x3f1a90`**, verify the second source-initiated 32-byte array allocation under the VM host allocator, then trace source-original constructor writes/copy and its next dependency. Do not call this a completed residual object, Ceres residual registration, a nonlinear solve, exposure harmonization or rendered panorama parity before actual native execution.
