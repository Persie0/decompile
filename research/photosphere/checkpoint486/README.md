# Photosphere checkpoint486 — second Ceres cost-owner stack vtable and parameter-size wiring

## Original source-native predecessor

[Checkpoint485](../checkpoint485/README.md) passed [public Playground #44501374531](https://github.com/Persie0/Playground/actions/runs/44501374531). On the continuous source-native GCam 8.8.225 ARM64 Ceres registration VM, the **second** real matcher row had already been converted into an original 40-byte point cost-data block, and an independently source-constructed HuberLoss(35.0) had been returned. The native 56-byte cost-owner allocation and actual original constructor `0x12e2fc..0x12e314` completed, preserving the original first residual, four parameter owners and distinct black cost/loss ownership trees (count 1 each). The new bare cost owner begins with vtable `0x3fe1e0`, null pointer fields at `+8,+16,+24` and zero metadata at `+32`. Native PC was stopped **before** `0x128e90 LDR X8,[SP,#0x40]`.

[Checkpoint450](../checkpoint450/README.md) previously executed the source-native nonempty-pair stack producers on a bounded first-row route: `0x128af4 STR Q0,[SP,#0x50]` writes a 16-byte parameter-size template; `0x128afc ADD X8,X10,#0x10` and `0x128b00 STR X8,[SP,#0x40]` write the vtable pointer originally sourced from ARM64 GOT `0x412180`. The original ELF's 16-byte data at `0x620f0` contains uint32 parameter-block sizes `[4,4,2,1]`. The earlier first-row wiring source assigned vptr `0x3fe0b8` and residual dimension 2, but **that does not itself prove the live second-row stack still contains those bytes**.

## Checkpoint486 gated original-native continuation

`research/photosphere/checkpoint486/live_second_point_vtable_params.py` checks the **actual live VM** before executing: original `SP+0x40` must equal the original ELF's runtime GOT `[0x412180]+0x10` and expected original point-owner vptr `0x3fe0b8`; original `SP+0x50` must equal byte-for-byte original rodata `0x620f0`, decoding to exactly `[4,4,2,1]`. It validates the actual source instruction bytes of all the producer and consumer opcodes, and checks the preserved original source matcher point, original HuberLoss(35), original 40-byte cost data, earlier registered residual/vector, parameter owners and both first ownership trees. **It does not inject or patch the stack pointers, source vtable, or size template.**

Only if those checks pass, the probe executes the original source caller starting at `0x128e90`, through the preinstalled host-substituted `0x128ea4 BL #0x3f19f4` allocating exactly 16 bytes, and stops **before** executing original `0x128eb8 CBZ X0,#0x128db4`:

```text
0x128e90 LDR X8,[SP,#0x40]      source vtable GOT+0x10
0x128e94 MOV W0,#0x10           size-buffer request 16 bytes
0x128e98 STR X8,[X28]           native vtable override
0x128e9c MOV W8,#2
0x128ea0 STR W8,[X28,#0x20]     original residual dimension two
0x128ea4 BL #0x3f19f4           inherited host malloc substitute
0x128ea8 MOV X29,X0             new 16-byte parameter sizes buffer
0x128eac LDR X0,[X28,#8]        original bare owner's null pointer
0x128eb0 LDR Q0,[SP,#0x50]      original parameter-size template
0x128eb4 STR Q0,[X29]           source copies [4,4,2,1]
0x128eb8 [STOP before native CBZ X0,#0x128db4]
```

The native original 56-byte owner must now have a source-proven vptr `0x3fe0b8` and 2 at metadata offset `+32`, and the 16-byte allocation must contain exactly `04 00 00 00 04 00 00 00 02 00 00 00 01 00 00 00`. All writes to old cost/loss tree nodes, Ceres PImpl, registered first residual/vector, first four parameter owners/tree nodes, second HuberLoss object, second point cost data and source matcher/camera/provider objects are forbidden. Record source opcode and write traces, original GOT/rodata matches, parameter-array pointer and the unexecuted branch.

The original conditional branch at `0x128eb8` can lead back to the point residual construction loop and **must not execute** at this checkpoint. Completing a **second** Ceres AddResidualBlock, Android Bionic allocator semantics, numerical optimizer execution, final exposure normalization or panorama pixels remains unverified.

## Public validation

Run GitHub Actions **only** on public `Persie0/Playground`, not the private research/app repos. Checkout private `Persie0/decompile` read-only pinned to the exact research commit with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`; verify original GCam 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, original ELF `free` PLT relocation and full native 474–486 predecessor chain. Delete proprietary original binaries before source-only diagnostic upload. Merge the research only after the exact-SHA run and all protected-state assertions pass.

**Next checkpoint487:** inspect and source-execute the branch at `0x128eb8` into the next point residual setup, starting from the verified source parameter sizes, if the original branch direction, pointer lifetimes and allocator/ownership semantics are proven. This checkpoint must not be treated as completed second residual registration or 1:1 original GCam stitching, brightness/exposure or device pixel parity.
