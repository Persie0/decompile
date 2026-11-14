# Photosphere checkpoint458 — original post-sort duplicate pointer gate and Ceres parameter handoff

## Starting source-native evidence

Previous [public native four-image run #43641538932](https://github.com/Persie0/Playground/actions/runs/43641538932) verified actual original GCam 8.8.225 ARM64 `0x1347b4 BL #0x3cedb0`, four-element readonly jump target `0x3cf0e0`, original pointer sorting and source-native return to caller `0x1347b8`. The original Ceres Problem is source-constructed by checkpoint454, the 32-byte pointer scratch array allocated/copied in checkpoint456, with original camera/cost/loss/pair observations unchanged. The original imported memmove is a declared host shim.

## Original source-only post-sort scan

Public original source [Playground run #43644580131](https://github.com/Persie0/Playground/actions/runs/43644580131) **passed** the original GCam APK/ELF SHA256 checks, with the following original source instructions:

```text
0x1347b8  CBZ   X26,0x1347e4   exit if no pointer bytes
0x1347bc  ADD   X8,X26,#8      four-pointer sorted span + 8
0x1347c0  ADD   X9,X25,#8      first adjacent pair
0x1347c4  CMP   X8,#0x10
0x1347c8  B.EQ  0x1347e4     exit on last adjacent pair
0x1347cc  LDP   X10,X11,[X9,#-8]
0x1347d0  SUB   X8,X8,#8
0x1347d4  ADD   X9,X9,#8
0x1347d8  CMP   X10,X11
0x1347dc  B.NE  0x1347c4    continue while adjacent pointers differ
0x1347e0  CBNZ  X8,0x134cb8 duplicate error arm, excluded on 4-distinct path
0x1347e4  MOV   X0,X25      old sorted scratch owner
0x1347e8  STR   X25,[SP,#0x50]
0x1347ec  BL    0x3f1a98   imported native cleanup/free boundary
0x1347f0  B     0x134804
0x134804  STP   XZR,XZR,[SP,#0x48]  temporary vector clear
0x134808  STR   XZR,[SP,#0x58]
0x13480c  CBZ   W22,0x13486c
0x134810  TBNZ  W22,#31,0x134cac
0x134814  LSL   X0,X27,#1
0x134818  BL    0x3f19f4   second 32-byte temporary result vector
0x13481c..0x13482c  source computes/stores begin and cap
0x134830  BL    0x3fbba0   imported zero memset
0x134834..0x134850  source prepares parameter 0 ABI and stores end
0x134854  BL    0x133bd0   STOP BEFORE native parameter owner lookup
```

Static evidence does not establish actual execution. It does identify three adjacent pointer comparisons for four distinct sorted arguments, the source imported free call, new native allocation, imported zero filling and original first parameter-block creation handoff.

## New opt-in same-VM native probe

`PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES458=1` automatically enables previous source 454–457 and earlier native matcher/solver handoffs. The original first eligible `0→1` matcher pair uses the previous source-native cost owner and Ceres Problem. After returning from the real original four-pointer sort, the new bounded probe checks three adjacent comparisons directly against original four source pointer words. It follows *only* the genuine original no-duplicates path, executes the original `0x1347ec` free `BL`, source original second 32-byte scratch allocator at `0x134818`, source `0x134830` imported `memset` `BL`, and continues through `0x134850` to **stop at `0x134854` before the parameter-block lookup executes**.

The original native code owns every call and stack pointer/vector store; Python never fabricates any Ceres heap field or parameter node. Imported free, allocation, and memset service *implementations* remain those of the existing VM harness, and are reported as such, not as native Android Bionic execution. The earlier original imported memmove is also host-substituted.

The new probe must prove native first lookup ABI (X0=source 192-byte PImpl, X1=source parameter data pointer 0, W2=4), source-writable newly allocated vector begin/end/cap triple, 32 zero bytes at the new native buffer, original four input parameter pointers unchanged, original matcher-owned observation bytes unchanged, and original cost/loss/PImpl/216-byte auxiliary memory unchanged. It fails closed on any unexpected instruction, imported target, branch or allocation.

**Not executed:** the first actual `0x133bd0` parameter-owner lookup, any parameter-node insertion, Ceres residual registration or Jacobian/numeric optimizer; the source four-image setup does not constitute natural Android capture/exposure or output pixel-equivalence.

## Verified original native result — 14 November 2026

[Public Playground native four-image run #43646690406](https://github.com/Persie0/Playground/actions/runs/43646690406) **PASSED**, with original Google Camera 8.8.225 APK and ELF SHA256 checks, previous native matcher/pair/solver handoff and checkpoint454–457 regressions. Public-only workflow [Playground PR #86](https://github.com/Persie0/Playground/pull/86), including the review fix [PR #89](https://github.com/Persie0/Playground/pull/89), pins the exact read-only private research source commit `1b080861b9547e32f866f8354d7885483bea4340`. No private GitHub Actions. Original APK/ELF were deleted before artifact upload.

The first accepted original matcher pair `0→1` resumed source code **at original `0x1347b8`**, performed **54 original ARM64 source-PC visits** with three comparisons of adjacent ascending-sorted distinct 64-bit parameter addresses, skipped the duplicate-pointer rejection arm, called the imported source free at `0x1347ec`, executed the original second native 32-byte allocation request at `0x134818`, zero-initialized that result vector through source `0x134830` imported memset, and stopped immediately **before** original `0x134854 BL #0x133bd0`. No native lookup occurred. The original source-written parameter-array vector was correctly recorded with all three begin/end/capacity fields. Its newly allocated 32-byte zero buffer was at `0x7829dd80`, SHA256 `66687aadf862bd776c8fc18b8e9f8e20089714856ee233b3902a591d0d5f2925`. These fixture addresses and hashes are fixture-specific, not stable ABI requirements.

The source first parameter-block lookup ABI was verified **at the original callsite**: X0 = checkpoint454's genuinely constructed Ceres PImpl, X1 = original first camera parameter data pointer, W2 = 4. The existing original source parameter pointers, matcher-owned first 28-byte observation, 56-byte cost owner, Huber loss, 192-byte PImpl and 216-byte auxiliary remained byte-for-byte unchanged. All original six matcher statuses `[0,0,0,0,2,0]` and observation counts `[25,15,16,11,0,19]` (86 total), provider cameras and nested vector invariants passed the previous native regressions.

**Review correction:** Initial public runs #43645086245 and #43645648965 failed in instrumentation, not in the original ARM64 algorithm. A bounded traceback in [public diagnostic #43646172670](https://github.com/Persie0/Playground/actions/runs/43646172670) located the faulty test assertion: it expected `X0=32` *at the mapped allocator entry* even though the inherited host allocator hook had already replaced X0 with the returned heap pointer. The revised probe correctly validates the 32-byte request at original caller `0x134818`, and independently validates the returned allocation at `0x13481c`. The source-original binary and its branch semantics were never patched. The final public run passed.

Imported cleanup/free, malloc and memset implementation behavior is provided by the established VM harness; the original source `BL` callsites, subsequent source ARM64 setup/stack writes and return behavior are executed, but native Android Bionic imported-body equivalence is still **unverified**. The first original `0x133bd0` Ceres parameter-block lookup itself, any residual registration, all 86 numerical residuals, solver and final panorama remain **not** executed.

## Public-only validation

Use only public `Persie0/Playground` Actions with read-only exact research SHA `Persie0/decompile` checkout via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`; original ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Original proprietary APK/ELF deleted on success or failure before source-only artifacts; no private GitHub Actions. A production PhotosphereRust port requires separate numerical/residual parity, so not justified here.

## Next

At checkpoint459, source-trace the first original `0x133bd0` parameter-block owner lookup and its native 80-byte node allocation, map/tree ownership and pointer-size checks; never fabricate Ceres parameter node fields or bypass source-native helper dependencies.
