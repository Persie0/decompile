# Checkpoint 446 — original GCam source-written loss options, no W0 patch

## Baseline

Checkpoint445 [public original ARM64 run #43308962919](https://github.com/Persie0/Playground/actions/runs/43308962919) executed 5 actual `0x128e40 BL 0x129e80` calls and native `HuberLoss(35)` constructor returns on 5 original matcher-owned status0 point pairs (86 original 28-byte point observations, pair statuses `[0,0,0,0,2,0]`). **Every bounded-caller `W0` read 64** before checkpoint445 explicitly set it to source rodata selector1. Thus the loss-caller method was native, but its input was not naturally produced by original source instructions in the same VM.

## Original source opcode provenance

The short [public Playground checkpoint446 scan #43328746969](https://github.com/Persie0/Playground/actions/runs/43328746969) passed exact APK/ELF checksums and emitted an unmodified ARM64 instruction trace (in `scan_original_loss_options_provenance.py`).

Original finalizer code uses:

- `0x11ed50 MOV W20,#1`.
- `0x11ed64..0x11ed8c`: original `ADRP`, FP loads and native stores to caller stack `SP+8` record. `0x11ed7c LDR D1,[X9,#0x9f0]` reads original ELF rodata `0x619f0` (**selector word 1**), and `0x11ed8c STR D1,[SP,#0x28]` writes it at options record `+0x20`. `0x11ed74` loads another original rodata pair `0x61b50` (**50,1**), `0x11ed88` writes these at options `+0x2c,+0x30`. `0x11ed84` stores byte1 at options `+0x34`.
- Original solver prologue `0x1287e4 STR X2,[SP,#0x4e8]` saves the incoming options pointer for the solver.
- Original point-loss caller `0x128e38 LDR X8,[SP,#0x4e8]; 0x128e3c LDR W0,[X8,#0x20]; 0x128e40 BL 0x129e80`. This confirms `W0` is loaded from the *saved original options pointer's selector offset*, not invented from an unrelated register.

The original complete finalizer and solver prologues contain unrelated calls and graph/body activity, so those complete entry-to-return methods are **not** claimed to execute here.

## New same-original-VM bounded native experiment

Opt in `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_OPTIONS446=1`. The 446 flag enables 445, 444, 443, 442, 441 and 440 sequentially on the **same four-image GCam 8.8.225 Unicorn ARM64 VM**.

1. Allocate a fresh **test-only empty stack-frame region**, aligned to the real ARM64 SP ABI. Do not write any options field bytes by the test harness.
2. Source-execute the original `0x11ed50 MOV W20,#1` instruction; then **all original ARM64 instructions `0x11ed64..0x11ed8c`** in order with the test stack SP, including actual ARM64 `ADRP`, FP rodata reads and native stack stores. Require exact unmodified PC sequence and source-original record fields at owner `SP+8`: selector `+0x20=1`, 50 iterations `+0x2c`, sensor prior `+0x30=1`, nonconvergence acceptance `+0x34=1`. Hash the original-native-built 56-byte record.
3. Use the **source-native-built options owner pointer** as a **declared test-controlled X2 solver input**, then **source-execute the real original prologue instruction `0x1287e4`**, which stores X2 to the native solver `[SP+0x4e8]`. No direct host memory write to that saved pointer and **no direct W0 patch**.
4. For each of 5 eligible native-created matcher point pairs (row counts 25,15,16,11,19), run the original camera-provider getter bodies, original point-branch dispatcher and first-row native PC setup, **including `0x128e38` and `0x128e3c`**. Assert **actual native W0=1 before the BL**, without changing it; execute original native `0x128e40 BL 0x129e80` and verify returned native `HuberLoss` object vptr `0x3fe228`, exact binary64 `delta=35.0`, return PC `0x128e44`, unchanged source matcher point rows and original pair/camera/provider bytes. Native status2 pair stays excluded. Preserve the original four FOV vector copies.
5. Restore temporary test solver-stack pointer values and retain explicit scope flags: no natural SessionImpl finalizer->optimizer entry; external X2 handoff **remains test-supplied**; no Ceres numeric cost-functor/gradient/evaluation or complete solver executed; imported double `sin` is still host substituted; the model sample array `[SP+0x4c8]` remains test supplied.

**New closure:** W0 itself is read by GCam's real `LDR W0,[X8,#0x20]` from a GCam-**source-written** stack options record, via a GCam-**source-written** saved pointer. This removes the checkpoint445 **direct W0 substitution** but **does not establish natural full-session X2 propagation** or complete original bundle-adjustment numerical parity.

## Validation

Only `Persie0/Playground` public GitHub Actions, read-only checksum-pinned private decompile checkout using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Original APK SHA `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ELF SHA `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` checked before source execution. Remove proprietary original binaries before artifacts. Fail closed if native W0 fails to reach 1 without register patch or if any pair/source row byte changes.

## Further boundary

From `0x128e44` original code moves the native loss pointer to X26 and requests a 40-byte Ceres cost-function allocation at `0x128e48..0x128e4c`. Further numerical `PointMatchResidual` construction, source-owned parameter-block wiring, and actual original Ceres Problem registration/solve have not yet been executed in the five-pair VM.


## Verified public native result — 13 November 2026

[Public Playground run #43330407859](https://github.com/Persie0/Playground/actions/runs/43330407859) **PASSED** all original source-native ARM64 execution and source-only receipt checks, including original APK and ELF hash pins, original Bionic `sin` import scan, original 4-image matcher + graph/postgraph, source-native 6-pair solver predicate, native camera/provider getter calls, original 28-byte residual point branch, native first point setup, original source-written options and five Huber loss factory returns, original FOV deep copy. The proprietary original ELF and APK were deleted before source-only receipt upload.

**Observed original instruction setup:**
- `source_original_initialization_pcs`: `0x11ed64, 0x11ed68, 0x11ed6c, 0x11ed70, 0x11ed74, 0x11ed78, 0x11ed7c, 0x11ed80, 0x11ed84, 0x11ed88, 0x11ed8c` (**all 11 exact original ARM64 source instructions in order**).
- Original `0x11ed50` set `W20=1` before those native stores.
- Native option owner fields, read from source-written object: `+0x20=1` (loss selector), `+0x2c=50` (max iterations), `+0x30=1` (sensor-prior selector), `+0x34=1` (nonconvergence acceptance).
- Original `0x1287e4` prologue instruction saved the **explicitly supplied test-owned X2 options pointer** at the source solver stack slot `SP+0x4e8`. Original `0x128e38` and `0x128e3c` then naturally loaded **W0=1** from the *original source-created* option owner.
- The five original native `0x128e40 BL 0x129e80` factory callsites returned exactly one native `HuberLoss(35)` object each with source vptr `0x3fe228`. Original per-pair W0 values `[1,1,1,1,null,1]`. **Direct `W0` test substitutions `[false,false,false,false,null,false]`**. The status2 pair remained skipped.
- Original matcher point observation counts `[25,15,16,11,0,19]` (**86 total**), line counts all zero; source records, native cameras, point bytes, FOV source and output hashes remain validated unchanged. Native getter count **15**; six-pair native source status rows `[0,0,0,0,2,0]` unchanged.

The initial [full public run #43329560116](https://github.com/Persie0/Playground/actions/runs/43329560116) reached the new source-native options assertions but failed **only** on a report checker typo that used a nonexistent top-level `checkpoint446_fourth_original_loss_caller` instead of retained `checkpoint445_fourth_original_loss_caller`. [Public Playground PR #37](https://github.com/Persie0/Playground/pull/37) corrected that exact field name; the new full public run #43330407859 passed. Both public workflows were reviewed and merged, with exact private-research checkout pins and **no private repository Actions**.

**Limit:** The X2 input linking the independently source-created finalizer options record to the independently source-executed solver prologue is still a **test-supplied inter-window pointer**. Do not claim an end-to-end original SessionImpl::Flush/BundleAdjusterGlobalFocalLength call stack. Full original Ceres Problem/cost function/optimization, accurate Android Bionic `sin`, device camera metadata, seams and panorama pixels remain unresolved.

**Next sensible checkpoint:** Bounded original `0x128e44` move of the native loss object and `0x128e48–0x128e4c` native 40-byte `PointMatchResidual` cost-object allocation; inspect source ownership/initialization and avoid falsely claiming the Ceres solver or numerical residuals were run. A separate deeper investigation can target the source natural external `X2` options pointer handoff via original `0x123020`.
