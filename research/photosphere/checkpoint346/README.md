# Checkpoint346 — original four-vector FOV transfer, postgraph/registration source map

Source Google Camera 8.8.225.510547499.09 ARM64
liblightcycle.so SHA256
878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1.
APK SHA256
9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47.

## Original source execution

[Public Playground final source run #42328886898](https://github.com/Persie0/Playground/actions/runs/42328886898):
**15/15 original ARM64 source cases passed; 31 exact opcode pins**.

A single original Unicorn memory maintains the SAME 128-byte pair
records created through original AddImage native 0x11de1c..0x11de4c,
appended via original 0x3171cc to estimator+0xf8, and modified by
the source-original direct finalizer 0x11e920..0x11e934 graph call
(BL 0x3172a4, binary32 threshold hardcoded to 10.0f).
The graph's three auxiliary native vector header members are in
the SAME estimator object at +0x110/+0x128/+0x140.

This checkpoint extends source execution of the finalizer
FOV-ownership transfer from checkpoint345's one 128-byte pair
copy at 0x11ec14 through **all four original native BL calls**
in 0x11ec00..0x11ec3c:

| Source member in estimator | Native transfer | Destination in FOV owner | Payload |
| --- | --- | --- | --- |
| +0xf8 | 0x11ec14 BL 0x124098 | +0x48 | 128-byte pair records |
| +0x110 | 0x11ec20 BL 0x124880 | +0x60 | 24-byte node/tree members |
| +0x128 | 0x11ec2c BL 0x12512c | +0x78 | 12-byte signed PAIR-INDEX triples |
| +0x140 | 0x11ec38 BL 0x12512c | +0x90 | 12-byte signed IMAGE-VERTEX triples |

Original source helper call counts are **1/1/2**, including empty
inputs. For all nonempty vectors the source and FOV destination
pointer headers point to separate backing allocation. The
post-copy source vector counts match the destination counts
for all 15 input topologies. All 12-byte pair/index triangle
triples are byte-for-byte equal after original native copies.

Original 24-byte node/tree records are **NOT** asserted byte
equal: some fields are C++ ordered-tree/storage ownership and
may legitimately differ after deep copy. Checkpoint346 proves
the original helper's execution, element count and separate
FOV ownership, not Rust recreation of native tree pointers.
The graph+0x18 node table corresponds to estimator+0x110.

After the four transfers, the original post-registration
caller from checkpoint345 consumes **the exact FOV-owned
pair records**, invokes native 0x318770 selector for image
index 0 and the original status==0 gate. With synthetic
registration-success W0=1, 13 cases reject selected
status5/6 records and 2 empty/unmatched cases pass the
all-zero gate without selecting any records. In one
test registration-failure W0=0 correctly bypasses it.
The model getter returns a test-only f32 72.25 if invoked.

15 cases: empty, one edge, chain, identity triangle,
30-degree triangle, below-threshold 5-degree triangle,
camera-rotation variants, reversed source pair order,
duplicate edge, square with overlapping triangles,
disjoint triangles and subthreshold group, K4 clique,
and sparse image vertices 2/5/8 (9 node slots).

## Critical execution limitation

The finalizer's **middle phase** 0x11e934..0x11ebfc is
NOT source-executed by this probe. The source run uses
manually controlled call-boundary joins:
AddImage constructor ABI, natural original finalizer
graph call, original FOUR FOV copy calls, then original
post-registration collector/gate. It does **NOT**
execute the complete 0x11e87c finalizer from entry
through return, or the complete real 0xf1d48
registration, optimizer, Ceres, real camera or device
panorama pixels. The finalizer's x22 protected-pointer
comparison and source-owned auxiliary copy are exercised
with safe synthetic owner pointers. The native memcpy,
allocator and libm imports are test-only ABI shims.

## New original static source maps

The same run executes only the disassembler, NOT
the native solvers, for:
- Original finalizer after graph: 0x11e934..0x11ec84,
  **212 exact ARM64 instructions, 25 calls**.
- Finalizer original graph caller context.
- Original registration entry: 0xf1d48..0xf213c.
- Native 128-byte FOV pair-copy helper.
- Original camera update: 0x11ec84..0x11eef4,
  independently exposing the same FOUR FOV calls
  at 0x11ee64 / 0x11ee70 / 0x11ee7c / 0x11ee88.

Post-graph source-original finalizer immediately invokes
0x11ccfc at 0x11e950, with original model pointer
[estimator+0x68], graph member X22=estimator+0xf8,
and two supplied source f32 constants. The following
original status/optimization decision is still unknown.

An additional exact ELF FDE survey source-disassembles
7 original callee owners comprising **1,377 native
instructions**:
- 0x11ccfc–0x11d0f0 (253 instructions), direct
  finalizer postgraph helper.
- 0x122fcc–0x123334 (218 instructions),
  downstream model/solver helper.
- 0x128780–0x1287ac (11 instructions).
- 0x123334–0x12347c (82 instructions).
- 0xf1728–0xf1764 (15 instructions).
- 0xf1d48–0xf213c (253 instructions),
  registration producer.
- 0x3172a4–0x317b28 (545 instructions),
  original graph.

**Important:** The examined postgraph helper, downstream
solver and registration ENTRY FDEs contain no direct
STR/STUR to memory offset +0x40 of a pair record; the
only matching store offsets are stack local fields.
That does NOT prove no status rewrite: transitive
callee calls, BLR/virtual calls, and other code may
write the pair's +0x40. Therefore checkpoint346 does
not synthesize or assert any 5/6 -> 0 transition.

Original research files:
- scan_original_finalizer_postgraph.py
- native_original_finalizer_four_vector_join.py
- scan_original_postgraph_callees.py

Original source JSON/logs are archived in the PUBLIC
Playground run. Proprietary APK and ELF never archived.

## Rust port

PhotosphereCleanroom/src/native_finalizer_four_vectors.rs
safely composes the source-backed graph/FOV status gate and
FOUR independent logical FOV vectors. The pair records
retain full status and score metadata; pair-index and
image-index triangle vectors clone only known 12-byte
by-value elements; the opaque 24-byte C++ node/tree rows
are intentionally represented by COUNT ONLY. No native
pointer addresses are serialized or aliased into Rust.

15 source cases and 2 focused Rust regressions independently
compare fixture and original ARM64 source report in public
Playground. Full Rust lib/integration tests follow.

## Next priority

Trace 0x11ccfc, 0x122fcc, their virtual and transitive
callees and any original +0x40 pair status mutation in the
**middle finalizer phase**, then the native original
0xf1d48 registration success and its own status conversions.
Do not infer actual camera parity until original matcher,
random sampler/RANSAC/refit, FOV Ceres and device pixels
have been verified.

All GitHub Actions run only in public Persie0/Playground
with SHA-pinned read-only checkout of private repositories
and secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN ||
secrets.GH_RELEASE_TOKEN.
