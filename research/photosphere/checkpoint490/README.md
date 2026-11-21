# Photo Sphere checkpoint490 — original four-pointer sorting on the continuous second Ceres residual

Checkpoint489 passed [public Playground run #44759648877](https://github.com/Persie0/Playground/actions/runs/44759648877). The original GCam 8.8.225 ARM64 **second** `AddResidualBlock` entry has reached `0x1347b4 BL #0x3cedb0` on the same source-native VM already containing the **first genuinely registered residual** and its four parameter owners. The second point's 56-byte cost owner, 24-byte HuberLoss(35), 40-byte numerical cost data and four owner size fields `[4,4,2,1]` have been constructed by original ARM64. Checkpoint489 executed the original 32-byte scratch allocation and imported memmove caller using explicitly declared host import shims, producing these original parameter-pointer words in scratch `0x7829e130`:

```text
0x780adc20  original camera parameter block A
0x780adc40  original camera parameter block B
0x7100f4b0  native stack parameter block C
0x7100f4a8  native stack parameter block D
```

## Checkpoint490 bounded native experiment

`live_second_residual_four_pointer_sort.py` executes the **original** `0x1347b4 BL #0x3cedb0` source ARM64 sorter, including native `PACIASP`/post-sort `AUTIASP` and `RET`, its small-span conditional branch `0x3cedf4`, original read-only jump-table `0x917f4` (bytes `969600081226`) and original four-element dispatch target `0x3cf0e0`. It stops **before** the original caller instruction at `0x1347b8`, so duplicate-pointer checking and any Ceres parameter-owner lookup are not executed.

This same native sort entry and rodata dispatch were independently source-executed on an earlier **first-residual** fixture in [checkpoint457](../checkpoint457/README.md). Checkpoint490 requires that evidence to hold on the new, continuous second-residual native state with a pre-existing Ceres Problem/first residual, without patching any source registers, sort data, or memory.

At the original call, native ABI must be `X0=0x7829e130` scratch beginning, `X1=0x7829e150` scratch end, `X2=SP-0xa0` temporary sort area, `X25=source scratch`, `X26=32`, `X28=4`, and the existing PImpl/second cost/loss/parameter argument registers must remain consistent. Original small-array count test must read **4**, the native jump dispatch must select **`0x3cf0e0`** rather than the five-element branch `0x3cf130`, and original Ceres sorter must yield the following ascending pointer order:

```text
0x7100f4a8  original native stack parameter block D
0x7100f4b0  original native stack parameter block C
0x780adc20  original camera parameter block A
0x780adc40  original camera parameter block B
```

The observer records every native source PC (bounded to 300 instructions and verified original function windows), real original sorter source instructions, writes to the new scratch and temporary call-frame stack, actual rodata jump bytes, input/output SHA256, and the sort return PC. It allows source sorting writes only to that scratch buffer and the sorter/Ceres call frame, never to previously registered state. The 192-byte original Ceres PImpl, first native cost/loss black ownership nodes/trees (count=1), first residual/vector, four parameter owners, second cost owner, HuberLoss, original second point cost data/row, caller parameter pointer array, source Problem wrapper and camera/provider predecessor snapshots must remain bit-identical. The sorter is original native ARM64, **not** a host-substituted sort implementation; the earlier `malloc` and `memmove` remain host-substituted, and Android Bionic allocator/copy parity is not claimed.

The checkpoint489 caller receipt's *historical* byte-copy output is now frozen at `0x1347b4` **before checkpoint490 overwrites the scratch order**; otherwise the new native sorting would silently change checkpoint489's already-proven receipt. No original native state is patched by this bookkeeping fix.

## Validation

Use public `Persie0/Playground` Actions **only**, with read-only exact-SHA checkout of private `Persie0/decompile` using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`; never private repo Actions. Pin original GCam 8.8.225 APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ARM64 `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Verify original ELF `free` relocation identity, Python compilation, full 474–490 source-native chain, exact sorted bytes and protected Ceres state. Remove proprietary APK/ELF before source-only artifact upload. Merge research only after the exact executable SHA has passed this public-native test.

**Next checkpoint491:** continue at `0x1347b8` through original three adjacent distinct-pointer checks, and stop before the original `free` import/parameter-owner lookup boundary. A successfully sorted scratch array is **not** evidence the second Ceres residual has been registered. Complete residual insertion, Ceres solver numerics, exposure/brightness normalization, stitching and panorama pixel parity remain unverified.


## Verified original ARM64 result — 21 November 2026

[Public Playground run #44852334913](https://github.com/Persie0/Playground/actions/runs/44852334913) **PASSED every stage**, using read-only exact executable private research source commit `34bf3fcc5a788fdfdc7b00e4eaa4e7d6262e2f68`. It verified the original GCam APK/ARM64 ELF SHA256s, Python compilation, original ELF `free` import identity, the continuous native Ceres predecessor chain 474–489, this second residual's original short-sort path, protected-state invariants, deletion of proprietary binaries and source-only diagnostic artifact. All Actions ran **only in the public `Playground` repo**; no private-repository Actions.

The original ARM64 sorter executed **69 source instructions** and reached its **70th entry-PC** at `0x1347b8`, where execution stopped *before* the original duplicate-pointer check. The trace began:

```text
0x1347b4 BL      #0x3cedb0
0x3cedb0 PACIASP
0x3cedb4 ... source sort prologue
...
0x3cedf4 B.LS    #0x3cf080     four-item small-span path taken
0x3cf080 ADRP    X9,#0x91000
...
0x3cf094 BR      X10           original X10=0x3cf0e0
0x3cf0e0 BTI     J
...
0x3cf2f0 BTI     J              source sort epilogue
...
0x3cf308 AUTIASP
0x3cf30c RET
0x1347b8 [STOP; original caller CBZ X26,#0x1347e4 unexecuted]
```

Original source rodata at `0x917f4` matched the exact six-byte table `969600081226`, and the original source dispatch chose `0x3cf0e0` for count 4, **not** the five-item branch `0x3cf130`. Original source pointer ordering was:

```text
Unsorted:                    Native sorted:
0x780adc20                  0x7100f4a8
0x780adc40                  0x7100f4b0
0x7100f4b0                  0x780adc20
0x7100f4a8                  0x780adc40
```

The unsorted 32-byte scratch SHA256 was `4ff97ba9ab66f6ec4360c0205e6942904966521c9dfa2744adbbb6d3bae8855d`. The original source wrote sorted bytes `a8f4007100000000b0f400710000000020dc0a780000000040dc0a7800000000` to scratch `0x7829e130`, with sorted SHA256 `c54173a0bd2ff74bcab1c100387737678bfa418e51c72484ba45e11f47e71ca1`.

Original ARM64 performed exactly **10 writes to scratch**, at `0x3cf1c4,0x3cf1c8,0x3cf1d4,0x3cf1d8,0x3cf210,0x3cf214,0x3cf22c` (twice), and `0x3cf238` (twice), plus **10 native call-frame writes** from its source prologue, for 20 observed writes overall. These native writes were confined to the owned second scratch allocation and native sorter stack frame. **Protected-memory writes: zero**. All previously source-constructed first residual/vector, Ceres PImpl, four registered parameter owners/tree nodes, black cost/Huber ownership trees (each count 1), original caller parameter-pointer array, second HuberLoss(35), second 56-byte cost owner and 40-byte numeric data, matcher row and camera/provider predecessors remained byte-identical. The Ceres sorter's stack pointer was restored before returning to `0x1347b8`.

**Next checkpoint491:** resume at original `0x1347b8` through the three source-native adjacent sorted-argument duplicate checks, with the same original 32-byte scratch buffer and the already registered first residual. Identify/stop at the next source imported `free` boundary before any new memory lifetime substitution. Earlier [checkpoint458](../checkpoint458/README.md) verified that sequence on the first-point fixture; continuous second-registration behavior remains to be verified. The original sorted array is not proof of second residual insertion; Android Bionic allocator/free/memmove bodies, complete repeated residual registration, native Ceres optimizer, exposure/brightness normalization, blending and panorama pixel equality are not yet verified.
