# Photo Sphere checkpoint 445 — original five-pair point-loss factory call

## Proven source fixture

Checkpoint444 [public Playground #43287924310](https://github.com/Persie0/Playground/actions/runs/43287924310) passed the original source ARM64 four-image matcher graph/postgraph/camera/provider/solver-cursor path through the first point setup PC `0x128e40` for **five authentic status-zero pairs**. Their original `pair+0x50` 28-byte row counts are `[25,15,16,11,0,19]` (86 rows total), all six original 36-byte line vectors are empty, and the status-two pair 1→3 is skipped. The five executions ended with native `X28` pointing to the correct matcher-owned first 28-byte row and `X24=X25=0`, with all original rows, camera records, and four FOV output vectors unchanged.

Original [checkpoint20](../../../docs/photosphere/google-camera-photosphere-checkpoint-20-global-focal-loss-selection.md) traced the `BundleAdjusterGlobalFocalLength` source options record, including its actual **original ELF rodata `0x619f0` word equal to 1**, which the real source finalizer copies to the options `+0x20` field. Original `0x128e40` is `BL 0x129e80`, the native loss factory. Original checkpoint382 proved that an **independent test-supplied selector=1** sent directly into `0x129e80` creates an original native **Ceres HuberLoss(35)**; original checkpoint385 separately source-executed its native `Evaluate` method for supplied squared residuals. Neither previously proved a real caller `0x128e40` BL on these five matcher-owned paths.

## New same-VM experiment

`PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_LOSS445=1` opt-in cascades checkpoint444, 443, 442, 441 and 440 native probes and then extends each real first-point caller PC:

1. Verify the actual GCam ELF opcode at `0x128e40` disassembles **`bl #0x129e80`**. Verify the source-original `uint32` rodata word at `0x619f0` is **1**. Neither is hardcoded into source emulation memory.
2. At the **exact CPU state** immediately after original `0x128e3c` native instructions, before `0x128e40`, record the **unmodified native `W0` selector**.
3. Because the bounded per-pair inner-solver ABI join does **not** execute the original solver options-record initialization, **if** the recorded original `W0` differs from the actual original ELF options selector 1, explicitly write this **source-rodata-backed 1** into `W0` as a **test-only ABI join**. Log the original unmodified value and a per-pair `source_original_selector_abi_join_test_controlled` boolean; this is not claimed to be a natural source solver options path.
4. Run **the real original ARM64 `BL` instruction at `0x128e40`**, not an independent direct `vm.call(0x129e80,1)`, and source-execute its real factory body. Hook that the original factory entry `0x129e80` is visited once and that the original C++ return occurs at `0x128e44` for each of the five source-owned status0 point pairs.
5. Inspect the original returned `X0` address and its native 16-byte object (`+0` vptr must be **`0x3fe228`**, `+8` binary64 parameter must equal **35.0**). Check exact original first 28-byte row hex, all 28-byte point-vector hashes, all 128-byte pair records, source-owned camera/provider header and original four FOV copies remain unchanged after the five allocations. The sixth status2 pair is still skipped and must never enter the native factory.
6. **Stop** at each original `0x128e44`, **before** any original Ceres Problem/AutoDiffCostFunction allocation/residual evaluation. No Ceres optimizer or pixel path is executed.

This uses the original ARM64 caller and callee with real source-native matcher row ownership in a single persistent original VM. It is a **bounded reconstruction**: the original solver `0x1287c0` entry/options stack setup, complete natural `0x123020` dispatch, Ceres cost-functor creation and numerical optimize remain unexecuted. The earlier imported `sin` is still host-substituted (not Bionic libm parity); the `[sp+0x4c8]` source sample-table base is test supplied. All available controls and readouts make the options ABI join explicit. The presence of a native HuberLoss(35) object is not evidence that the numerical residual solver has used it.

## Validation

Use only **public** `Persie0/Playground` Actions with read-only checkout of an exact `Persie0/decompile` commit, authenticated using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Check original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, native ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, actual source arm64 factory entry/return, all five native loss-object vtables and bitwise 35.0 deltas, six pair statuses and source row integrity. Delete proprietary APK and ELF before source-only JSON receipts. No private-repository Actions.

## Next unknown

Trace original `0x128e44` onward for native cost functor ownership, Ceres Problem residual registration and actual numerical residual evaluation. Independently resolve source original solver options stack from its actual prologue to eliminate this checkpoint's **documented W0 test ABI join** and establish naturally source-produced Huber-loss selection on the five original matcher-owned pairs.


## Verified source-original execution — 12 November 2026

[Public Playground source-native run #43308962919](https://github.com/Persie0/Playground/actions/runs/43308962919) **PASSED** the exact original APK/ELF integrity checks, original imported `sin` scanner, actual four-image 550-trial native matcher/graph/postgraph replay and **five genuine native ARM64 `BL 0x129e80` factory calls from caller PC `0x128e40`**. Original factory bodies returned to `0x128e44` in all five eligible cases.

| Source matcher pair | 28-byte point rows | Source-original status | Unmodified bounded-caller `W0` | Explicit original-rodata selector ABI join | Native `HuberLoss(35)` |
| --- | ---: | ---: | ---: | --- | --- |
| `0→1` | 25 | 0 | **64** | yes, supplied original `0x619f0` value **1** | vptr `0x3fe228`, delta35.0 |
| `0→2` | 15 | 0 | **64** | yes | vptr `0x3fe228`, delta35.0 |
| `1→2` | 16 | 0 | **64** | yes | vptr `0x3fe228`, delta35.0 |
| `0→3` | 11 | 0 | **64** | yes | vptr `0x3fe228`, delta35.0 |
| `1→3` | 0 | 2 | no caller | no call | skipped |
| `2→3` | 19 | 0 | **64** | yes | vptr `0x3fe228`, delta35.0 |

The unmodified bounded-solver `W0=64` is **NOT the original intended production selector**. It is what the test-controlled per-pair ABI register/stack boundary yielded without naturally executing the original solver's options-frame construction. The test uses the verified original ELF `0x619f0` word `1` as the **explicit test-only register substitution** before each original BL. This must not be mistaken for natural `SessionImpl::Flush` / `0x123020` / `0x1287c0` optimization or its genuine options propagation. The native caller and native callee are both source-executed; the option input transfer is a documented test join.

All five returned objects have original native `HuberLoss` vptr **`0x3fe228`** and exact binary64 parameter **`0x4041800000000000`** (35.0). The original graph's six pair records remain status `[0,0,0,0,2,0]`, with **86 original 28-byte point observations unchanged**, zero line rows, 15 native original camera getter calls, five original point-setup traces and all four original FOV vector-copy helper executions passing. The imported `sin` remains an explicit host-double approximation and the sample-table stack base remains test controlled.

**Not executed:** Original native options-frame setup, naturally passing selector1 at the caller, Ceres cost-functor construction after `0x128e44`, any numerical residual evaluation, full Ceres Problem solver, final original SessionImpl flush, device camera calibration, seam or image output. Checkpoint446 should first recover the *natural source native options stack* for `W0` at `0x128e3c`, and then safely advance the first source-owned point `0x128e44..0x128e80` cost construction only where actual native memory/ABI supports it.
