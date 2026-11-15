# Photosphere checkpoint463 — original dimension-two Ceres parameter lookup

## Verified upstream boundary

[Checkpoint462 original-native run #43661121871](https://github.com/Persie0/Playground/actions/runs/43661121871) passed 93 native source instruction visits, registering two original dimension-four Ceres parameter blocks in a genuine two-node native red-black parameter tree. The first black node has a red right child, native owner vector has two original 80-byte parameter object pointers (16 bytes total), and the source-native Ceres caller is stopped at `0x134858`. Previous original four-image matcher fixture has six pair return statuses `[0,0,0,0,2,0]` and 86 source matcher points `[25,15,16,11,0,19]`.

The original GCam 8.8.225 APK SHA256 is `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, and the original ARM64 `liblightcycle.so` SHA256 is `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## New original source execution

Run the same four-image VM with `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES463=1`; this automatically requests the original checkpoint454–462 proof stages.

Checkpoint463 runs source-original ARM64 caller `0x134858..0x134868` to store the second dimension-four Ceres parameter object pointer at native result array index one; source `0x134840..0x134854` then forwards the **third source parameter pointer** (verified stack-backed `solver_sp+0x4b0`) and native dimension **2** into the real Ceres `0x133bd0` parameter owner function. The lookup traverses the existing source-owned two-node red-black tree, compares native parameter keys against source original inputs, and executes original overlap-check helper `0x134004` if required; any original overlap exception or unrecognized helper fails closed. The source then requests an 80-byte parameter-object allocation using original `0x133d88/0x133d8c` ARM64 and runs the source native metadata initialization `0x133d90..0x133dd0`, including dimension=2 and existing owner count=2.

The strict boundary is original **`0x133ddc` BEFORE third source parameter insertion**. No red-black rotation or registration of the third object is claimed at this checkpoint. It verifies source third object's entire native 80-byte shape, original first and second tree nodes unchanged, PImpl tree count still two, both original registered 80-byte owners unchanged, original two-pointer auxiliary native parameter vector unchanged, original result array now contains exactly the first and second owner pointers, and unchanged original input four pointers, original 28-byte point, cost and loss.

Exact original ARM64 opcode pins and a bounded original PC whitelist prevent accidental execution of unverified branches or helpers. No source ELF instructions, original parameter bytes, tree state, Ceres metadata or camera source are synthesized by the Python probe.

## Limitations

Imported `malloc` still uses the existing explicit host VM allocator service, which is not Android Bionic semantics. Original third parameter tree insertion (potential source red-black rotation), fourth dimension-one parameter owner, original residual block registration, numerical solver, exposure calibration and Android panorama output remain **unverified**. This stage provides **no** PhotosphereRust port change.

## Validation process

All original private-source execution must run solely through public `Persie0/Playground` GitHub Actions with read-only SHA-pinned `Persie0/decompile` checkout via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify exact original APK/ELF SHA256 and all earlier original-native matcher/Ceres receipts. Delete original APK/ELF before uploading source-only diagnostics. Merge research only after public native run passes.
