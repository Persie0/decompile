# Photosphere checkpoint467 — original fourth Ceres caller completion and next native call

## Verified native predecessor

[Checkpoint466](../checkpoint466/README.md) [public Playground run #43770926241](https://github.com/Persie0/Playground/actions/runs/43770926241) **PASSED**. The original GCam 8.8.225 ARM64 Ceres parameter registration uses the source-original owner map with **four registered 48-byte nodes** keyed by source parameter blocks of dimension **[4,4,2,1]**; the fourth node is a red child of the formerly red left child, triggering original red-parent/red-uncle recoloring without rotation. Four original 80-byte owners are in the source-created map and the 32-byte native owner vector at capacity four. The original caller at `0x134858` has not yet stored its *fourth* result pointer into the separate four-slot result array.

Original source APK SHA256: `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

Original ARM64 `liblightcycle.so` SHA256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Opt-in source-native continuation — verified

Use `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_CERES467=1`. This automatically enables all verified predecessor native checkpoints through 466. Older modes are unchanged unless 467 is selected.

The checkpoint467 module resumes the *same original Unicorn VM* at verified `0x134858`, and executes the original Ceres AddResidualBlock implementation `0x134720` caller loop. Source ARM64 code must write its fourth 80-byte owner pointer to the original result vector at `0x134864`, follow the original `0x134868 B.NE` loop exit (not jump back), and enter source `0x13486c`. It then continues strictly within the original AddResidualBlock function PC range until the first subsequent original **BL/BLR** instruction. The probe **stops before executing that next call**, and records the original callsite, opcode, operand and eight argument registers. No external callee, allocator, imported libc service or new Ceres residual registration is emulated as part of 467.

Source opcode pins, exact five-PC caller prefix, bounded next-call search and a source return prohibition are fail-closed. The final 32-byte result array must contain all **four** original source-created Ceres 80-byte owner pointers in order, rather than the first three. All original 192-byte PImpl, four 48-byte map nodes, four 80-byte owner objects, 56-byte auxiliary vector header and its 32-byte four-pointer payload must remain byte-identical. The original four input parameter pointer words, first 28-byte point observation, native cost/loss and camera/provider/matcher invariants also remain unchanged.

## Validation

Use only **public** `Persie0/Playground` GitHub Actions with read-only, exact SHA-pinned checkout of the private `Persie0/decompile` source. Checkout token fallback is `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Verify APK and ELF SHA256, native checkpoints 454–466, original source four-pointer completion and the new next-call boundary. Delete proprietary original APK and ELF on success *or* failure before uploading a source-only diagnostic.

Original fourth-caller completion and the next-call identity are now source-native verified by the public run below. The next 32-byte allocator call is **not executed**. Residual-block allocation/registration, Ceres numerical optimization, exposure equalization, device capture and rendered panorama parity remain outside this checkpoint. Imported malloc remains a declared VM host allocator rather than original Android Bionic. No PhotosphereRust port is justified by Ceres bookkeeping alone.

## Public original native verification — 16 November 2026

[Public Playground Actions run #43777282610](https://github.com/Persie0/Playground/actions/runs/43777282610) **PASSED** its complete source-original GCam 8.8.225 ARM64 runtime fixture, the original APK/ELF SHA256 pins, Python source compilation, native checkpoint454–466 predecessor receipts, all original six-pair matcher and camera invariants, checkpoint467 caller completion, artifact cleanup and source-only diagnostic upload. It checked private source commit `8ef85c43941e51a271b265a62f5ebd68c7458281` read-only in **public `Persie0/Playground`**, using only the prescribed private token fallback; no private repo Actions ran.

Original ARM64 execution from verified fourth owner return `0x134858` performed the final caller iteration, genuinely wrote the fourth original 80-byte owner at `0x134864`, fell through `0x134868` to the post-lookup path at `0x13486c`, and left the 32-byte result-pointer array containing **all four** registered owners. The array SHA256 was `bbd7d48804a89d127b66f80a496bc10773d1880bf4df6980669a9b1489d64b6c`, matching the independently native source-owned four-element vector from checkpoint466.

After `0x13486c LDRB W8,[X19,#0xd]`, original source checked the PImpl option and entered an original parameter-size verification loop:

- `0x134874 LDP X8,X9,[SP,#0x48]` reads begin and end of the original four-owner result array; `0x134878 SUBS` checks its byte length, and `0x134880 ASR X10,X9,#3` computes the owner count.
- `0x13488c LDR X9,[X21,#8]` retrieves the original cost parameter size-vector pointer. For each of **four** owner entries, `0x134894` loads the source owner, `0x134898` reads its expected cost size, `0x13489c` reads the owner's registered dimension, and `0x1348a0 CMP W0,W1` compares them. `0x1348a4 B.NE 0x134bcc` was **not taken** for any of the four blocks: original source dimensions `[4,4,2,1]` agreed with the registered native objects.
- `0x1348b4 MOV W0,#0x20` prepares the next original 32-byte allocation, and the probe stopped **BEFORE** source-original `0x1348b8 BL 0x3f19f4` executes.

The new native trace contains **49 ARM64 instruction entry events** (including repeated dimension-check loops) and records at the stopped source allocator call `X0=0x20` (**32 bytes**), `X1=0x1`, `X2=0x7100f4a8`, `X3=0x1`, `X4=0x4`, `X5=0x20`, `X6=0x7100e710`, `X7=0x7100ec21`. Those other register values are recorded caller state, **not** inferred allocator arguments; the allocator's size ABI is `X0`. Pointer values are fixture-specific and not stable Android ABI values.

Strict native checks confirmed the original 192-byte PImpl and all four native 48-byte red-black map nodes/colors unchanged, all four 80-byte owners unchanged, the native 56-byte auxiliary vector owner and its four-element payload unchanged, input four parameter pointers, first 28-byte original point, cost, loss, and original camera/provider/matcher state unchanged. The native source function stack pointer was preserved.

**Next checkpoint468 boundary:** source-original allocator `0x1348b8` with exactly **32 bytes requested**, after the original four-block size comparison loop. Inspect the source residual-block construction and subsequent native ownership/registration path, including any imported host service boundary, rather than treating this allocator alone as proof of a registered residual or a solver invocation.
