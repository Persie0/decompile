# Photo Sphere checkpoint489 — source-native second Ceres scratch allocation and pointer copy

Checkpoint488 passed [public Playground run #44743145550](https://github.com/Persie0/Playground/actions/runs/44743145550): GCam 8.8.225's **second** original `0x128e04 BL #0x133ba0` passed through the original `0x133ba4 B #0x134720` Ceres implementation with four native parameter pointers and sizes `[4,4,2,1]`. It stopped at original `0x13478c BL #0x3f19f4` with source-native `X0=X26=32`, before the scratch allocation. The first registered residual, four existing parameter owners and both black cost/loss ownership trees count 1 each were byte-for-byte unchanged.

The checkpoint489 probe executes the **same original ARM64 instructions** on that *same continuous second-residual VM*, including the genuine `0x13478c BL` with existing VM's explicitly host-substituted malloc and the original `0x1347a0 BL #0x3fbb60` with the existing host-substituted imported memmove. It uses the already verified original native control-flow implementation in [checkpoint456](../checkpoint456/live_first_scratch_copy.py) on the **new** second-residual inputs, not on the older isolated first-point fixture. It does not synthesize registers, replace source branch targets or invent a new scratch pointer.

```text
0x13478c BL   #0x3f19f4       source 32-byte scratch allocation
0x3f19f4 [existing host malloc substitute; native import body not executed]
0x134790 MOV  X1,X23          four native parameter-pointer words
0x134794 MOV  X2,X26          source copy length 32
0x134798 MOV  X25,X0          new native scratch allocation pointer
0x13479c UBFX X28,X27,#2,#61  native pointer count 4
0x1347a0 BL   #0x3fbb60       genuine ARM64 imported memmove call
0x3fbb60 [existing host memmove substitute; Bionic copy body not executed]
0x1347a4 LSL  X26,X28,#3      original source scratch byte count 32
0x1347a8 ADD  X2,SP,#0x30     sorting temporary scratch stack pointer
0x1347ac ADD  X1,X25,X26     scratch buffer end
0x1347b0 MOV  X0,X25         scratch buffer begin
0x1347b4 BL   #0x3cedb0      STOP: original four-pointer sort unexecuted
```

The probe checks the exact **11 original source-PC entries** and original import boundaries, capturing the 32-byte allocator request **before** its imported hook (which may already change X0), the source memmove arguments and byte-exact output. It requires a new 16-byte-aligned 32-byte allocation whose bytes equal the four original source-written caller parameter pointers at `SP+0x2b0`. At the sort boundary the native ABI must have `X25=scratch`, `X28=4`, `X26=32`, `X0=scratch`, `X1=scratch+32`, `X2=SP-0xd0+0x30`. The destination memory must be populated by the declared VM copy shim called via original ARM64 `BL`, not by the checkpoint489 observer. Preserve first residual and four original parameter owners/tree nodes, PImpl, first black cost/Huber loss ownership trees, second 56-byte cost owner, 16-byte parameter sizes, 24-byte HuberLoss, 40-byte cost data, original second matcher row, source camera/provider snapshots and argument-pointer array. The native observer records and rejects any unexpected writes to those protected ranges.

This is **not** a claim of original Bionic `malloc` or `memmove` body parity, second residual registration, completed 86-point registration, numerical Ceres solver execution, camera exposure/brightness normalization, blending, or panorama pixel equality.

## Public-only validation gate

Use **public `Persie0/Playground` GitHub Actions**, never private repo Actions. Pin a read-only exact `Persie0/decompile` source SHA checkout with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`; verify original GCam APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ARM64 ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, original import `free` ELF provenance, compilation and full native 474–489 chain. Remove original proprietary binaries before source-only diagnostic upload. Merge research only after native CI succeeds.

**Next checkpoint490:** source-execute `0x1347b4 BL #0x3cedb0` through the exact four-item original short-sort jump table on this second-residual state, proving sorted native scratch pointer order and returning to the distinct-pointers gate, before further Ceres ownership changes.


## Verified original-native result — 20 November 2026

[Public Playground run #44759648877](https://github.com/Persie0/Playground/actions/runs/44759648877) **PASSED every stage** using read-only exact research commit `df3a93b361fc01917ec7985f3aadbf7d3cf908ce`. It verified original GCam 8.8.225 APK and ARM64 ELF hashes, Python compilation, independent original `free` ELF import identity, the complete source-native Ceres predecessor chain 474–488, second Ceres scratch/copy and unchanged first residual, removed original APK/ELF files, and uploaded only source diagnostics. GitHub Actions ran **only in public `Persie0/Playground`**, never private repos.

Original GCam ARM64 executed all **ten instructions before the next sort call** and stopped at the eleventh PC `0x1347b4`. Genuine source call at `0x13478c BL #0x3f19f4` requested exactly **32 bytes** (source X0=`0x20`). The inherited mapped host allocator returned the new pointer **`0x7829e130`**. At the import PC, X0 already contained that **result pointer**, not the original requested allocation size — checkpoint489 records both observations separately.

The native caller then executed `0x1347a0 BL #0x3fbb60` with actual source memmove arguments:

```text
X0 destination = 0x7829e130
X1 source      = 0x7100f2b0
X2 byte count  = 0x20  (32 bytes)
```

The destination was populated by the existing declared **host imported-memmove implementation**, invoked through original source ARM64. Source and destination were byte-identical, with four little-endian pointer values:

```text
0x780adc20   original camera parameter pointer A
0x780adc40   original camera parameter pointer B
0x7100f4b0   original stack parameter pointer C
0x7100f4a8   original stack parameter pointer D

32-byte hex:
20dc0a780000000040dc0a7800000000b0f4007100000000a8f4007100000000

SHA256:
4ff97ba9ab66f6ec4360c0205e6942904966521c9dfa2744adbbb6d3bae8855d
```

The complete original source instruction-entry list was:

```text
0x13478c  allocation BL
0x134790  MOV X1,X23
0x134794  MOV X2,X26
0x134798  MOV X25,X0
0x13479c  UBFX X28,X27,#2,#61
0x1347a0  imported memmove BL
0x1347a4  LSL X26,X28,#3
0x1347a8  ADD X2,SP,#0x30
0x1347ac  ADD X1,X25,X26
0x1347b0  MOV X0,X25
0x1347b4  STOP before original sort BL #0x3cedb0
```

The live stop ABI was: X25/X0=`0x7829e130`, X1=`0x7829e150`, X2=`0x7100ef60`, X28=4, X26=32, and PC=`0x1347b4`. **Protected-region writes were empty.** Original Ceres PImpl, first 48-byte cost and Huber ownership nodes/trees (black/count 1), four previously registered parameter owners/native tree nodes and first residual/vector, original second row, second 56-byte cost owner, 16-byte size array, 24-byte HuberLoss, 40-byte numerical cost payload, original source camera/provider data and parameter-pointer array all remained unchanged.

**Next checkpoint490:** execute source `0x1347b4 BL #0x3cedb0` and exact original four-element sorter/jump table `0x3cf0e0` to its return at `0x1347b8`, proving sorted pointer order without entering the subsequent duplicate-pointer or parameter-owner branches. Earlier checkpoint457 verified this on the first-point path, not on this continuous second-residual path. A second residual has not been inserted. Full native Bionic malloc/memmove/free implementation parity, complete 86-observation residual registration, Ceres optimization, exposure matching, blending and panorama pixel parity remain unverified.
