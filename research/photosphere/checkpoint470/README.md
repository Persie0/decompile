# Photosphere checkpoint470 — second native residual-constructor 32-byte allocation

## Verified predecessor

[Checkpoint469](../checkpoint469/README.md) passed via [public Playground run #43788676338](https://github.com/Persie0/Playground/actions/runs/43788676338), with original Google Camera 8.8.225 ARM64 instructions executed into the residual-owner constructor at `0x14d238`. The source wrote the original cost and Huber-loss pointers to a 32-byte residual object at `0x7829dfe0`, then stopped **before** `0x14d268 BL #0x3f1a90`, where `X0=0x20` requests another **32 bytes** for the parameter pointer array.

Original APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`. ARM64 `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Opt-in source-native continuation — source-verified

Use `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES470=1`. This implies every prior original source-native stage through 469; previous opt-in behaviors remain unchanged when 470 is not set.

`live_residual_parameter_array_allocator.py` resumes the **same original VM** at **`0x14d268 BL #0x3f1a90`** with the original requested 32-byte size in `X0`, source constructor `SP=caller_sp-0x20`, and original 32-byte residual candidate already containing the native cost and Huber-loss pointers. It executes the source original BL through the explicitly identified *host-substituted* allocator at `0x3f1a90` (not Bionic), records the source return at `0x14d26c` and the newly returned pointer. It then executes **unmodified original ARM64** constructor instructions inside the independently scanned `0x14d238..0x14d3d8` function window until the next **BL/BLR**, stopping *before* that call, or until the source function actually returns at `0x1348e0`. An unexpected indirect transfer or out-of-window PC fails closed.

The strict postcondition compares source PImpl, native four-node red-black map, four 80-byte original Ceres parameter owners, native four-pointer parameter vector, caller's four-pointer result array, source input parameter addresses, point observation, cost, Huber loss and camera-provider/matcher invariants. It also records the 32-byte residual object SHA256 before and after execution, and the new parameter-array allocation's bytes at the boundary. Python never inserts a residual pointer, synthesizes a Ceres object, or patches original code.

## Public validation and parity limits

Use **public `Persie0/Playground` Actions only**. Checkout exact-SHA private decompile source read-only with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, verify source original APK and ELF hashes, checkpoints 454–469, the native 470 receipt and matcher/camera regression. Delete proprietary original APK and ELF before uploading source-only diagnostic data on either success or failure.

This checkpoint does **not** establish original Android Bionic allocator behavior, completed residual-owner construction unless the original return executes, registered Ceres residual blocks, nonlinear solver execution, camera exposure equalization or panoramic output parity. No PhotosphereRust application change is justified by this internal Ceres allocation step alone.

## Original source-native verification — 16 November 2026

The public validation exercise required three fail-closed corrections before full success. These were **probe-boundary mismatches**, not evidence of a different input-owner result or Ceres numerical behavior:

- [Run #43796070836](https://github.com/Persie0/Playground/actions/runs/43796070836) reached original `0x14d268 BL #0x3f1a90`, then found that its allocator thunk enters the already-declared VM malloc service at **`0x3f19f4`**. The initial PC whitelist incorrectly excluded the nested host-service entry; this was corrected without patching original code.
- [Run #43796632806](https://github.com/Persie0/Playground/actions/runs/43796632806) reached the native constructor's branch into the imported copy service at **`0x3fbca0`**. This was identified against prior original GCam reverse-engineering as imported **`memmove`**, not a new source constructor's `BL`.
- [Run #43797432586](https://github.com/Persie0/Playground/actions/runs/43797432586) demonstrated that stopping inside the imported memmove entry allows a second VM code hook to alter the PC. To prevent even the possibility of substituted host memory-copy side effects at this boundary, the probe was corrected to stop at source-original **`0x14d288`, before executing its branch**. It strictly checks the source opcode `b #0x3fbca0` and preserves the unexecuted import.

The corrected [public Playground run #43798411695](https://github.com/Persie0/Playground/actions/runs/43798411695) **PASSED** all stages: exact original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, original ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, Python syntax, full original native 454–469 predecessor receipts, the source 470 allocator and copy-boundary trace, unchanged original matcher/camera/point/Ceres data, binary cleanup and source-only diagnostic artifact upload. Source was checked out read-only at private decompile SHA **`ceadb5bcf1b453f252baf8df5509972ec5c03327`** under **public** `Persie0/Playground` Actions, with the configured token fallback; no private Actions were run.

The new source-native continuation contains **11 instruction entry events**: nine actual original ARM64 instruction entry points plus two explicitly labeled VM allocator service addresses. The original path is:

```text
0x14d268  bl   #0x3f1a90                 original requested 32 bytes
0x3f1a90  (imported allocator thunk)     original BL, VM host-substituted
0x3f19f4  (VM allocator service)         imported host service, not Bionic
0x14d26c  ldp  x1, x8, [x20]           original result-vector begin/end
0x14d270  str  x0, [x21, #0x10]        save new parameter-array pointer
0x14d274  str  w19, [x21, #0x18]       save constructor metadata
0x14d278  subs x2, x8, x1             byte length of result array
0x14d27c  b.eq #0x14d28c               nonempty source path falls through
0x14d280  ldp  x20, x19, [sp, #0x10]   restore caller registers
0x14d284  ldp  x30, x21, [sp], #0x20   restore return and stack frame
0x14d288  b    #0x3fbca0               STOP BEFORE branch to imported memmove
```

The newly allocated 32-byte parameter pointer array resides at fixture address **`0x7829e000`**. Its SHA256 before the copy is `66687aadf862bd776c8fc18b8e9f8e20089714856ee233b3902a591d0d5f2925`. The 32-byte native residual candidate remains at `0x7829dfe0`: original source writes changed its SHA256 from `6e51e0f0d72b2f629dd03f4c0dc50bece16f11beadda15288e9f8bb6fe478e9b` to `9a58341725c050d9bd5b4d9d997d686115e0d8ec0807c7aaa488cb38eeafc125`. Those addresses and digests are fixture-specific, not Android ABI constants.

At the source branch, observed **`X0=0x7829e000`** is the destination allocation, **`X1=0x7829dd80`** is the source-original four-owner result pointer-array begin, and **`X2=0x20`** is the 32-byte copy length. The actual native branch is **`b #0x3fbca0`**, following restoration of saved registers and the caller stack. This is consistent with a constructor **tail-call into memmove**, but the imported copy and subsequent return are **not executed or verified** by checkpoint470. In particular, do not claim the new destination array has been populated merely because the copy arguments are valid.

The source 192-byte Problem PImpl, all four 48-byte red-black map nodes and colors, all four registered 80-byte Ceres parameter owners, native four-owner vector, original four-pointer result array, parameter input pointer bytes, original 28-byte observation, original cost/HUBER loss and camera/provider/matcher fixtures passed unchanged checks.

**Next checkpoint471:** execute the source-original branch at `0x14d288`, admit only the original imported `memmove` host substitute with precisely observed destination/source/length arguments, verify it copies all four original Ceres pointers and returns to original caller `0x1348e0`; then identify the first following native residual registration mutation. This remains independent of Ceres solve, automatic exposure harmonization and panorama output parity.
