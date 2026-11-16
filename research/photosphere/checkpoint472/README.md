# Photosphere checkpoint472 — source-original Ceres AddResidualBlock caller after first residual constructor

## Verified predecessor

[Checkpoint471](../checkpoint471/README.md) [public native run #43882533539](https://github.com/Persie0/Playground/actions/runs/43882533539) passed. Its original GCam 8.8.225 ARM64 constructor executed the source `0x14d288 B 0x3fbca0`, the **existing explicitly host-substituted VM imported memmove** copied 32 bytes representing all four registered Ceres owner pointers, and original execution returned at source **`0x1348e0`** with unchanged original 192-byte Problem PImpl, registered parameter tree and original point/camera/provider state. The return was a *single residual-owner constructor*, not Ceres residual registration.

Original GCam APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

Original ARM64 `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Bounded original ARM64 caller continuation — native validation candidate

Set `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES472=1` to enable the complete previous source-native chain through checkpoint471 and append this opt-in caller continuation. All other modes retain their earlier source stops.

`live_residual_registration_caller_frontier.py` resumes the **same original VM at `0x1348e0`** with the true source caller stack and source-constructed first residual. It follows **only original ARM64 ELF instructions** inside source Ceres AddResidualBlock body range `0x1348e0..0x134d00` and stops **before the first subsequent `BL/BLR`, `RET`, or `BR`**. The probe captures the original next instruction, registers `X0..X7`, PC/opcode trace, and selected residual-vector append instructions (if they actually execute).

Earlier static checkpoint452 locates original residual-vector operations near `0x134930`, `0x134940` and `0x134944`. The new probe uses original source opcode checks when those instructions are entered. It never synthesizes an append or calls Ceres registration on behalf of the original code; if the next dependency occurs before these stores, the receipt must say the append is **not yet verified**. All source original four parameter owner objects (80 bytes each), 48-byte RB-tree nodes, existing auxiliary four-owner vector, original four-source-pointer input, 32-byte original result array, new residual owner's copied parameter array, source cost/loss and 28-byte point observation must remain unchanged. The probe preserves the registered source PImpl region `+0x30..+0xbf`, permitting only observed changes inside the source Ceres residual vector header region `+0x00..+0x2f`; all mutations in that range are reported by exact byte offsets and hashes rather than described as registration prematurely.

## Public-only verification and limits

Use **only public `Persie0/Playground` GitHub Actions** with exact-SHA read-only `Persie0/decompile` checkout via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Recheck original APK/ELF hashes, all existing native checkpoints 454–471, this 472 source-native caller receipt, and unchanged original camera/matcher/point state. Delete original proprietary APK and ELF before uploading source-only diagnostics even on failure.

This experiment does **not** prove full Ceres residual registration, all 86 residuals, source cost/Jacobian evaluation, nonlinear solver parity, exposure equalization or panorama pixel parity unless those native stages are actually reached and tested. No PhotosphereRust behavior should be copied from this internal bookkeeping stage without an observable app-level parity requirement.
