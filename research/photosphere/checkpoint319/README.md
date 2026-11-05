# Checkpoint 319 — LineFinder empty-bin diagnostic severity and conditional return

Google Camera 8.8.225.510547499.09 original ARM64 `liblightcycle.so`,
SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Checkpoint318 identified the original line-finder diagnostic at
`0x3142f0`: source string
`Trying to unaccumulate from an already empty bin, for pt: `
from `cityblock/portable/vision/image_features/line_finder.cc` line **445**.
The original loop reaches it on a signed counter underflow
(see checkpoint317's unmodified ARM64 `SUBS/B.LT` and memory tests).

## Callee source provenance

`scan_original_diagnostic_callees.py` disassembles **579 source
ARM64 instructions across 11 original `.eh_frame` function bodies**,
covering the four diagnostic calls and their immediate logging helpers.

Important details:

- Diagnostic source `0x314300` supplies `W3=1` to
  `BL 0x3b69a4`.
- Original `0x3b69a4` preserves `W3` as `W19` and passes it to
  `0x3b6674`, whose `0x3b66d8` copies `W3` to `W22`.
- The original `0x3b6784–0x3b67a8` sequence normalizes the
  signed severity before storing `[log_message+0x28]`.
- Original `0x3b6b58` has a conditional write call and a genuine
  `RET` at `0x3b6b9c`; writer `0x3b6ba0` also has a `RET`
  at `0x3b6ce0`.
- In that writer, the original `0x3b6c74–0x3b6c7c` compares the
  stored severity with **3**, and takes a different branch for every
  other value. A special call chain from `0x3b6c80` is therefore
  not reached for original severity **1**.
- The nested writer still calls further helpers, including
  `0x3f7670` on a special conditional branch. We have not
  executed the actual Android logger or established every nested
  helper's termination/exception semantics.

`native_original_diagnostic_severity.py` source-executes the
original severity normalization and fatal-level comparison for
**8** synthetic signed severity inputs, including the actual value
`1`. The actual diagnostic maps **1 → 1** and bypasses the
special **level-3** branch. This is narrower than a proof that
logging always returns.

## Conditional original loop resumption

The source ARM64 diagnostic wrapper contains the actual original
`0x314334 ldp x0,x8,[sp,#0x1a0]` and
`0x314338 b #0x3142dc` after the logging calls. If **all four
logger callees return normally**, the counter loop advances and can
process later bin pairs.

`native_original_diagnostic_returning.py` source-executes the
original unmodified counter loop **and diagnostic wrapper**
(`0x314298–0x31433c`) with only the **four logging function
entries** substituted by RET-only test shims:

- `0x3b69a4` (diagnostic construction),
- `0x3b6e30` (message append),
- `0x3148b8` (point formatter),
- `0x3b6b58` (logging finalization).

Nine original machine-code scenarios exercise zero, negative,
`INT_MIN`, duplicate, multiple and late empty-bin diagnostics;
**11 diagnostic entries and 8 successful counter decrements**.
All nine follow the original `0x3142dc` loop-increment path
and end at `0x314340` cleanup. Memory results preserve writes,
skip failing decrements and allow later valid pairs to proceed.

**Important limitation:** the RET shims create the test
condition; they are **not** a measurement of actual
`liblightcycle.so` logging completion. The source evidence
proves a conditional continuation path and absence of the
special level-3 branch for the original severity-1 message.
It does **not** prove all nested helpers return on a device
or that an exceptional logger state cannot terminate.

The companion Rust code models **both boundaries**:
checkpoint317 stops at the first original diagnostic entry,
and checkpoint319 separately models the original continuation
**assuming the diagnostic calls return**. The implementation
is isolated and never wired into production stitching.
Camera/mask provenance, Android Bionic logging/allocator state,
complete caller, seams and pixel identity remain unverified.

All GitHub Actions validation executes exclusively in public
`Persie0/Playground` with private read-only checkouts using
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
