# Photosphere checkpoint465 — original fourth Ceres parameter (dimension one) before insertion

## Verified predecessor

[Checkpoint464](../checkpoint464/README.md) [public Playground run #43765677240](https://github.com/Persie0/Playground/actions/runs/43765677240) **PASSED** original GCam 8.8.225 ARM64 third-parameter red-black map insertion. It reached original caller `0x134858` with three original native Ceres 80-byte owners, a three-node map with black root and two red children, source-owned pointer vector capacity four, and only first two result entries written. The imported allocator/memmove/free are explicitly declared VM host services, not original Android Bionic implementations.

Original APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`

Original `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`

## Opt-in native continuation — verified

Set `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES465=1`; this automatically selects the native proof chain through checkpoint464. Earlier modes remain unchanged unless the new flag is explicitly requested.

Checkpoint465 executes from source-original caller `0x134858`, stores the third parameter result, advances to original fourth parameter pointer `solver_sp+0x4a8` with dimension **1**, enters original Ceres `0x133bd0`, traverses the three-node native red-black map, runs source overlap checks if required, requests the original **80-byte** Ceres parameter object through ARM64 `0x133d8c`, initializes the original owner metadata and stops **BEFORE** insertion at original `0x133ddc`.

The dimension-one fourth parameter lives directly before the dimension-two third parameter in the source stack (`solver_sp+0x4a8` and `solver_sp+0x4b0`). The half-open 8-byte fourth range ends exactly where the third 16-byte range starts. The native overlap helper must confirm non-overlap; its exception/throw branch must never be modeled away.

### Verified original source-native assertions

The probe requires original opcode pins, permitted ARM64 PC windows, native lookup/tree comparison, original non-overlap helper, precisely one 80-byte owner malloc request, native size-one metadata, original three-node PImpl and tree nodes byte-identical, all three existing 80-byte owners unchanged, original auxiliary pointer vector unchanged, source original four pointer words, first point, cost/loss and camera providers unchanged, and result array exactly `[owner1, owner2, owner3, 0]`.

This is a **pre-insertion** stop: no fourth map node, fourth owner-vector append, residual block registration, optimizer execution, exposure calibration, or panorama output is claimed. The new fourth owner object remains out of the map. The source probe does not synthesize Ceres data or patch the source ELF.

## Validation and merge gate

Use only **public** `Persie0/Playground` Actions and a SHA-pinned read-only checkout of private `Persie0/decompile` with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Check original APK/ELF hashes, all previous native receipts, nested 465 native receipt and absence of camera/point/cost/loss mutations. Remove proprietary original APK and ELF before source-only diagnostics. The original native public validation has passed; retain the verified original checksum and source-only artifact protections.

## Verified native execution — 15 November 2026

[Public Playground Actions run #43768303339](https://github.com/Persie0/Playground/actions/runs/43768303339) **PASSED** the original GCam 8.8.225 APK and ARM64 ELF SHA256 pins, Python syntax, full earlier 454–464 original-native regression receipts, and the newly executed fourth dimension-one source-native Ceres owner. It used private research source pinned read-only to `8d4489bd132a29c73e17b4f690df08b1cd0963d0` via public `Persie0/Playground` Actions. Original APK and ELF were removed before uploading source-only diagnostics.

The original fourth lookup visited **112 original ARM64 instruction entry points** from the caller `0x134858` to native insertion stop `0x133ddc`, including **11 original caller PCs**. Native source pointer `solver_sp+0x4a8`, dimension **1**, was forwarded to the populated three-node red-black parameter map. The original overlap-check helper executed on its adjacent successor, the third size-two owner at fixture address `0x7100f4b0`, without taking the native exception path: the fourth 8-byte range ends exactly where the third 16-byte range starts. The original Ceres allocator call requested **80 bytes** and native metadata was initialized with dimension=1 and pre-insertion tree count=3.

The source-native 80-byte fourth parameter object was allocated at fixture address `0x7829df60`, SHA256 `d6f94d6bf64c303cf78b50fa3a378ff7e1b41b94c85c3658f4496cd5d6d6a716`. These fixture pointers are not stable Android ABI constants. At the strict stop, **all three existing Ceres RB-tree nodes and three 80-byte objects were unchanged**, the PImpl tree count was still **3**, the existing three-owner native vector was unchanged, and the original result-pointer array held exactly the first **three** owner pointers. The original source four pointers, first 28-byte observation, cost, loss, camera providers and previously verified source matcher/graph state remained unchanged.

No fourth RB-tree insertion or rebalance, fourth pointer's return to its caller, Ceres residual registration, numerical optimization, exposure equalization, or panorama image output is claimed. Next checkpoint should continue at `0x133ddc` and verify original fourth red-black insertion/recolor/rotation as actually executed, native vector append (which may use the remaining capacity-four slot), and original caller return **without inventing branches**.
