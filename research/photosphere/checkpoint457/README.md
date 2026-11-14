# Photosphere checkpoint457 — original Ceres four-pointer sort

## Confirmed source-original binary dispatch

Checkpoint456 [native public run #43637770657](https://github.com/Persie0/Playground/actions/runs/43637770657) executed original `0x13478c` allocation (32 bytes), source `0x1347a0` imported `memmove` call (host shim for original imported target), and stopped at `0x1347b4 BL #0x3cedb0` **before** sorting. This is a four-image original GCam 8.8.225 ARM64 test fixture with six authentic original matcher pairs and 86 original 28-byte point observations.

[Public Playground source static #43640884983](https://github.com/Persie0/Playground/actions/runs/43640884983) decoded the original `0x3cedb0` sort entry, the dispatch `0x3cf080` and `0x3cf080..0x3cf310` small-sort leaf, with checksum-pinned original APK and ELF.

**Corrected original jump-table mapping:** `0x3cf080` computes a byte lookup from original readonly table at `0x917f4`; `0x3cf088` sets target base `0x3cf098`; `0x3cf090` adds 4×the read table byte and `0x3cf094 BR X10` dispatches. The six source bytes map input counts 0..5 to `[0x3cf2f0, 0x3cf2f0, 0x3cf098, 0x3cf0b8, 0x3cf0e0, 0x3cf130]`. The correct **four-pointer** case is **`0x3cf0e0`**, while **`0x3cf130`** is the **five-pointer** helper entry. An initial test wrongly expected `0x3cf130` for four pointers and failed deliberately with the actual original table; the source assertion was corrected without modifying the original ELF. The final [public source scan #43641199084](https://github.com/Persie0/Playground/actions/runs/43641199084) passed exact native rodata mapping. This is verified original *static* evidence, not itself proof of source execution.

## Bounded source-native execution

Opt-in `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES457=1` retains checkpoints 455 and 456 as independent regressions. It starts the original `0x1347b4 BL` on the same native VM after source 454 Problem construction, 455 native registration preamble and 456 source scratch allocation and host imported copy. The 457 native probe is permitted to run only original source PCs `0x1347b4`, `0x3cedb0..0x3cedf4`, `0x3cf080..0x3cf30c`, and the original caller return `0x1347b8`. It must take the genuine four-element `0x3cf0e0` jump-table dispatch, restore stack and return through source-original epilogue; it must produce numerically unsigned-ascending sorting of the four original pointer values in the native 32-byte buffer and preserve original camera/cost/loss/PImpl/aux/observation/parameter input bytes.

The original `0x3cf310` sort helper belongs to the five-item short-array path, not the source four-item case. The test does *not* execute any Ceres parameter-block lookup or residual insertion after `0x1347b8`; those are separately unresolved dependencies.

All native execution must run exclusively in public `Persie0/Playground` Actions, with SHA-pinned read-only checkout of `Persie0/decompile` through `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. The APK/ELF must be SHA256 checked and removed before source-only artifacts. No private Actions. Source GCam APK SHA `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, source ARM64 ELF SHA `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Remaining parity boundary

**Not yet proven:** original native `0x133bd0` parameter-owner lookup/construction, Ceres residual ownership/insertion, registration of all 86 observations, original numerical optimization/Jacobians, device-level exposure or final panorama pixels. Do not port speculative Ceres internals to PhotosphereRust.
