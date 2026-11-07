# Checkpoint 341 — source-original triangle-candidate to pair-record index transfer

## New independently source-executed result

The checksum-pinned original Google Camera 8.8.225.510547499.09
ARM64 `liblightcycle.so` SHA256 is
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

[Public Playground run #42315860539](https://github.com/Persie0/Playground/actions/runs/42315860539)
**PASSED 18/18 original ARM64 bounded dynamic transfer cases
and nine exact source instruction pins.**
[Earlier static original scan #42315079441](https://github.com/Persie0/Playground/actions/runs/42315079441)
**PASSED the complete 545-instruction disassembly** of
`0x3172a4–0x317b28`, including the 148-instruction missing
`0x317574–0x3177c4` handoff region.

The exact unmodified original ARM64 instructions execute
with synthetic candidate triangle indices, the graph's 12-byte
**pair-record index** triplets, and **per-pair minimum f32
scores**, plus a threshold supplied via S8. Only imported
malloc/free/memcpy are test shims. No real images, native
feature matcher, full graph partition, Android Bionic libm
or pixels are used.

### What the bounded original source actually does

- At `0x317574`, loads the candidate triangle vector begin.
- At `0x3175b0`, reads **one triangle index**, then at
  `0x3175c0` addresses its 12-byte triplet in `X27`.
- `0x3175c4`, `0x3175f4`, and `0x3176e0` load each
  **signed 32-bit pair-record index** from that triplet.
- For each pair index the original code loads its **minimum
  binary32 per-pair score** and compares against S8.
- A pair index is retained only when its score is
  **strictly greater** than threshold. Equality is not accepted.
  The index order follows the original triplet.
- When the three pair scores are below or equal to threshold,
  this bounded execution exits at `0x317a18`.
  No candidate triangles exits at `0x317a34`.
  Otherwise the transfer reaches `0x3177c4`.

**CRITICAL:** This bounded path processes the **first candidate
triangle** and stops at `0x3177c4`. When two candidate
triangle indices are provided, the source result contains
only qualifying indices from the first triangle **in this
execution window**. The earlier test initially expected
both and correctly failed; the expectation was corrected
without altering any original instructions.
This proves neither that the full caller never processes
other triangles nor the behavior of the continuation.
The full graph partitioner is **not executed to completion**.

The 18 original cases cover zero candidates, zero to three
retained pair IDs, all three source positions and pairs,
reversed triplets, multi-candidate ordering, duplicate
topologies, near-threshold binary32 edge cases, ±0 and
noncontiguous pair indices. No production source node
aliasing is assumed.

### Source assets

- `scan_original_partition_index_transfer.py` scans and
  checksum-pins the original complete graph region.
- `native_original_index_transfer.py` source-executes
  the bounded one-candidate handoff and asserts the
  original memory result against an independent expected
  index list.
- Original non-proprietary JSON / text evidence is attached
  to public Playground run #42315860539.
- The app's `src/native_graph_index_transfer.rs`
  models this **bounded** source contract with guarded
  indices and finite f32 inputs, and
  `tests/fixtures/native_original_index_transfer_341.json`
  records the 18 original outcomes.

## Why this is important

Checkpoint337 builds original graph `+0x30` 12-byte
**pair-record-index** triplets and a separate `+0x48`
12-byte **image-vertex-index** triplet vector.
Checkpoint335 / 336 produce candidate *triangle* indices
and per-*pair* minimum f32 scores from the `+0x30`
record-index triplets. Checkpoint334's max-count cohort
and score winner need candidate *pair-record* indices.
Checkpoint341 establishes the missing first-candidate
conversion between those two domains, including strict
per-pair score filtering.

Never feed image-vertex indices into the pair-record winner
or assume the source-generated triangle index itself is a
pair record index. This new stage is deliberately not
connected to live calibration or stitching.

## Next unverified parity work

1. Execute the **complete** `0x3172a4` parent graph flow
   on original source memory joining preparation, score,
   all candidate iterations, index transfer, max-degree
   selection and status writer; verify true non-synthetic
   membership and branch cleanup.
2. Resolve the distinct FOV collector all-zero status gate
   against original AddImage status 5 / graph status 6.
3. Verify original `+0x110` auxiliary ordered-tree producer
   and reuse of nonempty destination trees.
4. Original Bionic RNG and libm, real image-backed
   AddImage/refit, calibration, seams, and actual device pixels.

**No 1:1 device/pixel parity claim.** All Actions exclusively
use public `Persie0/Playground` with SHA-pinned private
read-only checkouts and
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
The source original APK/ELF are never committed or uploaded.
