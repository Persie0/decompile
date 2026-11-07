# Checkpoint 343 — original complete graph entry, builder, scorer and candidate loop

## Original Google Camera 8.8.225 ARM64 source execution

Original liblightcycle.so SHA256
878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1.

- [Public Playground original joined pipeline #42321745540](https://github.com/Persie0/Playground/actions/runs/42321745540):
  **20 of 20 joined source-original cases passed with 12 exact opcode pins**.
  This executes unchanged source instructions across the actual
  0x3172a4 parent entry, 0x317b28 preparation, 0x318354 builder,
  0x318084 angular scorer including 0xf4b7c metric, 0x317574 source
  candidate-to-pair transfer, 0x3177c4 degree cohort, 0x317920
  minimum-score winner, 0x3179d8 status6 mutation and 0x317a2c
  candidate-triangle back-edge ON THE SAME NATIVE GRAPH MEMORY.
  The harness stops at 0x317a34 (no candidates) or 0x317a44
  (all candidates handled), before original source cleanup/return.
- [Public Playground original success-return #42322086429](https://github.com/Persie0/Playground/actions/runs/42322086429):
  The exact same 20-case joined pipeline passed. An optional
  continuation also ran through original source cleanup, epilogue
  and return sentinel in **all 13 cases with at least one native
  status6 mutation**. The original return W0 equals the number
  of newly marked records on each of those paths.
- [Public Playground all-case original return #42323112461](https://github.com/Persie0/Playground/actions/runs/42323112461):
  **all 20 original entry-to-return paths passed**. That includes
  the 13 marked-success cases and the seven no-candidate cases
  that enter 0x317a34, execute source-original memory cleanup,
  and return W0 = 0. This source path does **not** invoke the
  separate complex error-reporting branch at 0x317aa4.
  The case with at least one candidate but zero marks, which
  can reach 0x317aa4, remains unexecuted by this corpus.

### Synthetic input cases and outcomes

Synthetic 128-byte input records have real source offsets:
3x3 float32 pair rotation at +0x00..+0x23, original pair score
at +0x24, full u32 status at +0x40, signed image endpoints
at +0x44/+0x48, and owned nested28 header at +0x50.
The input pairs use only finite axis-aligned Z rotations and
controlled graph/image index metadata. No actual camera pair
generation or registration is invoked.

The corpus covers:
- 0/1/2 pair graphs, triangle identity/5° below threshold;
- a triangle with 30° source angular scorer above threshold,
  and the same score rejected at a 40° threshold;
- eligible full statuses 0,5,7 and excluded status6;
- reversed endpoints, reordered source edges, duplicate edges
  with first eligible match or an earlier excluded record;
- square with two accepted triangles and one accepted triangle;
- two disjoint triangles with one or both accepted;
- a 4-vertex clique with four accepted graph triangles and
  two final marked pairs;
- sparse image vertex IDs (2,5,8) with nine 24-byte node slots.

All source triple vectors (+0x30 PAIR RECORD IDs, +0x48 IMAGE IDs),
native score f32 words, candidate triangle vector, per-PAIR
minimum-score and signed-degree buffers (when candidate is
present), final pair u32 statuses and f32 score bits, full
128-byte pair-record byte changes and status writer callsites
are validated against separate reference logic. Source candidate
vector is read at 0x317574; the native vector-growth path
writes it through an alternative branch, not only 0x317440.

### Exact trust boundary

This IS a joined original source graph experiment; it is
not source-level reconstruction splicing separate stages.

Only the imported Android Bionic malloc/free/memcpy/memset
and acosf/sinf are test-only ABI stubs. Original Bionic
execution, native SIMD/platform-specific numeric behavior,
camera image matching, randomized RANSAC/refit, Ceres solve,
FOV collector status-zero gate, actual device image output,
seam provenance, pixel comparison and the distinct
candidate-present/zero-mark error-reporting branch remain unverified.

## Ported app-side differential model

PhotosphereCleanroom contains
src/native_graph_full_pipeline.rs (isolated, not used by
live stitching). It composes existing source-backed preparation,
native candidate/degrees/minima and multi-candidate status6
models, **fed the original scorer float32 result words** from
the source-run oracle. It MUST NOT claim its Rust numerical
scorer is exact; the native scorer itself is executed only
in the original ELF harness.

20-case fixtures and source artifacts are compared in the
public Playground CI. Invalid edges/scores are rejected before
mutating any Rust record; source crashes for malformed input
are intentionally not imitated.

## Next

Investigate the separate candidate-present/zero-mark source
error-reporting branch when a sound synthetic trigger can be
constructed. Then trace real AddImage/registration pair-record production and
connect its estimator and FOV ownership across source callsites
before considering a production port or 1:1 device parity.

All GitHub Actions executed only in public Persie0/Playground
with read-only SHA-pinned private checkout and approved secret
fallback; the original proprietary APK/ELF is never archived
or committed.
