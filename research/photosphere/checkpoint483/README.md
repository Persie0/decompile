# Photosphere checkpoint483 — native HuberLoss factory after the first registered Ceres residual

## Original source-native predecessor

[Checkpoint482](../checkpoint482/README.md) passed [public Playground #44369518597](https://github.com/Persie0/Playground/actions/runs/44369518597). Original GCam 8.8.225 ARM64 returned from the first `AddResidualBlock`, resumed the genuine parent at `0x128e08` and executed 14 native instructions, including `0x128e1c ADD X25,X25,#0x1c` advancing a point cursor **28 bytes**. At the unexecuted `0x128e40 BL #0x129e80`, the source `LDR W0,[X8,#0x20]` produced **W0=1** naturally from the saved original options pointer. The first native cost and loss ownership trees are both black, count=1, and the first Ceres residual and four parameter owners are protected.

Earlier [checkpoint445](../checkpoint445/README.md) had executed the real loss factory at `0x129e80` for five matcher pairs but used an explicitly patched or controlled options ABI. [Checkpoint446](../checkpoint446/README.md) proved the original source options field can yield selector=1 without direct W0 rewriting, but it still used a bounded test-supplied X2 solver-pointer handoff. This new checkpoint goes further: it directly continues **the same live source-native Ceres registration VM after its first registered residual**, using the unmodified W0=1 established at checkpoint482.

## Source-native scope and checks

`live_huber_factory_after_first_residual.py` executes the **original caller BL at `0x128e40` and original factory entry `0x129e80`**. The bounded native code-hook permits only the original function's small code interval and the existing host-substituted `0x3f19f4` malloc import. The probe stops as soon as native code returns to `0x128e44`, *before* that instruction is executed. The factory must receive W0=1 without register replacement; the saved original `SP+0x4e8` options pointer must still contain selector=1 at `+0x20`.

The observed original native return pointer must identify a newly allocated 16-byte object with vtable `0x3fe228` and double-precision delta bits corresponding exactly to **HuberLoss(35.0)**. The new object may be freshly allocated but is **not** yet a second Ceres residual or a registered Huber-loss ownership node at this stop. Both earlier black native cost/loss ownership roots and PImpl (count 1 each), all four parameter owners/tree nodes, first constructed residual and vector, original point/cost/loss objects, camera and matcher/provider predecessors must remain byte-for-byte unchanged. Record exact original native instruction PCs/opcodes, native memory writes, VM host-malloc visits and requested sizes; do not synthesize source object writes or patch W0.

This experiment inherits the original harness's declared **host-substituted malloc and `free`**. It does not execute Android Bionic allocators, Ceres numeric cost evaluations, multiple residual insertions or optimizer convergence. Full panorama exposure and pixel parity remain unverified; there is no PhotosphereRust port merely for internal ownership/factory bookkeeping.

## Public validation requirements

Only **public `Persie0/Playground` Actions** may validate this checkpoint. Pin the read-only checkout of private `Persie0/decompile` to an exact commit SHA, using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Check original GCam 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, original ELF `free` PLT resolution, Python compilation, exact same-source full native 474–483 predecessor chain, and all native output/protection checks. Delete proprietary binaries before uploading any source-only diagnostic artifacts. Merge research only after public native validation passes.

**Next checkpoint484**, after a verified native `0x128e44` factory return, would trace the subsequent original point cost-functor allocation and second residual-registration setup. The native second residual registration and any solver/pixel parity are not claimed here.


## Exact original ARM64 validation — 18 November 2026

The first [public Playground run #44372205746](https://github.com/Persie0/Playground/actions/runs/44372205746) **passed** all original APK/native ELF hashes, `free` PLT relocation identity, full source-native Ceres predecessor chain, genuine original factory execution and ownership/residual protection. Its receipt exposed a diagnostic ambiguity: the preinstalled VM malloc hook changes X0 before the observer sees PC `0x3f19f4`, so the observer mistakenly labeled that *returned pointer* as a malloc *size argument*. The original source trace unambiguously showed `0x129ed4 MOV W0,#0x18` followed by `0x129ed8 BL #0x3f19f4`.

The corrected executable observer now records original **X0 at the source BL `0x129ed8`, before the host substitute runs**, and separately records X0 at the already-substituted import PC. The source pointer and return object are still never synthesized. [Corrected public Playground run #44373470926](https://github.com/Persie0/Playground/actions/runs/44373470926) **PASSED every stage** using read-only exact research executable commit `707e3f9d6a0619cd6911200888dd99fe9af6e94f`: original GCam 8.8.225 APK/native ELF checksums, Python compilation, source `free` ELF PLT identity, the complete source-native 474–483 chain, original native malloc size and full-object assertions, predecessor retention, proprietary binary removal, and source-only artifact upload. **No private repository Actions were run.**

The original native helper executed the following control path, starting from source-native **W0=1** and stopping *before* original `0x128e44`:

```text
0x128e40 bl   #0x129e80                original factory call after first residual
0x129e80 sub  sp, sp, #0x20
0x129e84 str  x30, [sp, #0x10]
0x129e88 cmp  w0, #2
0x129e8c b.eq #0x129eb8               not taken
0x129e90 cmp  w0, #1
0x129e94 b.eq #0x129ed4               taken
0x129ed4 mov  w0, #0x18               actual native 24-byte allocation request
0x129ed8 bl   #0x3f19f4              original BL; native malloc body host-substituted
0x3f19f4 [preinstalled host malloc substitute, X0 returns 0x7829e090]
0x129edc adrp x9, #0x412000
0x129ee0 adrp x8, #0x62000
0x129ee4 ldr  x9, [x9, #0x1b0]
0x129ee8 ldr  q0, [x8, #0x610]
0x129eec add  x9, x9, #0x10
0x129ef0 str  x9, [x0]                 source writes HuberLoss vtable
0x129ef4 stur q0, [x0, #8]            source writes both delta and delta²
0x129ef8 ldr  x30, [sp, #0x10]
0x129efc add  sp, sp, #0x20
0x129f00 ret
0x128e44 [original parent return reached, not executed]
```

The native **24-byte** returned object, fixture pointer `0x7829e090`, is exactly:

```text
+0x00 u64 = 0x00000000003fe228     HuberLoss vtable
+0x08 f64 = 35.0                   0x4041800000000000 (delta)
+0x10 f64 = 1225.0                 0x4093240000000000 (delta squared)
object bytes: 28e23f000000000000000000008041400000000000249340
```

The original source wrote vptr at native PC `0x129ef0` and both f64 fields together at `0x129ef4`. The native source malloc request was **24** at PC `0x129ed8`; the older host allocator returned the new pointer in X0. Native stack LR save at `0x129e84` was also recorded. There were **zero source writes to protected prior Ceres state**: both original black ownership-tree roots/counts remain one each, the first registered residual/vector and four parameter owners/tree nodes remain unchanged, and source point/cost/loss/camera/matcher/provider predecessors remain intact. No source writes were synthesized by this probe, and original W0 was never replaced.

The second HuberLoss allocation is **not** proof of a second registered residual. Original Android Bionic `malloc` and `free`, complete repeated residual registration, Ceres optimizer execution, camera capture/exposure matching, blending, and panorama pixel parity remain unverified. **Next checkpoint484** may execute the original parent at `0x128e44` through the 40-byte point cost-functor allocation, then stop at the next independently verified native dependency. Do not port object allocation bookkeeping to PhotosphereRust without an app-visible algorithmic parity case.
