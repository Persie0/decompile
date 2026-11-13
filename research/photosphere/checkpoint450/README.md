# Photo Sphere checkpoint450 — source-native point vtable and parameter-block-size wiring

## Evidence

Original GCam 8.8.225 ARM64 checksum-pinned ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`.

Checkpoint448 [public Playground original native run #43359764211](https://github.com/Persie0/Playground/actions/runs/43359764211) ran the original 56-byte point owner allocation and native `0x12e2fc` constructor for five source-native matcher-owned status0 pairs (28-byte observations per six pair records `[25,15,16,11,0,19]`, 86 total). The status2 pair was skipped, all five original 40-byte cost-data payloads and HuberLoss(35) native objects were preserved. Checkpoint449 [public original source scan #43360715856](https://github.com/Persie0/Playground/actions/runs/43360715856) identified a stack pointer dependency before cost function wiring.

The [public checkpoint450 source opcode scan #43361407585](https://github.com/Persie0/Playground/actions/runs/43361407585) **PASSED** original APK/ELF hash pins and recovered the exact original ARM64 producer sequence. The bounded native probe additionally executes the nonempty-pair branch using a source-owned six-pair vector pointer supplied at the test-controlled entry:

```text
0x128ab8  ldp  x21,x8,[x25]        native source pair cursor
0x128ac0  cmp  x8,x21
0x128ac4  b.eq #0x12920c         empty source matcher pair branch
0x128ac8  adrp x8,#0x412000
0x128acc  adrp x10,#0x412000
0x128ad0  adrp x9,#0x62000
0x128ae0  ldr  x8,[x8,#0x178]   original ELF/loader pointer table 0x412178
0x128ae4  ldr  x10,[x10,#0x180] original ELF/loader pointer table 0x412180
0x128aec  ldr  q0,[x9,#0xf0]   original 16-byte template at 0x620f0
0x128af0  add  x8,x8,#0x10
0x128af4  str  q0,[sp,#0x50]   original native template bytes
0x128af8  str  x8,[sp,#0x48]   source pointer table A +0x10
0x128afc  add  x8,x10,#0x10
0x128b00  str  x8,[sp,#0x40]   source pointer table B +0x10
0x128b04  b    #0x128b28      STOP before branch to source matcher pairs
```

Original consumer after checkpoint448's bounded stop:

```text
0x128e90  ldr  x8,[sp,#0x40]
0x128e94  mov  w0,#0x10
0x128e98  str  x8,[x28]        source-selected cost vtable
0x128e9c  mov  w8,#2
0x128ea0  str  w8,[x28,#0x20]  two residual scalars
0x128ea4  bl   #0x3f19f4     source 16-byte parameter-block-size buffer allocation
0x128ea8  mov  x29,x0
0x128eac  ldr  x0,[x28,#8]   still null after bare ctor
0x128eb0  ldr  q0,[sp,#0x50]
0x128eb4  str  q0,[x29]      original 16-byte parameter-block-size template
0x128eb8  cbz  x0,#0x128db4 STOP BEFORE executing branch/further registration
```

## New bounded native test

Opt in with `PHOTOSPHERE_THIRD_SHIFT407=2 PHOTOSPHERE_FOURTH_WIRING450=1`. It implies all native source stages through checkpoint448 and preserves the earlier source graph/postgraph/FOV checks in the **same four-image original ARM64 VM**.

Before entering the five source-owned matcher pair's native getter/point path, supply the genuine source six-pair vector-owner pointer `X25` and original provider pointer `X24` at the bounded test entry, then execute original `0x128ab8..0x128b00` native ARM64 *on the same already allocated test solver stack*. The original `0x128ac4` nonempty-pair branch is **actually executed and must naturally fall through** using the six-pair header. There are **no host writes to SP+0x20/0x28/0x40/0x48/0x50**. Assert original native instruction PC sequence, compare GCam-produced stack pointers with values read from the source original runtime pointer table `0x412178` / `0x412180` plus 16, compare GCam-produced 16-byte SIMD parameter stack slot with the source ELF 16-byte template at `0x620f0`. Stop before the source branch `0x128b04`.

Then run original matched source-owned five-pair point setup, unpatched W0 source options selector, native original HuberLoss(35) factory, native 40-byte observation cost-data write, and native 56-byte owner constructor as in checkpoints 443–448. At original stop `0x128e90`, continue native `0x128e90..0x128eb4` on the **same CPU state**; stop **before executing `0x128eb8`**, avoiding any unverified Ceres Problem registration or residual-body loop. Verify that each native original owner vtable at `+0` equals the original source `SP+0x40` pointer, residual dimension `+0x20` equals 2, original 16-byte native malloc return `X29` owns the exact source-written `SP+0x50` template, and original source-owned Huber/40-byte cost data/28-byte point rows and cameras/FOV bytes remain untouched.

**Bounded ABI/control-flow seams**: The source `0x128ac4` nonempty-graph branch **is executed and verified**, but its entry `0x128ab8` is still a bounded test-controlled join with test-supplied **source-owning `X25` six-pair vector pointer** and **`X24` model-provider pointer**. The source options `X2` input into original solver prologue and the source sample-table pointer remain test-supplied inter-window joins. The original `sin` import uses a host substitute and source malloc uses the fixture's mapped allocator. This does **not** demonstrate full natural `SessionImpl::Flush`, complete original Ceres Problem registration, numerical residual evaluation, optimization, or device image output. Stop if source stack/GOT values or any pair-row integrity differ.

All Actions must run **only in public `Persie0/Playground`** using a read-only exact-SHA private decompile checkout with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. Delete proprietary APK/ELF before source-only artifacts. No private Actions.

## Next frontier

Recover the **natural original `X24` provider and `X25` pair-vector owner initialization** before `0x128ab8` to remove the test-controlled entry seam. After `0x128eb8`, determine the source-native branch/loop behavior at `0x128db4` and actual size-vector ownership before attempting Ceres Problem residual registration or numerical point evaluation. No production PhotosphereRust behavior should be inferred without the device-level complete optimizer and image output.


## Verified native execution — 13 November 2026

The full original GCam four-image source-native run [public Playground #43363445485](https://github.com/Persie0/Playground/actions/runs/43363445485) **PASSED** after the minimal missing `UC_ARM64_REG_X29` observation-register import was added. The initial [public run #43362380205](https://github.com/Persie0/Playground/actions/runs/43362380205) had already executed original native code to the intended stop `0x128eb8` for the first accepted pair, but its receipt check failed on that missing Python register symbol. Public [PR #56](https://github.com/Persie0/Playground/pull/56) repinned the one-line fix; there were no private repository Actions.

The passing run confirms:

| Original matcher pair | Native status | Original 28-byte observations | Point cost owner vtable and size buffer |
| --- | ---: | ---: | --- |
| `0→1` | 0 | 25 | Native original wiring passed |
| `0→2` | 0 | 15 | Native original wiring passed |
| `1→2` | 0 | 16 | Native original wiring passed |
| `0→3` | 0 | 11 | Native original wiring passed |
| `1→3` | 2 | 0 | Skipped |
| `2→3` | 0 | 19 | Native original wiring passed |

The original source pair-vector header was read by native `0x128ab8` and original `0x128ac4` nonempty branch was naturally **not taken**; the input `X25` vector-owner pointer was test-supplied but pointed to the genuine six-pair matcher vector. The original native source pointer table yielded the owner vtable **`0x3fe0b8`** and the original native producer `0x128af4` wrote a 16-byte rodata value to `SP+0x50`.

**New semantic identification**: Original 16-byte rodata template bytes are `04000000040000000200000001000000`, exactly four little-endian uint32 values **`[4,4,2,1]`**. They are **parameter-block sizes**, not runtime parameter pointers. This corrects the provisional `parameter-pointer` language of checkpoint449. The native source code allocates a new 16-byte size buffer through `0x128ea4 BL 0x3f19f4`, loads that 16-byte template from `SP+0x50`, and copies the four source-authored size values into native malloc-owned `X29`. GCam also overwrites the bare cost owner's `+0` vtable pointer with **`0x3fe0b8`** and writes the **two-scalar residual dimension** `2` at owner offset `+0x20`. The five actual native paths all reached **`0x128eb8`** and stopped **before executing** its conditional branch.

The 86 original source matcher 28-byte point rows, 5 native HuberLoss(35) objects, 5 prior 40-byte point-data payloads, 5 native 56-byte owner allocations, native camera/provider headers, 15 camera getter calls and 4 original FOV vector copies remained verified. All 6 original native statuses remained `[0,0,0,0,2,0]`. Checkpoint450 **does not execute Ceres Problem registration, all 86 point residual cost-owner creations, any numerical residuals or complete Ceres solve**. The original Bionic `sin` import remains host-substituted, the source options X2 and sample-table pointers are controlled joins, and complete device pixel/photo sphere parity remains open.
