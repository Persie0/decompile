# Photosphere checkpoint480 — original destructor-boundary caller

## Source provenance

The original Ceres residual-registration caller reached `0x134ba4 BL #0x3f1a98` in [checkpoint479](../checkpoint479/README.md), with original X0 `0x7829dd80`. Public [Playground run #44219302179](https://github.com/Persie0/Playground/actions/runs/44219302179) confirmed this boundary after **both distinct Ceres ownership trees were source-natively inserted, rebalanced and counted (1 each)**.

The earlier project emulator `research/photosphere/checkpoint188/native_builder_probe.py` already declares `DTOR=0x3f1a98` and, at that exact address, executes `emu.reg_write(UC_ARM64_REG_PC,emu.reg_read(UC_ARM64_REG_X30)); return` in a code hook. That is **a host-substituted destructor return**, NOT the original native destructor body or Android allocator semantics, and it is not evidence of an ELF dynamic import symbol. The inherited VM already installed this hook long before checkpoint480. This checkpoint neither modifies it nor assumes a matching Bionic lifetime policy.

## Exact original-native continuation with a bounded exception

`live_source_destructor_caller.py` verifies the checkpoint188 DTOR hook provenance, source `0x134ba4 BL #0x3f1a98` opcode and native source bytes at the target, original X0 argument pointer, distinct cost/loss ownership-tree headers, root colors and native counts, and all previously protected Ceres parameter, cost/loss/residual, point and camera/matcher/provider state.

Then it executes the original `0x134ba4` call through the inherited **existing** host-substituted destructor hook and observes its return at `0x134ba8`. It executes subsequent original ARM64 caller instructions only inside `0x134ba8..0x134d3f`, recording every instruction PC/opcode, any native PImpl/ownership-node/argument writes, X0..X7 and SP at the next unresolved BL/BLR/BR/RET/outbound branch, where execution stops **before** the boundary. The native destructor body at `0x3f1a98` does NOT execute and its allocator effects are NOT synthesized. The 32-byte argument snapshot is checked for unintended writes, and both independently verified owner trees/metadata must remain unchanged. PImpl bytes changed outside those trees are recorded rather than incorrectly ruled out a priori.

Enable only by adding `PHOTOSPHERE_FOURTH_CERES480=1` to the existing full-chain opt-ins `PHOTOSPHERE_THIRD_SHIFT407=2` and all `PHOTOSPHERE_FOURTH_CERES474` through `479`. Earlier checkpoint probes retain their standalone native boundaries without the 480 flag.

## Validation and limitations

Run **public `Persie0/Playground` Actions** with read-only private-source checkout pinned to the exact branch commit, `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, original GCam 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, and ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Delete proprietary binaries before uploading source-only diagnostics.

**This is hybrid source-native caller execution with an explicitly host-substituted destructor**, not fully native end-to-end memory-lifetime parity. The original Ceres solver, all 86 residual registrations, numeric objective evaluation, device camera exposure matching, stitching and panorama pixel parity are still unverified. No PhotosphereRust port follows from these internal ownership observations alone.


## Original native validation — 18 November 2026

The first public [Playground run #44221569690](https://github.com/Persie0/Playground/actions/runs/44221569690) correctly rejected an **overly narrow observer assertion** that the native destructor pointer must lie in checkpoint188's initial 2MiB arena. The actual native X0 pointer `0x7829dd80` is mapped, aligned, and sourced from the original Ceres caller but lies outside that early fixture range. The observer was corrected to verify real mapped source bytes and nonaliasing instead; no original source memory was patched.

The corrected public [Playground run #44222524028](https://github.com/Persie0/Playground/actions/runs/44222524028) **PASSED every stage** with research commit `4aad655c8924d0839711deb54bc53df9e38834f2`: full source compilation, original GCam APK/ARM64 ELF hash verification, source-native 474–479 predecessors, explicit preinstalled checkpoint188 DTOR hook and native caller continuation, all protected-state checks, proprietary-binary cleanup, and source-only diagnostic upload.

The original hash-pinned ARM64 code at the destructor target decodes as:

```text
0x3f1a98 bti c
0x3f1a9c b   #0x3fbbf0
0x3f1aa0 bti c
0x3f1aa4 b   #0x3f1a98
```

The existing checkpoint188 VM hook, NOT these original instructions, returned directly to LR. Original four-instruction target window SHA256 is `339ba22282fb8d0fecd08a6fba14aa4b41db810d41e9dfedc002a846ac929622`. The original call was `0x134ba4 BL #0x3f1a98`, source X0 `0x7829dd80`; the temporary argument's 32-byte SHA256 remained `bbd7d48804a89d127b66f80a496bc10773d1880bf4df6980669a9b1489d64b6c` before and after the host substitution.

After that explicitly substituted return, the **original ARM64 Ceres caller epilogue** executed entirely without any native object writes:

```text
0x134ba4 bl  #0x3f1a98        original call; host-substituted DTOR entry
0x3f1a98 [preinstalled host destructor return to LR]
0x134ba8 mov x0, x19
0x134bac ldr x30, [sp, #0x70]
0x134bb0 ldp x20, x19, [sp, #0xc0]
0x134bb4 ldp x22, x21, [sp, #0xb0]
0x134bb8 ldp x24, x23, [sp, #0xa0]
0x134bbc ldp x26, x25, [sp, #0x90]
0x134bc0 ldp x28, x27, [sp, #0x80]
0x134bc4 add sp, sp, #0xd0
0x134bc8 ret                  STOP before executing original caller return
```

The original stack pointer was restored to `0x7100f000`, with X0 `0x7829dfe0` at the RET boundary. Both original Ceres ownership trees remain unchanged (count=1 each; source black root and metadata=1), and the PImpl changed offsets are `[]`. The single residual vector, constructed residual object, four registered parameter owners and native tree nodes, original cost/loss/point objects, and earlier camera/matcher/provider state remain protected. This run established **the first original native residual-registration caller's complete epilogue**, not Android destructor semantics, all 86 AddResidualBlock calls, Ceres optimization or panorama output equality.

**Next checkpoint481:** identify the actual original external branch at `0x3fbbf0` from ELF relocation/PLT symbol evidence, verify whether it is deallocation and which heap object it owns. Then source-execute the original `0x134bc8 RET` into the immediately following registration/solver caller, preserving the verified two ownership trees and first residual. Do not infer memory lifetime parity from the prior host-substituted destructor.
