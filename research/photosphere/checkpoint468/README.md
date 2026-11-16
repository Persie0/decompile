# Photosphere checkpoint468 — source-original post-four-parameter 32-byte allocator and next call

## Verified predecessor

[Checkpoint467](../checkpoint467/README.md), [public original native run #43777282610](https://github.com/Persie0/Playground/actions/runs/43777282610), passed. All four original Ceres parameter owners of dimensions `[4,4,2,1]` are source registered, native 32-byte result pointer array is completely written and the original ARM64 four-block size-comparison loop succeeded. Execution stopped *before* original Ceres AddResidualBlock `0x1348b8 BL 0x3f19f4`, where native `X0=0x20` requests **32 bytes**.

Original Google Camera 8.8.225 APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

Original ARM64 `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Opt-in original ARM64 continuation — native verification pending

Set `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES468=1`, which automatically enables and checks the full predecessor chain including 467. Existing modes retain their previous stops.

`live_post_four_parameters_allocator.py` resumes the *same original VM* at **`0x1348b8`** with source-established `X0=32` and original cost/parameter state. It executes the original 32-byte allocator call using the existing explicitly declared host-VM `malloc` substitute at `0x3f19f4`, verifies original return at **`0x1348bc`**, and executes original ARM64 source instructions in the bounded Ceres AddResidualBlock body up to the next **BL/BLR**. It stops **before** executing that subsequent native call, capturing its source opcode, callsite, operands and `X0..X7` argument register values without guessing the callee's purpose.

The source PImpl tree header (count four), all four native RB nodes and colors, all four 80-byte owners, native auxiliary owner-vector header and four entries, four-pointer result array, source original four input pointers, 28-byte observation, native cost/loss and original camera/provider fixtures are compared byte for byte against the pre-468 state. The new malloc return pointer must be nonnull, aligned and distinct from those objects. No source instruction, owner or registered map node is emulated, patched or fabricated.

## Validation and scope

Only public `Persie0/Playground` Actions may run, using a read-only exact private decompile commit SHA checkout and `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify original APK and ELF hashes, predecessor 454–467 receipts, the new allocator and next-call boundary receipt, and original source pair and camera invariants. Remove proprietary APK and ELF on success or failure before source-only artifact upload.

This stage does **not** prove original Android Bionic allocator parity, residual-block creation, ownership transfer, residual registration, solver execution, exposure equalization or panorama pixel parity. The next call is a *dependency frontier*, not a completed Ceres residual. Do not port internal Ceres bookkeeping into PhotosphereRust unless concrete application-level parity behavior is established.
