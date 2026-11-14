# Photo Sphere checkpoint456 — native Ceres scratch allocation and imported 32-byte copy

## Starting point

Checkpoint455 [public original native run #43631465155](https://github.com/Persie0/Playground/actions/runs/43631465155) proved real original GCam 8.8.225 ARM64 first-point callsite `0x128e04` → original Ceres PImpl forwarder `0x133ba0` → original `0x134720` and four native parameter block sizes `[4,4,2,1]`. That check stopped **before** executing the first `0x13478c BL 0x3f19f4` 32-byte allocation. Checkpoint454 independently source-executed the original native 192-byte Ceres Problem, 56-byte and 216-byte auxiliary owners. Six source-owned matcher pairs retain statuses `[0,0,0,0,2,0]` and 28-byte observation counts `[25,15,16,11,0,19]` (86 total).

## New bounded original source path

Opt in with `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES456=1`. Existing checkpoint455 is first verified independently; its exact 31-PC registration-entry trace still stops before the first allocator. A second stage then resumes the **same source-original VM state at original PC `0x13478c`**:

```text
0x13478c  BL   0x3f19f4       original caller requests 32 bytes (4 pointers)
0x134790  MOV  X1,X23          original source pointer-array base
0x134794  MOV  X2,X26          32-byte copy length
0x134798  MOV  X25,X0          retain original mapped-allocator returned pointer
0x13479c  UBFX X28,X27,#2,#61 four 64-bit pointers
0x1347a0  BL   0x3fbb60       imported memmove
0x1347a4  LSL  X26,X28,#3     32-byte sorting span
0x1347a8  ADD  X2,SP,#0x30    sorting temporary stack scratch pointer
0x1347ac  ADD  X1,X25,X26     scratch buffer end
0x1347b0  MOV  X0,X25         scratch buffer begin
0x1347b4  BL   0x3cedb0      stop BEFORE sorting executes
```

Original ARM64 source control-flow and copy-call arguments are checked byte for byte. The 32-byte scratch destination is genuinely allocated by the existing mapped allocator (not supplied by the test). The copied 32 bytes must exactly match the four *source-written* parameter-pointer slots at `SP+0x2b0`, which contain the two original camera-model pointers and two original stack-local model parameter pointers.

**Explicit host boundary:** the original source `BL 0x3fbb60` is executed, but the imported `memmove` target is served by the pre-existing *host* VM copy shim. The original Bionic copy implementation and its instruction-by-instruction parity are **not** proven. It would be incorrect to label that imported memcpy implementation source-executed. The next source `0x1347b4 BL 0x3cedb0` sorting call is not executed in this checkpoint. First original Ceres parameter-block lookup `0x134854 BL 0x133bd0`, residual-object creation and Ceres nonlinear optimization remain unverified.

The source-native Ceres PImpl and auxiliary-owner memory remain intact, first native 56-byte cost owner and HuberLoss remain unchanged, all original six matcher-owned pairs, 86 native observations and four original native provider cameras remain unchanged after restoring only test-borrowed stack/register context.

## Verified original-source results — 14 November 2026

The [public native original four-image run #43637770657](https://github.com/Persie0/Playground/actions/runs/43637770657) **PASSED** with SHA-verified GCam 8.8.225 APK and ARM64 ELF, previous 451/453/454/455 checkpoint regressions, and new source-original 32-byte scratch allocation. The public workflow was introduced by [Playground PR #77](https://github.com/Persie0/Playground/pull/77) and pinned source commit `4726b9957ee8a8fb61bb106cbcd65fe738ff2b10`. No private Actions ran; the original APK/ELF were deleted before the source-only diagnostic receipt.

The exact 11 original source PCs `0x13478c, 0x134790, 0x134794, 0x134798, 0x13479c, 0x1347a0, 0x1347a4, 0x1347a8, 0x1347ac, 0x1347b0, 0x1347b4` executed/reached in order. The mapped source allocator returned `0x7829dd60` for 32 bytes; the existing host-imported copy provided a byte-exact clone of the 32 original source parameter-pointer bytes, SHA256 `4ff97ba9ab66f6ec4360c0205e6942904966521c9dfa2744adbbb6d3bae8855d`. The next source sorting `BL` was reached and **stopped before execution** at `0x1347b4`.

The first static sort scan [public #43637988165](https://github.com/Persie0/Playground/actions/runs/43637988165) **failed only in the scanner**: its original caller decode window stopped at `0x134840`, before the separately pinned original `0x134854` lookup opcode; the exact original APK/ELF checks passed. Widening that bounded static decode range and updating public workflow via [PR #79](https://github.com/Persie0/Playground/pull/79) fixed the test without altering any original source opcodes. The corrected [public scan #43638136874](https://github.com/Persie0/Playground/actions/runs/43638136874) **PASSED** and confirmed:

- Source `0x1347b4 BL #0x3cedb0` leads to a native sort function beginning with `PACIASP`, a stack frame and pointer-span setup.
- The original `0x3cedec ASR X8,X9,#3` derives element count from the 8-byte pointer span; `0x3cedf0 CMP X8,#5` and `0x3cedf4 B.LS #0x3cf080` provide a short-array branch. For this four-element native scratch buffer, the next entry is expected to take this branch, but that native sort body is **not** source-executed in checkpoint456.
- The static inventory includes other, larger-array branches/calls (`0x3cf310`, `0x3cf48c`) only as original decoded opcode evidence, not as executed dependencies.
- The first actual parameter-owner lookup still lies downstream at original `0x134854 BL #0x133bd0`, unexecuted here.

Original source six-pair statuses `[0,0,0,0,2,0]`, observation counts `[25,15,16,11,0,19]` (86 total), source-owned cameras and native Ceres PImpl/216-byte auxiliary remained unchanged during the bounded caller path. All prior checkpoint455 checks still passed.

**Remaining parity boundary:** original native `0x3cf080` small-span sorting, subsequent `0x133bd0` parameter object creation, all residual registrations, original numeric Ceres solve, natural device exposure/capture and pixel-equivalent panorama output. The PhotosphereRust app has not been changed by this research checkpoint.

## Validation and next

Only public `Persie0/Playground` GitHub Actions, with exact SHA-pinned read-only private `Persie0/decompile` checkout using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Hash-check original Google Camera APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and original ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Delete proprietary original APK/ELF before source-only artifacts.

**Next:** analyze and bounded-execute actual native `0x3cedb0` pointer sorting and any dependency functions, then continue the first source `0x133bd0` parameter-block owner lookup. Do not port speculative residual-ownership logic to PhotosphereRust.
