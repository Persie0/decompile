# Checkpoint 337 — graph triangle construction and source-original near-π anomaly

## Original ARM64 binary and source execution

Google Camera 8.8.225.510547499.09 ARM64 `liblightcycle.so`
SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

The following experiments run **unmodified source instructions**
on the original checksum-pinned ELF in public
`Persie0/Playground`, not reconstructed C++:

- [Run #42262323176](https://github.com/Persie0/Playground/actions/runs/42262323176):
  **33 near-zero/near-π metric cases**, including 20 cases entering
  original `0xf4cd4` fallback. Both the complete original
  `0xf4b7c` metric and `0x318084` triangle scorer were executed.
- [Run #42262722374](https://github.com/Persie0/Playground/actions/runs/42262722374):
  **2 empty graph-preparation cases, 7 opcode pins**, executing
  original `0x318354` builder through the complete original
  `0x317b28` preparation return; **78 source instructions** each.
- [Run #42263731445](https://github.com/Persie0/Playground/actions/runs/42263731445):
  **29 nonempty graph-preparation cases** plus the 33 near-π and
  2 empty cases; executes original `0x318354` and `0x317b28`
  on synthetic 128-byte pair records with source vector growth
  and exact original memory writes.

The only external functions replaced with **test-only** code are
the imported `acosf/sinf` for the metric experiments and
libc `malloc/free/memcpy` for graph preparation. Actual Android
Bionic libm/allocator code and original camera capture are NOT
source-executed by these experiments.

## Verified graph-preparation data layout

Original graph object has:

| Offset | Native field |
| --- | --- |
| `+0x00` | Original input vector of 128-byte pair records |
| `+0x18` | 24-byte-per-image-index graph vertex nodes |
| `+0x30` | Output vector of 12-byte **pair-record-index** triples |
| `+0x48` | Output vector of 12-byte **image-vertex-index** triples |

Each 128-byte original pair record holds a full `u32` status
at `+0x40` and the two signed `i32` image endpoints at
`+0x44/+0x48`.

From the 29 verified source inputs, the original:

1. Retains eligible pairs when original 32-bit status belongs
   to **`{0,5,7,9,10}`**. All other tested statuses
   (1,2,3,4,6,8,11,12,31,`0x80000000`,
   `0xffffffff`) were excluded.
2. Treats input pair endpoints as undirected graph edges;
   reversed endpoints produce identical topology. When
   multiple eligible source pairs represent the same edge,
   the **earliest input record** is selected.
3. Creates a 24-byte node slot for every image index from
   zero through the **largest eligible endpoint**. Gaps still
   allocate zero-filled slots: pair endpoints (2,5,8)
   produce `9 × 24 = 216` bytes.
4. Enumerates each complete three-vertex cycle in ascending
   image-index order `a < b < c`, creating two parallel
   triplets:
   - output `+0x48`: `[a,b,c]` vertex indices;
   - output `+0x30`: `[index(a,b),index(a,c),index(b,c)]`
     **source pair record indices**.
5. Allocates first `24 × node-count` bytes, then
   **40 bytes per distinct eligible edge**, then two
   12-byte-stride output vectors; output vector capacities
   double 1→2→4. The source memcpy sizes reflect copies of
   the old output length ×12 bytes, performed once per vector.

Source examples:

| Synthetic input graph | Original +0x30 pair-index triples | Original +0x48 vertex triples |
| --- | --- | --- |
| Pair (0,1) | none | none |
| Chain (0,1),(1,2) | none | none |
| Three edges (0,1),(1,2),(0,2) | `[0,2,1]` | `[0,1,2]` |
| Same graph, pairs reversed | `[2,0,1]` | `[0,1,2]` |
| Square + (0,2) diagonal | `[0,4,1]`, `[4,3,2]` | `[0,1,2]`, `[0,2,3]` |
| K4 clique, six pairs | **4** triples | **4** vertex triples |
| Two disjoint triangles | **2** | **2** |
| Closing edge status 1 or 6 | none | none |
| Closing edge status 5,7,9 or 10 | one | one |

The exact 29-case source evidence, including the source
allocation/memcpy traces, is reproducible via
`research/photosphere/checkpoint337/native_original_graph_preparation_nonempty.py`.
Full original input records were checked byte-identical after
execution; allocator-owned source graph nodes were preserved by
the test's memory model.

Source result does **not** prove actual pair status generation,
source random sampler, original field-of-view receiver ownership
or final panorama pixels. It does not establish graph triangle
semantics for self loops, negative endpoints, arbitrary huge
graphs or other unsampled native C++ edge cases.

## Original near-180° numerical anomaly

The source-original `0xf4b7c` metric has three distinct
branches: normal skew-vector, near-zero and near-half-turn
diagonal extraction at `0xf4cd4`.

For the tested proper axis-aligned 3×3 float32 rotations,
when the original trace/cosine rounds to exactly -1.0,
the source halfturn diagonal branch returns

`f32(1.0 rad)` with bits `0x3f800000`,

**NOT** mathematically correct `f32(π radians)`. The enclosing
original triangle scorer `0x318084` consequently returns
`f32(57.295780181884766 degrees)`, bits `0x42652ee1`,
**NOT** 180°.

This was observed on original exact axis 180°, 179.99°,
180.01°, and on same-axis relative 180° rotations.
The source scan also shows a sharp discontinuity:
the Z(179.9°) helper result is approximately 178.335°,
whereas Z(179.99°) yields 57.2958°. At 0.01° the original
returns zero because trace rounding collapsed to identity.

**Do not replace this source behavior with a mathematically
'better' angle formula and claim 1:1 parity.** Conversely, the
original's imported `acosf/sinf` were test stubs, so exact
Android-device execution and cross-platform special-case
rounding remain unverified.

Reproduce via
`research/photosphere/checkpoint337/native_original_halfturn.py`.

## Isolated Rust ports

`PhotosphereCleanroom/src/native_graph_preparation.rs`
models the verified graph construction on explicitly supplied
estimator-owned pair metadata, including triangle source-index
ordering, duplicate selection, 24-byte vertices and
alloc/memcpy traces. The **29-case fixture** is
`tests/fixtures/native_original_graph_preparation_337.json`.

`PhotosphereCleanroom/src/native_graph_halfturn.rs` is
a **narrow model only of the observed near-π fallback on
same-axis rotation matrices with f32 trace cosine exactly -1.0**.
It returns the source one-radian / 57.2958-degree bit words,
but rejects ordinary and unsupported matrix cases. The
**33-case fixture** lives in
`tests/fixtures/native_original_halfturn_337.json`.

Both remain **isolated from production calibration and
panorama rendering**, and must not be used to infer actual
camera-model results or final pixel parity.

## Remaining critical provenance and verification

- Original producer and statuses for the estimator-owned
  `+0xf8` records, and any transfer/alias to FOV owner
  `+0x48` vector (registration `+0x68`);
- More arbitrary real-world graph topologies, source edge
  errors and original memory ownership;
- Actual Bionic libm behavior near 180°, device intrinsics,
  Ceres refit/optimization, seam provenance and pixels.

All GitHub Actions run **exclusively in public Playground**,
using pinned SHA, read-only private checkouts, and the
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`
fallback. No private-repository Actions have run.
