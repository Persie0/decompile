# Photosphere checkpoint465 — original fourth Ceres parameter (dimension one) before insertion

## Verified predecessor

[Checkpoint464](../checkpoint464/README.md) [public Playground run #43765677240](https://github.com/Persie0/Playground/actions/runs/43765677240) **PASSED** original GCam 8.8.225 ARM64 third-parameter red-black map insertion. It reached original caller `0x134858` with three original native Ceres 80-byte owners, a three-node map with black root and two red children, source-owned pointer vector capacity four, and only first two result entries written. The imported allocator/memmove/free are explicitly declared VM host services, not original Android Bionic implementations.

Original APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`

Original `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`

## New opt-in native continuation — unverified candidate

Set `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES465=1`; this automatically selects the native proof chain through checkpoint464. Earlier modes remain unchanged unless the new flag is explicitly requested.

Checkpoint465 executes from source-original caller `0x134858`, stores the third parameter result, advances to original fourth parameter pointer `solver_sp+0x4a8` with dimension **1**, enters original Ceres `0x133bd0`, traverses the three-node native red-black map, runs source overlap checks if required, requests the original **80-byte** Ceres parameter object through ARM64 `0x133d8c`, initializes the original owner metadata and stops **BEFORE** insertion at original `0x133ddc`.

The dimension-one fourth parameter lives directly before the dimension-two third parameter in the source stack (`solver_sp+0x4a8` and `solver_sp+0x4b0`). The half-open 8-byte fourth range ends exactly where the third 16-byte range starts. The native overlap helper must confirm non-overlap; its exception/throw branch must never be modeled away.

### Strict unverified assertions

The probe requires original opcode pins, permitted ARM64 PC windows, native lookup/tree comparison, original non-overlap helper, precisely one 80-byte owner malloc request, native size-one metadata, original three-node PImpl and tree nodes byte-identical, all three existing 80-byte owners unchanged, original auxiliary pointer vector unchanged, source original four pointer words, first point, cost/loss and camera providers unchanged, and result array exactly `[owner1, owner2, owner3, 0]`.

This is a **pre-insertion** stop: no fourth map node, fourth owner-vector append, residual block registration, optimizer execution, exposure calibration, or panorama output is claimed. The new fourth owner object remains out of the map. The source probe does not synthesize Ceres data or patch the source ELF.

## Validation and merge gate

Use only **public** `Persie0/Playground` Actions and a SHA-pinned read-only checkout of private `Persie0/decompile` with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Check original APK/ELF hashes, all previous native receipts, nested 465 native receipt and absence of camera/point/cost/loss mutations. Remove proprietary original APK and ELF before source-only diagnostics. Keep private PR open until public native verification succeeds.
