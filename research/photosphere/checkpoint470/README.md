# Photosphere checkpoint470 — second native residual-constructor 32-byte allocation

## Verified predecessor

[Checkpoint469](../checkpoint469/README.md) passed via [public Playground run #43788676338](https://github.com/Persie0/Playground/actions/runs/43788676338), with original Google Camera 8.8.225 ARM64 instructions executed into the residual-owner constructor at `0x14d238`. The source wrote the original cost and Huber-loss pointers to a 32-byte residual object at `0x7829dfe0`, then stopped **before** `0x14d268 BL #0x3f1a90`, where `X0=0x20` requests another **32 bytes** for the parameter pointer array.

Original APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`. ARM64 `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Opt-in source-native continuation (candidate)

Use `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES470=1`. This implies every prior original source-native stage through 469; previous opt-in behaviors remain unchanged when 470 is not set.

`live_residual_parameter_array_allocator.py` resumes the **same original VM** at **`0x14d268 BL #0x3f1a90`** with the original requested 32-byte size in `X0`, source constructor `SP=caller_sp-0x20`, and original 32-byte residual candidate already containing the native cost and Huber-loss pointers. It executes the source original BL through the explicitly identified *host-substituted* allocator at `0x3f1a90` (not Bionic), records the source return at `0x14d26c` and the newly returned pointer. It then executes **unmodified original ARM64** constructor instructions inside the independently scanned `0x14d238..0x14d3d8` function window until the next **BL/BLR**, stopping *before* that call, or until the source function actually returns at `0x1348e0`. An unexpected indirect transfer or out-of-window PC fails closed.

The strict postcondition compares source PImpl, native four-node red-black map, four 80-byte original Ceres parameter owners, native four-pointer parameter vector, caller's four-pointer result array, source input parameter addresses, point observation, cost, Huber loss and camera-provider/matcher invariants. It also records the 32-byte residual object SHA256 before and after execution, and the new parameter-array allocation's bytes at the boundary. Python never inserts a residual pointer, synthesizes a Ceres object, or patches original code.

## Public validation and parity limits

Use **public `Persie0/Playground` Actions only**. Checkout exact-SHA private decompile source read-only with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, verify source original APK and ELF hashes, checkpoints 454–469, the native 470 receipt and matcher/camera regression. Delete proprietary original APK and ELF before uploading source-only diagnostic data on either success or failure.

This checkpoint does **not** establish original Android Bionic allocator behavior, completed residual-owner construction unless the original return executes, registered Ceres residual blocks, nonlinear solver execution, camera exposure equalization or panoramic output parity. No PhotosphereRust application change is justified by this internal Ceres allocation step alone.
