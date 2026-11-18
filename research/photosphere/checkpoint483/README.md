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
