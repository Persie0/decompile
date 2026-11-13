# Photo Sphere checkpoint 448 — source-native Ceres point cost owner constructor

## Verified source inputs

[Public Playground checkpoint447 original-native run #43333587250](https://github.com/Persie0/Playground/actions/runs/43333587250) passed on original GCam 8.8.225 ARM64 with SHA-pinned original APK/ELF, a four-image native matcher source fixture, original native statuses `[0,0,0,0,2,0]`, five accepted pair point-row counts `[25,15,16,11,19]` totaling 86 source-owned 28-byte rows, 15 source native camera getters, native original source-built options loading `W0=1` without patching that register, five HuberLoss(35) native factory calls, five original 40-byte point-data allocations and exact original first-row float32-to-float64 widening. Original finalizer four-vector FOV copy and source pair/camera/point contents remained unchanged. Complete production Ceres numerical solve was NOT executed.

## Source-original 56-byte owner constructor

The original [public Playground checkpoint448 disassembly run #43359196080](https://github.com/Persie0/Playground/actions/runs/43359196080) confirmed the original unmodified ARM64 instructions:

```text
0x128e80  mov  w0,#0x38          56-byte native allocation request
0x128e84  bl   #0x3f19f4        original native mapped allocator
0x128e88  mov  x28,x0           preserve original owner pointer
0x128e8c  bl   #0x12e2fc        original point cost owner constructor
0x12e2fc  adrp x8,#0x3fe000
0x12e300  add  x8,x8,#0x1d0
0x12e304  stp  xzr,xzr,[x0,#0x10]
0x12e308  str  wzr,[x0,#0x20]
0x12e30c  add  x8,x8,#0x10
0x12e310  stp  x8,xzr,[x0]
0x12e314  ret
0x128e90  ldr  x8,[sp,#0x40]   STOP here, before any registration
```

The original source constructor sets vptr `0x3fe1e0`, null `+8`, null `+16`, null `+24`, and 32-bit zero at `+32`. Thus the first 36 owner bytes are `struct.pack('<Q',0x3fe1e0)+28 zero bytes`. It is a **bare object constructor**, not the constructor's later population, attachment of the original 40-byte PointMatchResidual cost data, or Ceres Problem registration.

## New bounded original CPU-state continuation

Enable `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_OWNER448=1`. This implies all earlier original source-native checkpoints through 447 on the same persistent four-image native VM.

After every original first-point 40-byte data payload has been built and the original CPU state is at `0x128e80` for the five source-owning status0 pairs, continue the actual original ARM64 allocation and call instruction at `0x128e84/0x128e8c` through the original constructor `0x12e2fc..0x12e314`. Stop **before** executing the original instruction at `0x128e90`. Assert one 56-byte original mapped allocation and one true original constructor per accepted pair, original X28 equal to allocator return X0, source-native object first 36 bytes equal exact expected vptr/null fields, original X26 HuberLoss pointer intact, original X27 40-byte point data unchanged, first original pair-owned 28-byte matcher row and complete source vector SHA unchanged. The status2 pair must never reach this constructor.

**Provenance limits:** The fixture has a declared source inter-window model sample-table input and a test-supplied X2 pointer handoff between otherwise source-original native options init/solver prologue. Imported `sin` is explicitly host-substituted, and the original malloc route is emulated. The 56-byte owner's initial fields do not prove wiring to Ceres `Problem`, numerical point residual evaluation, solver output, image calibration/seam or panorama pixel parity.

Use **only public** `Persie0/Playground` GitHub Actions with exact-SHA read-only checkout of private `Persie0/decompile` via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify source APK/ELF SHA256 and remove original binaries before uploading source-only JSON. No private repo Actions.

## Next original frontier

After `0x128e90`, the original code loads a stack pointer `[sp,#0x40]` to the owner vptr field at `0x128e98`, sets residual dimension `2` at `0x128ea0`, and allocates another 16-byte parameter-block owner at `0x128ea4`. This next stage needs careful native stack ownership, loss pointer lifetime, parameter-block wiring, and destructor/copy model before entering Ceres `Problem` or claiming numeric residuals.


## Source-original validation result — 13 November 2026

[Public Playground native run #43359764211](https://github.com/Persie0/Playground/actions/runs/43359764211) **PASSED** the exact original GCam APK/ELF hashes, original 4-image matcher/graph/postgraph/native solver status handling and residual row ownership, original options/HUBER, 5 original point-data records, 5 original 56-byte point-cost owner constructors, four original FOV deep-copy helper calls, 15 original native camera getter calls and native source-byte integrity. The original APK and ELF were deleted before source-only receipts were uploaded.

| Source-owned matcher pair | Native pair status | Original 28-byte point rows | Native 56-byte original cost owner |
| --- | ---: | ---: | --- |
| `0→1` | 0 | 25 | source-native ctor executed; vptr `0x3fe1e0` |
| `0→2` | 0 | 15 | source-native ctor executed; vptr `0x3fe1e0` |
| `1→2` | 0 | 16 | source-native ctor executed; vptr `0x3fe1e0` |
| `0→3` | 0 | 11 | source-native ctor executed; vptr `0x3fe1e0` |
| `1→3` | 2 | 0 | solver status gate skipped before native owner |
| `2→3` | 0 | 19 | source-native ctor executed; vptr `0x3fe1e0` |

All five 56-byte allocations returned addresses held by original `X28`; original constructor `0x12e2fc..0x12e314` executed **seven original native ARM64 instructions**, returning to the actual original caller at `0x128e90`. At the stopped boundary the original 36-byte initialized prefix equals `struct.pack('<Q',0x3fe1e0) + bytes(28)`; native `X26` still contains the corresponding HuberLoss(35) pointer and `X27` still owns the original 40-byte point cost-data buffer, each point cost-data byte unchanged. No original matcher pair/28-byte point observation mutations occurred.

The public native receipt confirmed `source_native_cost_owner_448_verified=true`, `source_native_cost_owner_448_count=5`, `source_native_cost_owner_448_size_bytes=56`, `source_native_cost_owner_448_original_constructor=0x12e2fc`, `source_native_cost_owner_448_native_stop=0x128e90` and `source_native_cost_owner_448_ceres_registration_not_executed=true`. The status2 pair was excluded. One imported `sin` remains host-substituted and the source solver options X2 input and model sample pointer remain test-controlled inter-window joins.

**No numerical `PointMatchResidual`, Jacobians, Ceres Problem registration/optimization or device pixels were executed or verified**. The checkpoint447 per-stage receipt `source_native_point_cost_447_next_ceres_unexecuted` records where checkpoint447 stopped before checkpoint448 continued; it is not evidence that the 56-byte owner allocation remains unexecuted in this checkpoint.
