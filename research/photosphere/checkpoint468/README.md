# Photosphere checkpoint468 — source-original post-four-parameter 32-byte allocator and next call

## Verified predecessor

[Checkpoint467](../checkpoint467/README.md), [public original native run #43777282610](https://github.com/Persie0/Playground/actions/runs/43777282610), passed. All four original Ceres parameter owners of dimensions `[4,4,2,1]` are source registered, native 32-byte result pointer array is completely written and the original ARM64 four-block size-comparison loop succeeded. Execution stopped *before* original Ceres AddResidualBlock `0x1348b8 BL 0x3f19f4`, where native `X0=0x20` requests **32 bytes**.

Original Google Camera 8.8.225 APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

Original ARM64 `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Opt-in original ARM64 continuation — native verified

Set `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES468=1`, which automatically enables and checks the full predecessor chain including 467. Existing modes retain their previous stops.

`live_post_four_parameters_allocator.py` resumes the *same original VM* at **`0x1348b8`** with source-established `X0=32` and original cost/parameter state. It executes the original 32-byte allocator call using the existing explicitly declared host-VM `malloc` substitute at `0x3f19f4`, verifies original return at **`0x1348bc`**, and executes original ARM64 source instructions in the bounded Ceres AddResidualBlock body up to the next **BL/BLR**. It stops **before** executing that subsequent native call, capturing its source opcode, callsite, operands and `X0..X7` argument register values without guessing the callee's purpose.

The source PImpl tree header (count four), all four native RB nodes and colors, all four 80-byte owners, native auxiliary owner-vector header and four entries, four-pointer result array, source original four input pointers, 28-byte observation, native cost/loss and original camera/provider fixtures are compared byte for byte against the pre-468 state. The new malloc return pointer must be nonnull, aligned and distinct from those objects. No source instruction, owner or registered map node is emulated, patched or fabricated.

## Validation and scope

Only public `Persie0/Playground` Actions may run, using a read-only exact private decompile commit SHA checkout and `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify original APK and ELF hashes, predecessor 454–467 receipts, the new allocator and next-call boundary receipt, and original source pair and camera invariants. Remove proprietary APK and ELF on success or failure before source-only artifact upload.

This stage does **not** prove original Android Bionic allocator parity, residual-block creation, ownership transfer, residual registration, solver execution, exposure equalization or panorama pixel parity. The next call is a *dependency frontier*, not a completed Ceres residual. Do not port internal Ceres bookkeeping into PhotosphereRust unless concrete application-level parity behavior is established.

## Public original native validation — 16 November 2026

The first [public Playground Actions run #43781499492](https://github.com/Persie0/Playground/actions/runs/43781499492) passed private source checkout, Python compilation and original GCam 8.8.225 APK/ELF SHA256 checks, but its native step failed at an over-specific assertion **inside the VM's substituted malloc import entry**. The source-original `0x1348b8 BL` correctly had `X0=32`, but the host shim was permitted to normalize registers before its own entry hook. Checking that same `X0` at the host service address had incorrectly treated the shim's internal ABI as the source ARM64 call ABI. The correction removed **only** that duplicate assertion: the source BL instruction and 32-byte request remain strictly pinned, as do the allocator return and source-owned Ceres tree/owner/result/camera invariants. No original ELF, source parameter, or solver value was patched.

The corrected [public Playground run #43782279878](https://github.com/Persie0/Playground/actions/runs/43782279878) **PASSED** all jobs, including original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, original ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, all earlier 454–467 original-native receipts, new checkpoint468 ARM64 continuation, exact Ceres object invariants, original pair/camera snapshots, source-only artifact and proprietary binary cleanup. Public Playground checked private decompile source commit `4f1bf8d419379a2203e852100c0b09033bee213d` read-only via the prescribed token fallback. No private repository Actions were run.

The checkpoint468 original-source execution entered **11 PC events**: ten source ARM64 instruction entry points and one explicitly labelled VM host malloc-import entry. It called original `0x1348b8 BL #0x3f19f4` with **32 bytes** in `X0`, returned to source `0x1348bc` with a non-null, 16-byte-aligned 32-byte allocation at fixture address `0x7829dfe0`, and executed the original instructions:

```text
0x1348bc  ldr x8, [x19, #0x70]       read source Ceres auxiliary owner
0x1348c0  add x3, sp, #0x48          point at source four-pointer result vector
0x1348c4  mov x1, x21                source original cost owner
0x1348c8  mov x2, x20                source original Huber loss
0x1348cc  mov x23, x0                retain source-created 32-byte allocation
0x1348d0  ldp x8, x9, [x8, #0x18]    read source auxiliary vector bounds
0x1348d4  sub x8, x9, x8             compute byte length
0x1348d8  lsr x4, x8, #3             compute 8-byte element count
0x1348dc  bl  #0x14d238             STOP BEFORE residual-object initializer
```

The next native callsite was therefore directly confirmed as **`0x1348dc BL 0x14d238`**, matching earlier checkpoint452 static disassembly. The new allocation's 32-byte payload SHA256 at the stop was `66687aadf862bd776c8fc18b8e9f8e20089714856ee233b3902a591d0d5f2925`; the fixture pointer and this digest are not stable Android constants. Original observed argument registers `X0..X7` before the new call were `[0x7829dfe0,0x7829db30,0x7829dae0,0x7100ef78,0x0,0x20,0x7100e710,0x7100ec21]`. The original allocator result is in `X0`; original `X1` and `X2` came from cost and loss owners; `X3` points into the original Ceres caller's result-vector region. The remaining registers are recorded values, not assumed constructor arguments.

The original PImpl, all four native 48-byte RB-tree nodes and their colors, all four 80-byte Ceres owners, auxiliary owner-vector header and source-filled four-entry vector, four-pointer result array, source input parameters, 28-byte point observation and native cost/loss were byte-for-byte unchanged. Original source camera/provider state and six-pair matcher counts `[25,15,16,11,0,19]` (86 total) passed existing regression assertions.

**Next checkpoint469:** execute and verify the original residual-object initializer at **`0x14d238`**, observing its real dependency and owner mutations. Checkpoint468 stopped before entering that call: no residual-block construction or registration, Ceres optimization, exposure equalization, or panorama pixel parity is claimed.
