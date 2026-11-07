# Checkpoint 342 — original multi-candidate graph loop through status6

## Original ARM64 source-execution evidence

Original Google Camera 8.8.225.510547499.09 ARM64 liblightcycle.so,
SHA256 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1.

- [Public Playground static source #42319218556](https://github.com/Persie0/Playground/actions/runs/42319218556):
  **438 original ARM64 instructions disassembled**, including parent entry,
  triangle-to-pair transfer and candidate loop/winner continuation.
- [Public Playground original execution #42319509392](https://github.com/Persie0/Playground/actions/runs/42319509392):
  **22/22 source-executed multi-candidate cases, 14 exact original opcode pins**.
  Every case reaches the **original 0x317a44 completion boundary** after
  processing all synthetic candidate triangles.

The new source script runs unchanged ARM64 instructions from
**0x317574** to **0x317a44**, including:
- first and subsequent native candidate triangle indices at 0x3175b0;
- original 12-byte (3 × signed i32 pair-record index) triplet lookup;
- original per-pair minimum-f32 score > S8 filter (strict);
- original 0x3177c4 maximum signed-graph-degree cohort;
- original 0x317920 minimum binary32 pair-score winner;
- original 0x317994 status bitmask and 0x3179d8 status6 writer;
- original 0x317a18 increments candidate count and 0x317a2c
  loops back to 0x3175b0 until all candidate triangles consumed.

The source performs real native memory writes and memory allocations;
only imported malloc, free and memcpy are replaced with synthetic
allocator ABI stubs. The original pair records' full bytes are verified
after each run, including non-status fields, opaque regions and nested28
end-pointer behavior. Input triangles, pair records, signed per-record
degree counts, f32 minimum-score words and threshold are synthetic.

Cases include 1/2/3/4 candidate triangle iterations, candidates in
reversed order, disjoint/overlapping/repeated triangle IDs, first
or second filtered out, strict threshold around one f32 ULP, high-bit
statuses, source status6-marked record revisited, noneligible winner
status, zero/negative degrees, ties and duplicate pair-record IDs.

## Important multi-iteration behavior

- The native loop **does process every candidate**, not just the
  first triangle handled by the bounded checkpoint341 probe.
- The original 128-byte pair records are mutated **in place**. Subsequent
  group winner comparisons see the modified binary32 score -1.0 and
  status6, while the precomputed score-minimum and degree arrays are
  independent and remain unchanged.
- The status marker counter is per source-eligible winning record
  mutation; an already-status6 winner does not increment it again.
- Only the maximum-count cohort is compared by pair score, retaining
  the first minimum-score entry on ties, even for duplicated indices.
- An iteration with no qualifying pair still advances the outer
  loop. All 22 cases reach the last-candidate completion boundary.

Source-native stdout, decoded fixture JSON and original instruction
scan are archived only in the **public Playground**, with no proprietary
APK/ELF included.

## Explicit boundaries

The original **enclosing 0x3172a4 entry** is NOT executed by the
22-case experiment. Original 0x317b28 graph preparation, original
0x318084 angular scoring (including Bionic libm), the complete parent
cleanup, logging and return after 0x317a44 are likewise NOT executed
as one joined source program. Original native image-backed AddImage,
matcher/RANSAC, Ceres optimization, FOV status gate, calibration,
seams and original device pixels remain unverified.

The safe Rust compatibility module in PhotosphereCleanroom is
src/native_graph_multi_candidate.rs and is **isolated from
production stitching**. Its 22-case fixture is compared against the
independently archived native run through public Playground CI.

## Next checkpoint

Join original parent 0x3172a4 with original 0x317b28 graph preparation,
original numerical scoring and 0x317574..0x317a44 loop on the **same**
synthetic record memory, then study source cleanup/return. Keep imported
Android Bionic library stubs and synthetic camera data explicit.
After that, real-camera AddImage/FOV status/later pixel data require
separate verification before claiming 1:1 parity.

All Actions run only in **public Persie0/Playground**, with exact
private SHA pins, read-only checkout, and
secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN.
