# Photo Sphere checkpoint449 — original point-cost registration stack provenance

## Verified starting point

Checkpoint448 [public original ARM64 run #43359764211](https://github.com/Persie0/Playground/actions/runs/43359764211) source-executed the original native 56-byte point-cost owner malloc `0x128e84` and original constructor `0x12e2fc..0x12e314` for five matcher-owned source pairs of 86 original 28-byte observations, with the status2 pair excluded. It verified source native initial owner vptr `0x3fe1e0`, 28 zero initialized tail bytes through offset `+0x23`, original preceding 40-byte cost-data bytes, HuberLoss(35) pointers, native source options selector1, all source camera/provider/graph and FOV invariants. **It stopped before the instruction at `0x128e90`.** The native options input X2 and matcher sample-table base remain explicitly test-controlled joins; original imported `sin` is host approximated.

## Next producer-to-consumer dependency

The standalone [public Playground source-original stack scan #43360715856](https://github.com/Persie0/Playground/actions/runs/43360715856) **PASSED** exact original APK/ELF SHA256 and disassembled the original ARM64 function `0x1287c0..0x128ed0` without altering, executing, or inventing any native source byte. The source-visible stack-memory producer/consumer edges are:

| Source native PC | Actual original opcode | Meaning in candidate current solver stack |
|---|---|---|
| `0x128994` | `str q0, [sp,#0x50]` | Earlier SIMD parameter-pointer pair snapshot |
| `0x128af4` | `str q0, [sp,#0x50]` | Later SIMD parameter-pointer pair snapshot |
| `0x128af8` | `str x8, [sp,#0x48]` | Candidate first native cost vtable pointer |
| `0x128afc` | `add x8, x10,#0x10` | Derives pointer from a prior original `X10` register |
| `0x128b00` | `str x8, [sp,#0x40]` | Source writes the pointer later used by point-cost owner |
| `0x128e90` | `ldr x8, [sp,#0x40]` | Native cost owner loads the earlier stack pointer |
| `0x128e98` | `str x8, [x28]` | Overrides the base ctor's `0x3fe1e0` vtable with source-selected vtable |
| `0x128ea0` | `str w8, [x28,#0x20]` | Sets residual dimension 2 |
| `0x128eb0` | `ldr q0, [sp,#0x50]` | Loads SIMD parameter block pointers |
| `0x128eb4` | `str q0, [x29]` | Writes those pointers into a newly allocated 16-byte block |

**Important stack caveat:** The `0x1287d0 STP X26,X25,[SP,#0x40]` and `0x1287d4 STP X24,X23,[SP,#0x50]` instructions are *pre*-`0x1287e0 SUB SP,SP,#0x4e0` callee-saved-register writes and are therefore **not** writers to the same post-prologue address used by `0x128e90`. The scan deliberately retains these in its candidate output for transparent provenance; they cannot be used to populate the current point-cost owner's stack data.

The `0x128aec LDR Q0,[X9,#0xf0]` and `0x128af0 ADD X8,X8,#0x10` lead into the late stack stores, but the static scan **does not yet prove the origin of `X10`, `X9`, `X8` or execution of their branch on the same four-image native solver fixture**. In particular, blindly writing a guessed pointer to `SP+0x40`, or executing the post-owner `STR X8,[X28]` with an uninitialized stack value, would produce a misleading vtable and must not be described as source-native parity.

## Reproducibility and boundaries

Code: `research/photosphere/checkpoint449/scan_original_cost_registration_stack.py`. The script pins the original GCam ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, scans source-native instructions `0x1287c0..0x128ed0` for relevant stack reads/writes, and verifies the exact source opcode operands at `0x128e90`, `0x128e98`, `0x128ea0`, `0x128eb0`, `0x128eb4`. Original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` was separately verified in public Playground Actions.

No original point-cost registration or Ceres Problem numerical residual has executed in checkpoint449; this is a **static source opcode and memory dependency** finding, complementary to the already-verified checkpoint448 native constructor. No PhotosphereRust runtime behavior should be changed on the strength of this scan alone.

Run GitHub Actions **only** on public `Persie0/Playground`, read-only private `Persie0/decompile` checkout at exact SHA via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, and delete original APK/ELF before source-only artifacts. Do not run private Actions.

## Next checkpoint

Check the original ARM64 producer instructions near `0x128a80..0x128b08` to determine exact rodata/vtable provenance of `X10` and `X9`, native branch eligibility, and the two pointer-block words stored at `SP+0x50`. Only after these are grounded should a new native bounded run continue from original `0x128e90` through native residual dimension, parameter block allocation/wiring, and eventually Ceres `Problem` registration. Full Ceres solver numerical parity and device panorama output remain unverified.


## Subsequent checkpoint450 correction — 13 November 2026

[Public source-original native run #43363445485](https://github.com/Persie0/Playground/actions/runs/43363445485) recovered and verified the meaning of the 16-byte template loaded by original `0x128aec` and stored at `SP+0x50`: it is **four uint32 Ceres parameter-block sizes `[4,4,2,1]`**, not a pair of parameter pointers. Earlier checkpoint449 references to a `parameter-pointer pair` were provisional and are superseded by this native receipt. Original `X8` and `X10` originate from original source pointer slots at `0x412178`/`0x412180`; native `0x128b00` writes the actual cost vtable later consumed at `0x128e90`, producing original native vptr `0x3fe0b8`. The native `0x128ac4` nonempty pair-vector branch was also executed and naturally fell through with a test-supplied pointer to the original source six-pair header. The remaining constraints—X24/X25 test entry and complete Ceres registration/numerical solver—are explicitly retained.
