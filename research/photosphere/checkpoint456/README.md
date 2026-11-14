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

## Validation and next

Only public `Persie0/Playground` GitHub Actions, with exact SHA-pinned read-only private `Persie0/decompile` checkout using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Hash-check original Google Camera APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and original ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Delete proprietary original APK/ELF before source-only artifacts.

**Next:** analyze and bounded-execute actual native `0x3cedb0` pointer sorting and any dependency functions, then continue the first source `0x133bd0` parameter-block owner lookup. Do not port speculative residual-ownership logic to PhotosphereRust.
