# Photosphere checkpoint457 — original Ceres four-pointer sort

## Confirmed source-original binary dispatch

Checkpoint456 [native public run #43637770657](https://github.com/Persie0/Playground/actions/runs/43637770657) executed original `0x13478c` allocation (32 bytes), source `0x1347a0` imported `memmove` call (host shim for original imported target), and stopped at `0x1347b4 BL #0x3cedb0` **before** sorting. This is a four-image original GCam 8.8.225 ARM64 test fixture with six authentic original matcher pairs and 86 original 28-byte point observations.

[Public Playground source static #43640884983](https://github.com/Persie0/Playground/actions/runs/43640884983) decoded the original `0x3cedb0` sort entry, the dispatch `0x3cf080` and `0x3cf080..0x3cf310` small-sort leaf, with checksum-pinned original APK and ELF.

**Corrected original jump-table mapping:** `0x3cf080` computes a byte lookup from original readonly table at `0x917f4`; `0x3cf088` sets target base `0x3cf098`; `0x3cf090` adds 4×the read table byte and `0x3cf094 BR X10` dispatches. The six source bytes map input counts 0..5 to `[0x3cf2f0, 0x3cf2f0, 0x3cf098, 0x3cf0b8, 0x3cf0e0, 0x3cf130]`. The correct **four-pointer** case is **`0x3cf0e0`**, while **`0x3cf130`** is the **five-pointer** helper entry. An initial test wrongly expected `0x3cf130` for four pointers and failed deliberately with the actual original table; the source assertion was corrected without modifying the original ELF. The final [public source scan #43641199084](https://github.com/Persie0/Playground/actions/runs/43641199084) passed exact native rodata mapping. This is verified original *static* evidence, not itself proof of source execution.

## Bounded source-native execution

Opt-in `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES457=1` retains checkpoints 455 and 456 as independent regressions. It starts the original `0x1347b4 BL` on the same native VM after source 454 Problem construction, 455 native registration preamble and 456 source scratch allocation and host imported copy. The 457 native probe is permitted to run only original source PCs `0x1347b4`, `0x3cedb0..0x3cedf4`, `0x3cf080..0x3cf30c`, and the original caller return `0x1347b8`. It must take the genuine four-element `0x3cf0e0` jump-table dispatch, restore stack and return through source-original epilogue; it must produce numerically unsigned-ascending sorting of the four original pointer values in the native 32-byte buffer and preserve original camera/cost/loss/PImpl/aux/observation/parameter input bytes.

The original `0x3cf310` sort helper belongs to the five-item short-array path, not the source four-item case. The test does *not* execute any Ceres parameter-block lookup or residual insertion after `0x1347b8`; those are separately unresolved dependencies.

All native execution must run exclusively in public `Persie0/Playground` Actions, with SHA-pinned read-only checkout of `Persie0/decompile` through `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. The APK/ELF must be SHA256 checked and removed before source-only artifacts. No private Actions. Source GCam APK SHA `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, source ARM64 ELF SHA `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Verified source-native result — 14 November 2026

[Public Playground native four-image run #43641538932](https://github.com/Persie0/Playground/actions/runs/43641538932) **PASSED**, with exact original Google Camera 8.8.225 APK/ELF hash verification and all earlier source 451/453/454/455/456 native regression checks. Public-only CI [Playground PR #84](https://github.com/Persie0/Playground/pull/84) checked out private research SHA `bf8af3f1d8f57b176eec2bef9015846b9d621a25` read-only. No private Actions ran, and the copyrighted original APK and extracted ELF were removed before source-only artifact upload.

The original 4-pointer sorting path generated **70 original source-PC visits**, beginning at the original `0x1347b4 BL #0x3cedb0`, taking the real `0x3cedf4` small-element dispatch, following original `0x3cf080..0x3cf094` readonly source jump table to genuine four-item `0x3cf0e0`, then executing the original conditional reorder branches, `0x3cf2f0..0x3cf30c` sort epilogue, and returning natively to original caller `0x1347b8`. The source `0x3cf130` five-item helper was **not executed**.

The original native scratch buffer became four unsigned-ascending 64-bit parameter pointers, with sorted 32-byte checksum `c54173a0bd2ff74bcab1c100387737678bfa418e51c72484ba45e11f47e71ca1`. The original 32-byte input pointer array was preserved, along with source native cost/loss, first observation, native 192-byte PImpl/216-byte auxiliary and source camera/matcher invariants. Original six pair statuses were `[0,0,0,0,2,0]`, observation counts `[25,15,16,11,0,19]` (86 total). Native stack pointer was restored, and no source parameter-block lookup or residual ownership was executed.

The original imported `memmove` remains a **declared host copy shim** from checkpoint456. Successfully source-executing the following native sort does not imply native Android Bionic `memmove` implementation parity.

## Remaining parity boundary

**Not yet proven:** original native `0x133bd0` parameter-owner lookup/construction, Ceres residual ownership/insertion, registration of all 86 observations, original numerical optimization/Jacobians, device-level exposure or final panorama pixels. Do not port speculative Ceres internals to PhotosphereRust.
