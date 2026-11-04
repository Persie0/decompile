# Checkpoint 316 — two direct callsites and secondary 0x96 mask gate

Original Google Camera 8.8.225.510547499.09 ARM64 `liblightcycle.so`,
SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Complete original direct BL scan

`scan_original_line_bin_callers.py` disassembles the complete original
executable `.text` (800,909 ARM64 instructions) and finds **two**
statically encoded `BL 0x3145c8` callsites:

| Original BL PC | Original unwind owner | Preceding observed input gate | Output descriptors |
| --- | --- | --- | --- |
| `0x3139fc` | `0x31367c–0x3145c8` | selected mask byte `0xc8` at `0x313998`, plus signed-geometry comparisons | `sp+0x1b8` bin, `sp+0x1a0` mapped |
| `0x314294` | `0x31367c–0x3145c8` | selected mask byte `0x96` at `0x314250` | `sp+0x1a0` bin, `sp+0x188` mapped |

Original instructions before each BL clear both output `std::vector<int32_t>`
descriptors with zero begin/end/cap pointers. They use the **same**
source-original angular/affine line-bin helper, but with different
caller-provided coordinates, mask-gate conditions and output storage.

These are **all statically encoded direct BL callsites** into the
target from original `.text`, **not a proof that no indirect BLR
dispatch exists**. The two callsites share the same original
`.eh_frame` function owner. Only original source disassembly supports
these statements, not observed device execution of a full alignment.

## Original ARM64 secondary mask execution

`native_original_secondary_mask_gate.py` starts at **original**
`0x314230` (candidate packed x/y address derivation), and executes the
entire unmodified original signed-coordinate/stride byte lookup:

```asm
0x314238  ldpsw x19, x8, [x24]     // signed x and y
0x314240  ldrsw x9, [x9, #0x14]   // signed row stride
0x314248  madd x21, x9, x8, x10   // row = base + stride * y
0x31424c  ldrb w9, [x21, x19]     // selected byte at row + x
0x314250  cmp w9, #0x96
0x314254  b.ne #0x314218          // reject -> continue candidate loop
```

If equal to **150** (`0x96`), the original falls through to
`0x314258`, immediately before configuring the second line-bin helper
call. If unequal, it branches to `0x314218`.

18 source-native synthetic scenarios are executed to these original
branch exits. Test cases cover primary mask value `0xc8` (correctly
*rejected* by this second gate), `0`, `149`, `150`, `151`, `255`,
positive/negative coordinates and positive/negative signed row strides.
The native oracle includes the exact executed instruction PCs, address
offsets, loaded byte values and branch results.

## Scope and integration

The companion PhotosphereCleanroom
`native_line_secondary_mask_precheck` is an **isolated,
bounds-checked Rust model** of the confirmed original arithmetic and
byte gate. Original code executes under Unicorn with synthetic RAM; no
full original caller, original subsequent vector consumption, actual
Bionic `rand`, captured mask, camera calibration, seam ownership or
real final pixels were executed in these tests.

The two original output-descriptor layouts should be reconciled with
the Rust production alignment pipeline **before** trying to wire this
helper into live stitching. Full 1:1 Photo Sphere parity is not claimed.

Validation GitHub Actions run only in public `Persie0/Playground`,
using read-only private source checkouts with
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
