# Photosphere checkpoint471 — original residual-owner parameter-array memmove and caller return

## Verified predecessor

[Checkpoint470](../checkpoint470/README.md) [public native run #43798411695](https://github.com/Persie0/Playground/actions/runs/43798411695) established the original Google Camera 8.8.225 ARM64 residual constructor's second 32-byte allocation at `0x14d268 BL 0x3f1a90`; its VM host allocator returns a 16-byte-aligned array at fixture `0x7829e000`. Native `0x14d270` writes that pointer into the source-created 32-byte Ceres residual object, and native `0x14d274` writes its parameter count. The original constructor restores its saved registers and SP, then stops **before `0x14d288 B 0x3fbca0`**. Source register arguments immediately before that branch: `X0` = newly allocated array, `X1` = original source four-pointer result vector, `X2` = 32 bytes; source imported `0x3fbca0` is the existing memmove service.

Original APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`. Original `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Source-original bounded continuation — validation candidate

Set `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES471=1`. This selects and verifies the predecessor native four-image chain including checkpoints 454–470 automatically. The new stage runs only after the complete checkpoint470 postconditions have passed; earlier modes remain at their prior stops.

`live_residual_parameter_array_memmove_return.py` resumes the *same original ARM64 VM* at **`0x14d288`**. It pins the unmodified original branch instruction `b #0x3fbca0` and permits **only the already-established VM's imported memmove substitute** at `0x3fbca0`. The probe temporarily wraps and delegates to that existing import override solely to observe its actual `(destination,source,byte_count)` ABI and its return, then restores the original override. The new probe itself performs **no memory copy, synthetic pointer insertion, arbitrary PC surgery or original ELF patch**. It verifies the original source result array has four owner pointers, the destination is not already equal, the import receives exactly 32 bytes, and the existing host copy produces a byte-identical four-pointer destination. Native return must land at original Ceres caller **`0x1348e0`**. The Ceres caller instruction at `0x1348e0` is **not executed**; this is strictly a completed *single residual owner constructor*, not full AddResidualBlock registration.

All previously registered 192-byte PImpl, four 48-byte red-black map nodes, four native 80-byte parameter owners, native 56-byte auxiliary header and four-entry pointer payload, original four-pointer source array, residual cost/loss/owner metadata, first source point, source four parameter pointers and native provider/matcher/camera snapshots must remain unchanged.

**Source metadata distinction:** At original `0x14d248 MOV W19,W4`, the first residual constructor receives `W4=0` (as already recorded in checkpoint468's native argument receipt), and source `0x14d274 STR W19,[X21,#0x18]` writes **zero** into the residual object's offset `+0x18`. That field is *not* the four-entry source parameter pointer count; the latter is established separately by the 32-byte source result array and the native `memmove` argument `X2=32`. The 471 probe checks both facts independently. The 32-byte destination array before/after SHA256 and a host-import ABI receipt are recorded.

## Validation and parity boundaries

Run only **public Persie0/Playground GitHub Actions**, checking out an exact pinned private `Persie0/decompile` source commit read-only with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify original APK and ELF hashes, the full original native predecessor receipts, 471 source branch/VM copy/return receipt and unchanged camera/provider/matcher data. Delete proprietary APK and ELF before uploading source-only diagnostics on success or failure.

The source ARM64 branch and return are original, but the imported `memmove` implementation is an explicitly substituted VM host routine, **not Android Bionic parity**. This checkpoint cannot prove the original Ceres residual has been linked into the Problem's residual block set, all 86 residuals are registered, numerical optimization runs, camera exposure levels match GCam or final panorama pixels match the device. Do not change PhotosphereRust from internal Ceres bookkeeping alone.
