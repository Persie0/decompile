# Photo Sphere checkpoint459 — first source-original Ceres parameter-block owner

## Original evidence

The [public original ELF scan #43648805641](https://github.com/Persie0/Playground/actions/runs/43648805641) **passed** exact GCam 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and original `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. It decoded the original `0x133bd0..0x133f10` Ceres parameter-owner function and the caller `0x134840..0x134a10`; it made **no execution claim**.

Checkpoint458 [public original native run #43646690406](https://github.com/Persie0/Playground/actions/runs/43646690406) verified real original `0x134854 BL #0x133bd0` **reached, but not executed**, after source-native first Ceres Problem creation, one original cost owner, actual sort/duplicate checks, original second 32-byte temporary result buffer allocation, imported zero-fill, and original source first parameter pointer/size ABI `X0=PImpl, X1=first native camera parameter pointer, W2=4`. Six original pair statuses `[0,0,0,0,2,0]`, original point counts `[25,15,16,11,0,19]` (86 total) and four camera owners remain source-owned.

## Newly mapped original ARM64 parameter-owner path

The original function `0x133bd0` saves a 0x60-byte stack frame, verifies the parameter pointer is nonnull, loads the Ceres PImpl's `+0x38` pointer-keyed tree root, and takes the original empty-tree route through `0x133c70` and `0x133c80` when no parameter was registered. The original nonempty-tree path at `0x133c0c..0x133c34` compares keys, searches child nodes and checks compatible parameter block sizes; these branches are **not** exercised by an empty first-registration fixture.

For the first unique source camera parameter, the original implementation requests **80 bytes** via `0x133d88 MOV W0,#0x50` followed by `0x133d8c BL #0x3f19f4`. The original source instructions `0x133d90..0x133dd0` write the pointer, `W21=4` parameter dimension, parameter optimization defaults, source native parameter-vector count and initial owner/link fields into the newly allocated 80-byte object. `0x133ddc` begins the red-black tree insertion process that is outside this checkpoint.

The bounded opt-in source-native probe `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES459=1` resumes the **same original four-image VM** after checkpoint458 at the real `0x134854` source PC, executes the original `BL` and the exact empty map path, executes the source native 80-byte allocation call and all original metadata writes, and stops strictly before the `0x133ddc` tree insertion instruction. The function only observes VM state and never fabricates native Ceres PImpls, object metadata, first parameter-node bytes, or registered residual ownership. Original code flow and source pointer sizes are pinned; unexpected source instructions or different native branches fail closed.

All preexisting native PImpl, Ceres cost/loss, first 28-byte original point, source input parameter pointer words, four-camera providers and original nested matcher vectors must remain unchanged. Node layout is checked from **source-executed writes**; the original imported `malloc` implementation is served by the established host VM allocator, not original Bionic `malloc`. Original callback, model and Ceres parameter-vector writes are not injected or patched.

## Explicit limits

The source-original `0x133ddc` tree insertion and its `0x133e48` 48-byte red-black tree node allocation, parameter-node registration, return to `0x134858`, parameter-object size checks for remaining three source parameters, source residual-object creation, registration of all 86 original point observations, native Ceres nonlinear optimizer and device pixel/exposure parity are **not proven** by this stage. No PhotosphereRust implementation change is justified until native semantics are verified.

## Validation

Original source/branch scanning: [public Playground #43648805641](https://github.com/Persie0/Playground/actions/runs/43648805641).

Native probe is executed **only** via public `Persie0/Playground` GitHub Actions. The workflow reads the exact private `Persie0/decompile` source SHA using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, verifies original APK/ELF hashes, deletes proprietary binaries on success or failure before any source-only artifact, and runs the full original four-image native fixture and all previous Ceres 454–458 regression checks. No private Actions may be run.
