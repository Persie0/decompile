# Photosphere checkpoint467 — original fourth Ceres caller completion and next native call

## Verified native predecessor

[Checkpoint466](../checkpoint466/README.md) [public Playground run #43770926241](https://github.com/Persie0/Playground/actions/runs/43770926241) **PASSED**. The original GCam 8.8.225 ARM64 Ceres parameter registration uses the source-original owner map with **four registered 48-byte nodes** keyed by source parameter blocks of dimension **[4,4,2,1]**; the fourth node is a red child of the formerly red left child, triggering original red-parent/red-uncle recoloring without rotation. Four original 80-byte owners are in the source-created map and the 32-byte native owner vector at capacity four. The original caller at `0x134858` has not yet stored its *fourth* result pointer into the separate four-slot result array.

Original source APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

Original ARM64 `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## New opt-in source-native continuation (initial candidate)

Use `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES467=1`. This automatically enables all verified predecessor native checkpoints through 466. Older modes are unchanged unless 467 is selected.

The checkpoint467 module resumes the *same original Unicorn VM* at verified `0x134858`, and executes the original Ceres AddResidualBlock implementation `0x134720` caller loop. Source ARM64 code must write its fourth 80-byte owner pointer to the original result vector at `0x134864`, follow the original `0x134868 B.NE` loop exit (not jump back), and enter source `0x13486c`. It then continues strictly within the original AddResidualBlock function PC range until the first subsequent original **BL/BLR** instruction. The probe **stops before executing that next call**, and records the original callsite, opcode, operand and eight argument registers. No external callee, allocator, imported libc service or new Ceres residual registration is emulated as part of 467.

Source opcode pins, exact five-PC caller prefix, bounded next-call search and a source return prohibition are fail-closed. The final 32-byte result array must contain all **four** original source-created Ceres 80-byte owner pointers in order, rather than the first three. All original 192-byte PImpl, four 48-byte map nodes, four 80-byte owner objects, 56-byte auxiliary vector header and its 32-byte four-pointer payload must remain byte-identical. The original four input parameter pointer words, first 28-byte point observation, native cost/loss and camera/provider/matcher invariants also remain unchanged.

## Validation

Use only **public** `Persie0/Playground` GitHub Actions with read-only, exact SHA-pinned checkout of the private `Persie0/decompile` source. Checkout token fallback is `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify APK and ELF SHA256, native checkpoints 454–466, original source four-pointer completion and the new next-call boundary. Delete proprietary original APK and ELF on success *or* failure before uploading a source-only diagnostic.

No fourth-caller completion, next-call identity, residual-block allocation, residual registration, Ceres numerical optimization, exposure equalization, device capture or rendered panorama parity is claimed until source-native validation. Imported malloc remains a declared VM host allocator rather than original Android Bionic. No PhotosphereRust port is justified by Ceres bookkeeping alone.
