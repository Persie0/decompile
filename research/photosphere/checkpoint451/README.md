# Photo Sphere checkpoint 451 — original point-cost wrapper and Ceres callsite handoff

## Prior original-source native evidence

[Public Playground 450 run #43363445485](https://github.com/Persie0/Playground/actions/runs/43363445485) verified five authentic source matcher-owned pair point-cost objects: original native 40-byte data per first observation, original native HuberLoss(35), original native 56-byte cost owner, then native vtable `0x3fe0b8`, original 16-byte allocation containing **four int32 Ceres parameter-block sizes [4,4,2,1]**, residual dimension **2**, nonempty source six-pair branch, 86 original matcher-owned 28-byte points, unchanged camera/provider/FOV. The sixth pair status2 was skipped. The original `sin` import remains a host substitute, the source sample-table base is test-supplied, and the source options input-X2/solver prologue and source X24/X25 preloop entry remain controlled ABI joins.

## Original native next-step disassembly

The [public Playground checkpoint451 opcode scan #43364768675](https://github.com/Persie0/Playground/actions/runs/43364768675) passed checksum-pinned GCam ELF/APK source verification and identified the unmodified original ARM64 branching from `0x128eb8` to `0x128db4` and the next cost loop:

```text
0x128eac  ldr  x0,[x28,#8]           bare-owner pointer still null
0x128eb8  cbz  x0,#0x128db4        source native direct branch
0x128ebc  str  x0,[x28,#0x10]      NOT entered when null
0x128ec0  bl   #0x3f1a98          NOT entered when null
0x128ec4  b    #0x128db4          NOT entered when null

0x128db4  add  x8,x29,#0x10        16-byte parameter-block-size buffer end
0x128db8  adrp x9,#0x3fe000
0x128dbc  add  x9,x9,#0x60         new native cost wrapper vtable 0x3fe060
0x128dc0  add  x0,sp,#0x4a0        original Ceres/problem-related object on stack
0x128dc4  add  x3,sp,#0x2b0       pointer-array argument
0x128dc8  mov  x1,x28              source-native 56-byte cost owner
0x128dcc  stp  x8,x8,[x28,#0x10]  parameter-size array end/cap = X29+16
0x128dd0  mov  w8,#1
0x128dd4  mov  x2,x26              original native HuberLoss(35)
0x128dd8  mov  w4,#4               four parameter blocks
0x128ddc  stp  x9,x29,[x28]      final wrapper vtable 0x3fe060 and size buffer
0x128de0  add  x24,x24,#1         first point row processed
0x128de4  str  w8,[x28,#0x30]    native owner flag = 1
0x128de8  add  x8,sp,#0x4b0
0x128dec  str  x27,[x28,#0x28]   original 40-byte matcher cost data pointer
0x128df0  str  x23,[sp,#0x2b0]  first source-native camera parameter pointer
0x128df4  str  x8,[sp,#0x2c0]
0x128df8  add  x8,sp,#0x4a8
0x128dfc  str  x22,[sp,#0x2b8]  second source-native camera parameter pointer
0x128e00  str  x8,[sp,#0x2c8]
0x128e04  bl   #0x133ba0        STOP before actual call
```

The source code at `0x128e04` **looks like** a Ceres residual-add/registration call, but it is NOT executed by this checkpoint. The exact callee semantics, source natural stack object `SP+0x4a0` construction and end-to-end register provenance must be verified separately. No numerical residuals, derivatives/Jacobians, Ceres optimization, device camera or panorama pixels executed.

## New bounded same-VM test

Opt-in `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_ROW451=1` automatically enables previous original source-native stages 450, 448, 447, 446, 445, 444, 443, 442, 441, 440 and matcher/postgraph/FOV.

After original native source writes all five `HuberLoss(35)`, 40-byte cost payload, 56-byte owner, native vtable, residual-dimension and parameter-block-size records, the original CPU register state is paused at `0x128eb8`. For each of the five eligible original six matcher pairs:

1. Assert `X0=0` was naturally loaded from original owner `+8` null field, without editing `X0`; execute original `CBZ` and prove it **takes** the branch to `0x128db4`. Native branch-to-cleanup `0x128ebc..0x128ec4` must not execute.
2. Execute all original source `0x128db4..0x128e00` instructions **on the actual previous native VM state**. Stop before executing `0x128e04 BL 0x133ba0`; verify exact source PC sequence, no callee entry, no source row mutation.
3. Validate the native 56-byte owner's final pointer fields `+0=0x3fe060` native wrapper vptr, `+8=X29` four-int32 size buffer, `+16/+24=X29+16`, residual dimension `+32=2`, original first-point 40-byte cost data pointer `+40=X27`, owner word `+48=1`. Preserve actual native HuberLoss pointer `X26`, original source observation record and all 86 point-row bytes.
4. Validate the four source-native call ABI arguments just before `BL`: `X0=SP+0x4a0`, `X1=point owner`, `X2=original Huber loss`, `X3=SP+0x2b0`, `W4=4`; four native parameter pointer words at `SP+0x2b0, +0x2b8, +0x2c0, +0x2c8` are the actual source camera sample pointers `X23/X22` and `SP+0x4b0/0x4a8`.
5. The source status2 pair is skipped; original camera/provider, pair buffers, all 86 28-byte point observation vector bytes and FOV source/native copies remain unchanged. Do not run full native `Problem::AddResidualBlock` / `0x133ba0`, numeric Ceres solver, or original all-86 observation loop.

**Scope and remaining explicit joins:** Source GCam ARM64 code has run the row branch and the wrapper argument construction; this does NOT prove natural whole-session optimizer execution or registration, because the source original options X2 handoff, sample-table ABI and source preloop X24/X25 are test-supplied; imported `sin` remains host substituted and source malloc uses a mapped allocator.

## Validation

Run Actions **only on public `Persie0/Playground`**, checkout exact private `Persie0/decompile` SHA in read-only mode with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, verify original GCam 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Delete original copyrighted binary files before source-only receipt upload. No private Actions.

## Next

Trace native `0x133ba0` entry ABI and source `SP+0x4a0` object construction to determine exact `Ceres::Problem` call semantics. Then test bounded residual registration where safe. A separate future stage must execute all 86 point residuals and real native numerical derivatives/optimization before any claim of GCam Photo Sphere 1:1 output parity.


## Verified native result — 13 November 2026

[Public Playground run #43365471165](https://github.com/Persie0/Playground/actions/runs/43365471165) **PASSED** the original APK and native ELF SHA256 verification, original imported `sin` symbol ABI scan, same four-image 550-trial original ARM64 matcher/graph/postgraph, six genuine source-owned pair records, five native camera getter paths (15 calls), source-native loss-selector options and five original HuberLoss(35) objects, five original cost-data/owner/vtable/parameter-block-size records, the new source-native row-branch/wrapper instructions and four original FOV-copy helpers. Original proprietary APK and ELF were deleted before source-only diagnostic artifact upload; **no private GitHub Actions ran**.

Original source native six-pair results:

| Pair | Status | 28-byte source observations | Original CBZ, wrapper and `0x128e04` handoff |
| --- | ---: | ---: | --- |
| `0→1` | 0 | 25 | Passed |
| `0→2` | 0 | 15 | Passed |
| `1→2` | 0 | 16 | Passed |
| `0→3` | 0 | 11 | Passed |
| `1→3` | 2 | 0 | Excluded by original status gate |
| `2→3` | 0 | 19 | Passed |

The native source PC trace for each of the five eligible pairs was **`0x128eb8` → `0x128db4` → every original instruction in 4-byte steps through `0x128e00` → stop at `0x128e04`**. No original `0x128ebc` cleanup code was entered and no `0x133ba0` callee was executed.

Each original cost owner retained original native `X29` parameter-size buffer with four int32 values **[4,4,2,1]**, original HuberLoss(35) `X26`, original first-point 40-byte data `X27`; its final native wrapper `+0` vtable was **`0x3fe060`**, `+8` size vector begin, `+16/+24` vector end/cap, `+32` residual dimension **2**, `+40` first point cost-data pointer and `+48` flag **1**. Native source call argument registers before executing the pending BL were `X0=SP+0x4a0`, `X1=cost-owner`, `X2=HuberLoss pointer`, `X3=SP+0x2b0`, `W4=4`. Original native instructions populated the four pointer-array entries with source camera model sample pointers and the two stack-local model parameter locations. Original 86 matcher 28-byte observations, all six pair statuses, original four provider camera children, 15 native getter calls and FOV-copy output remained validated unchanged.

The public summary marker reported `source_native_point_row_451_verified=true`, `source_native_point_row_451_count=5`, `source_native_point_row_451_cost_vtable=0x3fe060`, `source_native_point_row_451_params=[4,4,2,1]`, `source_native_point_row_451_stop_pc=0x128e04`, `source_native_point_row_451_ceres_not_executed=true`.

**Still unverified:** original `0x133ba0` implementation and exact Ceres registration semantics, natural original `SP+0x4a0` Problem construction, actual Ceres residual evaluation and Jacobians, all 86 point-residual registrations, complete optimization, natural full-session camera initialization or Android Bionic libm and final panorama pixels. No PhotosphereRust production change is justified by this first-row-only bounded test alone.
