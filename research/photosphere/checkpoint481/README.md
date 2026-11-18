# Photosphere checkpoint481 — original destructor PLT symbol and Ceres parent return

## Verified predecessor

Checkpoint480 passed [public Playground run #44222524028](https://github.com/Persie0/Playground/actions/runs/44222524028). GCam 8.8.225's original Ceres AddResidualBlock caller source-executed the epilogue through **`0x134bc8 RET`**, stopping before that return. Its only nonoriginal element was the **pre-existing checkpoint188 emulator host-substituted destructor** at original `0x134ba4 BL #0x3f1a98`: the source ARM64 trampoline begins `BTI C; B #0x3fbbf0`, but checkpoint188 short-circuits directly to link-register and leaves the argument mapped. Both original Ceres ownership trees for cost and Huber loss are native-inserted and black, each count=1; the four Ceres parameter owners and first residual are preserved. The source Ceres optimizer and complete residual registration are not established.

## Source ELF relocation and native return gate

`live_destructor_plt_and_parent_return.py` resolves the original hash-pinned ARM64 ELF `liblightcycle.so` from the **exact ELF `.plt` and `.rela.plt` relocation** rather than guessing what function `0x3fbbf0` represents. It checks the 8-byte original ARM64 trampoline `0x3f1a98` = `bti c; b #0x3fbbf0`, identifies the 16-byte AArch64 PLT slot using the PLT0 0x20-byte header and the slot's `R_AARCH64_JUMP_SLOT` relocation, and records the corresponding undefined imported symbol, relocation offset, PLT slot bytes and decoded original instructions. **This is a source symbol identity check, not execution of Android Bionic or the destructor.**

After resolving that provenance, the probe executes **one original ARM64 `RET`** at `0x134bc8` on the same live native VM. It checks the actual X30 return target, decodes its first parent-caller instruction, and stops **before executing the first parent instruction**. All earlier source-native object/ownership/parameter/residual bytes must remain unchanged; no memory writes may occur during this `RET`. The resulting parent PC is evidence for the next Ceres original caller frontier, not proof all residual blocks have been registered.

Opt in with `PHOTOSPHERE_THIRD_SHIFT407=2` plus `PHOTOSPHERE_FOURTH_CERES474` through `PHOTOSPHERE_FOURTH_CERES481` set to `1`. Checkpoints 474–480 retain their historical standalone boundaries when the 481 flag is off.

## Public validation and constraints

Use **only public `Persie0/Playground` GitHub Actions**, with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN` for read-only exact research-source SHA checkout. The original GCam 8.8.225 APK SHA256 is `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, and ARM64 `liblightcycle.so` SHA256 is `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Delete original APK/ELF before uploading source-only diagnostics. Merge only after the exact-SHA native and ELF relocation checks pass.

No PhotosphereRust port is justified by internal Ceres destructor symbol lookup or return routing. Complete Ceres registration, numerical solver convergence, exposure uniformity, and final panorama pixel parity remain unverified.


## Exact public native and ELF receipts — 18 November 2026

[Public Playground run #44358359237](https://github.com/Persie0/Playground/actions/runs/44358359237) **PASSED every stage**, using read-only private research SHA `a857225a3f5e77065ed8be5dd230323569424fd8`. It verified original GCam APK and `liblightcycle.so` hashes, compiled all checkpoint source files, independently validated ELF relocation provenance before the full native replay, executed the entire source-native predecessor chain through the original `0x134bc8 RET`, checked protected Ceres state, deleted proprietary binaries and uploaded only source diagnostics.

**Exact original imported symbol: `free`.** The original source trampoline `0x3f1a98` executes `bti c; b #0x3fbbf0`. ELF `.plt` begins at `0x3fbb00` and the target `0x3fbbf0` is PLT slot **13**, with `.rela.plt` relocation **`R_AARCH64_JUMP_SLOT` (type 1026)** at GOT `0x414f90`. That relocation refers to undefined dynamic symbol `free`. Original PLT slot instruction trace:

```text
0x3fbbf0 adrp x16, #0x414000
0x3fbbf4 ldr  x17, [x16, #0xf90]
0x3fbbf8 add  x16, x16, #0xf90
0x3fbbfc br   x17
```

The exact 16-byte PLT slot SHA256 is `3d5e9cf68154fb41632d643d948b31a497f027493aa7b6d18f52d690f1b37141`. The old checkpoint188 emulator's identifier `DTOR` is therefore **a historical harness name for a PLT trampoline that resolves to `free`**, not evidence of a native C++ destructor body. The existing harness skipped the imported deallocation. No Bionic/free effect was performed.

The original live ARM64 `0x134bc8 RET` **executed** and reached the original `0x128e08` parent PC; its decoded first instruction is `ldr x8, [x21]`. Exact PC receipt: `["0x134bc8","0x128e08"]`. The probe stopped **before** executing that parent instruction. Original SP at parent return is `0x7100f000`, and native writes during RET are `[]`. Source cost-function owner tree (count=1), Huber-loss owner tree (count=1), four registered parameter owners/tree nodes, first residual vector and constructed residual, point/cost/loss and earlier camera/matcher/provider state all remained byte-for-byte protected.

**Next checkpoint482:** continue original Ceres parent caller at `0x128e08` from the same live VM, verifying source-native post-AddResidualBlock state transitions and next call/loop. In particular, do not claim complete registration of all target residuals or original Android memory-lifetime parity from the single source-native return. The returned Ceres pointer and parent branch must be interpreted using actual original instruction traces. Do not port internal `free` bookkeeping to PhotosphereRust; exposure and pixel parity remain unverified.
