# Photo Sphere checkpoint459 — first source-original Ceres parameter-block owner

## Original evidence

The [public original ELF scan #43648805641](https://github.com/Persie0/Playground/actions/runs/43648805641) **passed** exact GCam 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and original `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. It decoded the original `0x133bd0..0x133f10` Ceres parameter-owner function and the caller `0x134840..0x134a10`; it made **no execution claim**.

Checkpoint458 [public original native run #43646690406](https://github.com/Persie0/Playground/actions/runs/43646690406) verified real original `0x134854 BL #0x133bd0` **reached, but not executed**, after source-native first Ceres Problem creation, one original cost owner, actual sort/duplicate checks, original second 32-byte temporary result buffer allocation, imported zero-fill, and original source first parameter pointer/size ABI `X0=PImpl, X1=first native camera parameter pointer, W2=4`. Six original pair statuses `[0,0,0,0,2,0]`, original point counts `[25,15,16,11,0,19]` (86 total) and four camera owners remain source-owned.

## Newly mapped original ARM64 parameter-owner path

The original function `0x133bd0` saves a 0x60-byte stack frame, verifies the parameter pointer is nonnull, loads the Ceres PImpl's `+0x38` pointer-keyed tree root, and takes the original empty-tree route through `0x133c70` and `0x133c80` when no parameter was registered. The original nonempty-tree path at `0x133c0c..0x133c34` compares keys, searches child nodes and checks compatible parameter block sizes; these branches are **not** exercised by an empty first-registration fixture.

For the first unique source camera parameter, the original implementation requests **80 bytes** via `0x133d88 MOV W0,#0x50` followed by `0x133d8c BL #0x3f19f4`. The original source instructions `0x133d90..0x133dd0` write the pointer, `W21=4` parameter dimension, parameter optimization defaults, source native parameter-vector count and initial owner/link fields into the newly allocated 80-byte object. `0x133ddc` begins the red-black tree insertion process that is outside this checkpoint.

The bounded opt-in source-native probe `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES459=1` resumes the **same original four-image VM** after checkpoint458 at the real `0x134854` source PC, executes the original `BL` and the exact empty map path, executes the source native 80-byte allocation call and all original metadata writes, and stops strictly before the `0x133ddc` tree insertion instruction. The function only observes VM state and never fabricates native Ceres PImpls, object metadata, first parameter-node bytes, or registered residual ownership. Original code flow and source pointer sizes are pinned; unexpected source instructions or different native branches fail closed.

All preexisting native PImpl, Ceres cost/loss, first 28-byte original point, source input parameter pointer words, four-camera providers and original nested matcher vectors must remain unchanged. Node layout is checked from **source-executed writes**; the original imported `malloc` implementation is served by the established host VM allocator, not original Bionic `malloc`. Original callback, model and Ceres parameter-vector writes are not injected or patched.

## Verified source-native execution — 14 November 2026

The [public original native four-image run #43649219242](https://github.com/Persie0/Playground/actions/runs/43649219242) **PASSED** both exact original APK/ELF SHA256 integrity checks and the checkpoint459 stage, after all previously established 454–458 original native regressions. The public-only workflow was introduced by [Playground PR #91](https://github.com/Persie0/Playground/pull/91) and checked out the exact read-only private research SHA `cd54e99c049c941d357e8b9a88f2a445fcacb165` using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. No private GitHub Actions ran. Proprietary original APK/ELF were removed before publishing a source-only diagnostic artifact.

**40 native original ARM64 source-PC visits** were verified: original caller `0x134854`, actual Ceres lookup `0x133bd0..0x133c00`, original empty-map branches `0x133c70..0x133c80`, actual 80-byte original malloc request `0x133d88/0x133d8c` (imported host-mapped allocator), source-native first parameter object metadata initialization `0x133d90..0x133dd0`, stopping at original `0x133ddc` **before execution of the tree insertion**. The native initial parameter size is **4**, corresponding to the first camera model's original four-dimensional parameter block.

The source-written 80-byte object was allocated at fixture address `0x7829dda0`, SHA256 `b19545eaf41dfd43a063e85b6ad15e414e25bce7ce1e6e8983f29cb3ae272a0b`. Its raw byte-level pointer, 32-bit size, zeroed flags/link fields, native parameter-vector count and initialized `0xffffffffffffffff` metadata word passed checks against the original instructions. Both the original source parameter array and temporary 32-byte zero result vector remained unchanged, as did the 192-byte Ceres PImpl, native cost/loss and original point observation. Original six-pair matcher statuses `[0,0,0,0,2,0]`, 86 source point rows and the original four provider-camera invariants also passed.

Source-original RB-tree *insertion* and any return from first parameter lookup remain unexecuted, so this check **does not establish complete parameter ownership or residual registration**, numeric solver parity, or pixel parity.

## Explicit limits

The source-original `0x133ddc` tree insertion and its `0x133e48` 48-byte red-black tree node allocation, parameter-node registration, return to `0x134858`, parameter-object size checks for remaining three source parameters, source residual-object creation, registration of all 86 original point observations, native Ceres nonlinear optimizer and device pixel/exposure parity are **not proven** by this stage. No PhotosphereRust implementation change is justified until native semantics are verified.

## Validation

Original source/branch scanning: [public Playground #43648805641](https://github.com/Persie0/Playground/actions/runs/43648805641).

Native probe is executed **only** via public `Persie0/Playground` GitHub Actions. The workflow reads the exact private `Persie0/decompile` source SHA using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, verifies original APK/ELF hashes, deletes proprietary binaries on success or failure before any source-only artifact, and runs the full original four-image native fixture and all previous Ceres 454–458 regression checks. No private Actions may be run.
