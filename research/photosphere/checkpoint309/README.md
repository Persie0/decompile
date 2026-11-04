# Checkpoint 309 — source-executed LineAligner geometry-entry comparisons

## Fixed original binary and control-flow boundary

Google Camera 8.8.225.510547499.09 original ARM64
`liblightcycle.so`, SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Checkpoint308 established the continuous original random candidate
selection, source-mask test (`mask == 0xc8`) and retry loop.
This checkpoint advances the true mask-eligible path from
`0x31399c` through two **signed 32-bit pair comparisons**:

| Original ARM64 | Data source | Other operand | Mismatch target |
| --- | --- | --- | --- |
| `0x3139a0..ac` | `ldrsw [ptr+8]`, `ptr=[sp+0x148]` | `ldrsw [sp+0xf4]` | `0x314428` |
| `0x3139b0..bc` | `ldrsw [ptr+0xc]` | `ldrsw [sp+0xf0]` | `0x314458` |

If both comparisons match, the original proceeds to
`0x3139c0` for the remaining line geometry. The first
mismatch stops the comparison before reading the second pair.

Importantly, **neither mismatch is the normal candidate
rejection/retry branch** at `0x3140b0`:
the first enters a diagnostic formatting branch at
`0x314428` with subsequent diagnostic code **`0x90` (144)**,
the second enters `0x314458` with **`0x91` (145)**.
Both eventually branch to a shared diagnostic handler at
`0x3144f0` (which calls `0x3b7378`).
The source disassembly does **not** establish whether that
handler throws, logs, aborts, or returns. No mismatch path is
misclassified as a random-line retry.

## Actual original machine-code execution

`native_original_geometry_entry.py` executes the original
unmodified nine ARM64 instructions at `0x31399c–0x3139bc`
on **14** controlled reference/selected signed-word pairs,
stopping at the original first-diagnostic,
second-diagnostic or continue-geometry PC **before** executing
either diagnostic handler or the remaining geometry.

Cases cover both equal, first-only mismatch, second-only
mismatch, both differing (first mismatch wins), zero,
negative values, `INT_MIN`, `INT_MAX` and asymmetric
stack-field values. For each, the script saves the actual
original PC trace and original W0/W1 low 32-bit operands.
Original memory addressing/loads, sign extension, `cmp w0,w1`
and `b.ne` all execute unmodified.

`verify_original_geometry_entry.py` additionally pins **18
exact ARM64 instructions** covering both comparison branches,
the diagnostic `0x90/0x91` code assignments, common handler
branch and the original `.eh_frame` function owner
`0x31367c–0x3145c8` (8,546 FDEs).

The companion PhotosphereCleanroom Rust isolated helper
`native_line_geometry_entry_branch` compares the same two
signed words in the same priority, returns an explicit
**diagnostic-or-continue** enum (not a generic reject), and is
tested against a freshly source-executed exact original JSON
oracle in public `Playground` Actions.

The original parameter meanings are named by **register,
struct and stack provenance**, not speculatively identified as
image dimensions or coordinates. We have not traced their
actual values from production capture.

## Remaining work

The native geometry after `0x3139c0`, the diagnostic
handler behavior, Ceres `srand` reachability, original Bionic
process-global RNG state and interleaving, camera
calibration/correction, seam provenance and output image pixel
identity are **not established**. No physical device was used.
The helper is isolated and does not change production capture
or stitching.

**All GitHub Actions exclusively in public
`Persie0/Playground`**. Read-only private checkouts use
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
No private repository Actions were triggered.
