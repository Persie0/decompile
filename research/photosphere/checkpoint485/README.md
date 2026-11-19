# Photosphere checkpoint485 — second 56-byte Ceres point-cost owner, native constructor

## Verified source-native predecessor

[Checkpoint484](../checkpoint484/README.md) passed [public Playground run #44404651030](https://github.com/Persie0/Playground/actions/runs/44404651030), executing the original GCam 8.8.225 ARM64 second matcher observation payload builder on the *same live VM* after one native Ceres residual registration. The source cursor moved by 28 bytes to original matcher row `0x7822e21c`, which contained f32 values `(61,33,60,33)` and weight/scale bits `0x3f585c08`. Original source ARM64 wrote an exact 36-byte payload (four widened f64 and original f32 scale) to an allocated 40-byte cost-data block at `0x7829e0b0`, stopping before `0x128e80 MOV W0,#0x38`. The newly allocated HuberLoss(35.0) at `0x7829e090`, both earlier black ownership trees (count 1 each), four registered parameter owners and first residual/vector remained preserved.

Earlier [checkpoint448](../checkpoint448/README.md) source-executed this original **56-byte AutoDiff point-cost owner constructor** on a first-row bounded fixture across five accepted matcher pairs. Checkpoint485 tests whether the same native object construction works on the *continuous* residual registration path **after its first residual** and after the next actual 28-byte matcher row.

## Bounded original-native continuation

`live_second_point_owner_constructor.py` executes original code at `0x128e80` through its real `0x128e84 BL #0x3f19f4` and `0x128e8c BL #0x12e2fc`, with the preinstalled original-native VM's **host-malloc substitute**, then source ARM64 constructor `0x12e2fc..0x12e314`. It stops at `0x128e90`, **before executing the native register/stack-dependent registration wiring**.

```text
0x128e80 mov  w0,#0x38        native request exactly 56 bytes
0x128e84 bl   #0x3f19f4     original BL to declared host malloc substitute
0x128e88 mov  x28,x0         native cost-owner pointer
0x128e8c bl   #0x12e2fc     original owner constructor
0x12e2fc adrp x8,#0x3fe000
0x12e300 add  x8,x8,#0x1d0
0x12e304 stp  xzr,xzr,[x0,#0x10]
0x12e308 str  wzr,[x0,#0x20]
0x12e30c add  x8,x8,#0x10
0x12e310 stp  x8,xzr,[x0]
0x12e314 ret
0x128e90 [STOP before LDR X8,[SP,#0x40]]
```

The test confirms the *native* `0x128e84` size argument **56**, separates it from the X0 pointer reported after the VM malloc substitute, requires the original ARM64 constructor to be entered once and to return to the exact caller PC, and checks the **first 36 bytes** of the new 56-byte object: vptr `0x3fe1e0`, null pointer fields at `+8,+16,+24`, and 32-bit zero at `+32`. The 20-byte tail is captured as source evidence but **not assumed initialized** or semantically interpreted. Original ARM64 memory writes and PC/opcode traces are recorded. No source object writes are synthesized by this probe.

All of the earlier native 40-byte second observation payload, new 24-byte HuberLoss(35.0) object, first source black Ceres cost/loss ownership trees, four parameter owners/tree nodes, first residual/vector and matcher row/source camera/provider predecessors must remain **byte-for-byte protected**. The second residual is not yet registered. The subsequent original `0x128e90 LDR X8,[SP,#0x40]` depends on the original solver-prologue stack vtable provenance studied in [checkpoint449](../checkpoint449/README.md); this probe does not invent a stack pointer, native cost vtable, parameter block, or registration state to bypass that boundary.

## Public validation

Run original native replay only in **public `Persie0/Playground` Actions**, checking the exact read-only private research SHA and both original GCam APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ARM64 ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Include compilation, original `free` PLT relocation identity, full checkpoint474–485 source-native chain, exact constructor object evidence, protected-state checks, proprietary-binary cleanup and source-only diagnostics. Read-only checkout secret fallback is `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Never use private-repository Actions.

**Next checkpoint486**, after verified 485, should investigate the *actual live* `SP+0x40` pointer and the native source producers for the second cost object's final vtable and residual parameter bindings before allowing code at `0x128e90` to execute. Full original Android malloc/free semantics, complete Ceres registration and optimization, brightness/exposure normalization, stitching and final panorama pixel parity remain unverified. No PhotosphereRust port is justified by this internal owner constructor alone.


## Verified original-native execution — 19 November 2026

[Public Playground run #44501374531](https://github.com/Persie0/Playground/actions/runs/44501374531) **PASSED every stage** on read-only exact executable research commit `0f0437af217a5234bea972d089c8efa6e6343c0a`. It verified original GCam 8.8.225 APK SHA256 and original ARM64 ELF SHA256, Python compilation, original `free` ELF relocation, the full native checkpoint474–484 predecessor chain, native checkpoint485 second cost-owner allocation/constructor and its protected Ceres state, deletion of all proprietary original binaries and source-only artifact upload. Only the **public Playground repository** ran GitHub Actions.

The genuine ARM64 instruction path, starting after the second observation's verified source-native 40-byte cost buffer, was:

```text
0x128e80 mov  w0,#0x38             source native request 56 bytes
0x128e84 bl   #0x3f19f4           original BL; inherited host malloc return
0x3f19f4 [preinstalled host malloc substitute, returned 0x7829e0e0]
0x128e88 mov  x28,x0              original owner pointer
0x128e8c bl   #0x12e2fc          original ARM64 cost-owner constructor
0x12e2fc adrp x8,#0x3fe000
0x12e300 add  x8,x8,#0x1d0
0x12e304 stp  xzr,xzr,[x0,#0x10]
0x12e308 str  wzr,[x0,#0x20]
0x12e30c add  x8,x8,#0x10
0x12e310 stp  x8,xzr,[x0]
0x12e314 ret
0x128e90 [caller reached; LDR X8,[SP,#0x40] not executed]
```

Original `0x128e84 BL` had **X0=56** before the allocator substitute. The host substitute returned `0x7829e0e0`. The native constructor wrote exactly **five entries** to that new owner's memory: 8-byte zero stores at `+0x10` and `+0x18` at PC `0x12e304`, 4-byte zero metadata at `+0x20` at PC `0x12e308`, then native vptr `0x3fe1e0` at `+0x00` and zero at `+0x08` from the paired store at PC `0x12e310`.

The first 36 source-written bytes matched exactly:

```text
e0e13f000000000000000000000000000000000000000000000000000000000000000000
```

The last 20 bytes of this fixture's 56-byte allocation happened to be zero; the constructor **did not write those bytes**, and no padding semantics are inferred. Original native owner SHA256 changed from `d4817aa5497628e7c77e6b606107042bbba3130888c5f47a375e6179be789fbb` to `f7696563b00b15f3e9bec92b7a1ca72823e84c9426b35ad086df0481e178a354`.

**Protected-region writes: none.** The earlier genuine cost and Huber-loss ownership trees remained black/count 1 each, four Ceres parameter owners/tree nodes and first native residual/vector were unchanged. Original second 28-byte matcher-row hash `52f443eddd27177292028d6845fafede607ea3cd76e8c4b5dd6ad9f9593adf51`, second 40-byte native cost-data SHA256 `64b621a7c57bb9fca3a04098237cb9319bd47eca2f3762e6e249ca7eacfd0895` and second 24-byte `HuberLoss(35)` SHA256 `54546ce09ee0cb18f2b46f7db66a67e3776405df64a4719cecf4d574603f1a9f` remained unchanged.

**Next checkpoint486:** read and prove the actual native stack owner at `SP+0x40` on this continuous second-row Ceres path, compare original source producer at `0x128afc..0x128b00`, and only execute `0x128e90` onward when pointer identity and object lifetime can be established. [Checkpoint450](../checkpoint450/README.md) identified the source-selected vtable `0x3fe0b8` and original parameter-block size template `[4,4,2,1]` on an earlier bounded *first-row* path; those results are not automatically assumed on the present second-row native VM. This checkpoint confirms a bare owner constructor, **not a second registered residual**, complete Ceres numeric optimization, Android Bionic allocation/free parity, exposure/brightness balancing or panorama pixel equality.
