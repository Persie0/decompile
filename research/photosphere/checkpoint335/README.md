# Checkpoint 335 — original triangle-candidate pass, degree counts and per-vertex minimum scores

## Original ARM64 execution

Original Google Camera 8.8.225.510547499.09 ARM64
`liblightcycle.so` SHA-256:
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

[Public Playground original ARM64 run #42253211595](https://github.com/Persie0/Playground/actions/runs/42253211595)
passed **23 source-executed cases and 15 exact opcode pins**.

The source-oracle script
`research/photosphere/checkpoint335/native_original_triplet_candidates.py`
executes the unchanged original ARM64 instructions
`0x3173c8–0x317574` (nonempty native triangle vector)
or stops at original `0x317a30` on the empty-vector
branch. The original triangle rows are signed-i32
triplets with a **12-byte stride**.

Synthetic experiment inputs:

- The already-constructed original triangle-index vector
  (`estimator+0xf8` graph object's `+0x30` member);
- Number of graph vertices (= 128-byte input pair-record
  count, each index refers to a graph vertex);
- Per-triangle IEEE754 binary32 score returned by a
  **test-only stub at original scorer `0x318084`**;
- Graph score threshold supplied in original `S8`;
- External allocation, free and memcpy service stubs.

Actual original instructions perform all threshold
comparisons, C++ vector growth/copy, writes to the
candidate triangle-index vector, per-vertex signed
W32 count increments and per-vertex score updates.

### Exact verified source rules

| Original behavior | Verified output |
| --- | --- |
| `0x317428` score call | Called once for every input triangle, with its original sequential index |
| `0x317430` / `0x317434` | Accept when **score strictly greater than threshold** |
| `0x317440` / `0x3174ac` | Append accepted **triangle index**, in source order; 4-byte i32 vector |
| `0x3174e8–0x317520` | Add 1 to **each of the three vertex counts** for accepted triangle, including repeated vertices |
| `0x317524–0x3173fc` | Update per-vertex **minimum binary32 score** for ALL triangles, accepted or rejected |
| Untouched vertices | Count remains 0; score remains sentinel **−1.0f** |

Original vertex-score sentinel handling is nuanced:
a value below −0.5f is considered uninitialized
and replaced by the next score. Otherwise a new
score replaces the incumbent only when strictly less.
The 23 native fixture cases all use nonnegative scores;
unusual negative-input behavior is inferred from
the original comparison instructions but not included
in the source-executed fixture corpus.

For an example with two overlapping triangles with
scores 0.8 and 0.2 and threshold 0.5, the **first
triangle** is the only accepted candidate; the second
nevertheless decreases the minimum score on its
vertices. This matters to the next graph-candidate
filtering step.

The native outer helper `0x3172c8` rejects negative
thresholds; this bounded test starts later and does
not execute that outer check.

### Tested coverage

23 cases include: empty input, score exactly equal
to threshold, scores below/above threshold,
negative/positive signed triangle vertex order
(reversed but valid indices), overlapping/disjoint
triangles, repeated vertex indices within one
triangle, unused vertices, same-score ties, and
multiple candidate-vector reallocations of 4, 8,
16 and 32 bytes.

The original run verifies the **exact native
candidate-index list, per-vertex degree list,
binary32 minimum-score words, source allocation/
memcpy call sizes, original per-triangle scoring
call indices, and original bounded stop PC**.

## Remaining original scoring mathematics

The original native `0x318084–0x3181f4`
`triplet_score` function contains 92 ARM64
instructions. It reads 128-byte record fields
from three different pair records, assembles
a 3-by-3 binary32 matrix, calls original helper
`0xf4b7c` and applies a postprocessing scale
constant. The helper `0x317b28–0x318084` has
another **343** original instructions and
prepares the triangle rows before the
candidate scan.

The original binary code of these two functions
was source-disassembled and opcode validated in
[public Playground #42251964675](https://github.com/Persie0/Playground/actions/runs/42251964675).
**Neither original triplet-score numerical solver
nor the graph-preparation helper is executed
during the 23-case candidate pass.**

Actual original candidate generation depends on
those earlier stages: cannot derive true original
scores/triangles from just synthetic fixture inputs.

## Rust port and validation

The isolated compatibility model
`src/native_graph_triplet_candidates.rs`
replicates the 23-case source outcomes using
a caller-supplied float32 score bit pattern
per triangle. It preserves exact binary32
bit representations, signed W32 wrapping
vertex degree increments, original candidate
index ordering, logical source-vector
allocation/memcpy sizes and native stop PCs.

The source-derived fixture is
`tests/fixtures/native_original_triplet_candidates_335.json`.
Tests in
`src/native_graph_triplet_candidates_checkpoint335_test.rs`
compare every output to the original and
reject out-of-range vertex indices, nonfinite
scores and unsupported thresholds before
doing any work.

This code is **not wired into production**
registration, FOV calibration, seams or rendering.

## Remaining 1:1 parity boundaries

- Execute and port original `0x318084` triangle
  scorer and its `0xf4b7c` numerical helper;
- Execute original `0x317b28` graph preparation
  that creates 12-byte triangle index tuples;
- Verify that the estimator-owned `+0xf8`
  pair records are transferred (or aliased)
  into the FOV caller's `+0x48` vector;
- Original camera calibration/refit, true
  device capture metadata, seams and pixel
  output remain unverified.

All GitHub Actions run exclusively in public
`Persie0/Playground` with pinned read-only
private checkouts and token fallback
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
