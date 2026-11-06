# Checkpoint 336 — original ARM64 triangle angular scorer, not merely a synthetic return

## Original binary and source-executed result

Original Google Camera 8.8.225.510547499.09 ARM64
`liblightcycle.so`, SHA-256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

[Public Playground run #42258055641](https://github.com/Persie0/Playground/actions/runs/42258055641)
**passed 17 direct metric-helper cases + 14 complete triangle-scorer cases,
with 14 exact ARM64 opcode pins**.

This checkpoint executes the unchanged original
`0xf4b7c–0xf4df4` metric helper (**158 ARM64 instructions**) and
`0x318084–0x3181f4` triangle scorer (**92 ARM64 instructions**) on
synthetic, orthonormal 3×3 float32 input rotation matrices.

The two imported math functions at the original ELF PLT entry points
are the only numerical-call interposers:

| Source ARM64 PLT | Original ELF relocation symbol | Test replacement |
| --- | --- | --- |
| `0x3fbbd0` | `acosf` | Python `math.acos` rounded to f32 |
| `0x3fbbe0` | `sinf` | Python `math.sin` rounded to f32 |

The symbol identities are verified from the **original ELF
dynamic relocations**, not inferred from code pattern alone.

The source's ARM64 rotation matrix multiplication, float32 trace,
float64 intermediate, conditionals, skew-vector calculations, square-root
and f64-to-f32 conversion are **all executed unmodified**.
**The imported Android/bionic libm implementations are NOT executed**,
so exact bitwise Android device output is not asserted.

## Source meaning and register layout

The source triangle scorer at `0x318084` receives a native graph
context in `X0` and a **signed 32-bit triangle index** in `W1`.

- Original graph `+0x30`: vector begin/end of **12-byte signed-i32 triplets**;
- original graph `+0x00`: begin pointer of **128-byte pair records**;
- each pair record's first **36 bytes**: nine IEEE754 f32 rotation-matrix entries;
- each triangle's three indices locate first, second, third record.

The scorer assembles the 3×3 binary32 matrix

`composed = third_rotation × first_rotation`,

then calls original `0xf4b7c` to evaluate the angular rotation
difference between `second_rotation` and `composed`.

The metric computes the rotation discrepancy in **radians**. Its
source code uses a trace term `cos(theta) = (trace - 1)/2`,
calls `acosf` and `sinf`, constructs a skew-vector angular residual,
then returns its length after `fsqrt`. There is a special branch for
near-zero and near-half-turn rotations; those special cases are not
fully characterized by the current numerical corpus.

The enclosing scorer immediately applies original double-precision
constant at `0x618d0`:

`57.29577951308232 = 180/pi`,

then rounds the product back to binary32 **degrees**.

The helper also reads original floating double threshold
`1e-05` at ELF `0x61a78` when selecting its near-degenerate
rotation branch.

## Original source fixture results

| Source input | Source helper radians | Source triangle scorer degrees |
| --- | ---: | ---: |
| Identity rotations | 0 | 0 |
| Rotation by Z axis 10° | 0.1745329350 | 10.00000095 |
| Rotation by Z axis 30° | 0.5235987902 | 30 |
| Rotation by Z axis 90° | 1.5707963705 | 90 |
| Z(30°) × Z(30°) against identity | — | 59.99999619 |
| Z(30°) × Z(30°) against Z(60°) | — | 0 |
| Z(60°) × X(30°) against Y(45°) | — | **69.35587311** |

The composition order is significant for noncommuting axes:
`third × first`, *not* `first × third`. The final X/Y/Z example
would be around 87.34° under the opposite order and so is a
useful native regression sentinel.

The original numerical fixture contains **17 helper** and
**14 complete scorer** executions, the original numeric f32
word, exact synthetic input matrix words, test-only imported
math calls and original bounded PC trace counts.

## Original ARM64 *end-to-end* numerical scorer → candidate filter

[Public Playground integrated run #42260605680](https://github.com/Persie0/Playground/actions/runs/42260605680)
**passed 18 original source-executed cases with 12 additional
opcode pins**. The new harness
`research/photosphere/checkpoint336/native_original_numeric_candidate_join.py`
starts at original `0x3173c8` and executes:

1. the original candidate loop's call to scorer `0x318084`;
2. the **original** scorer and metric helper `0xf4b7c`;
3. the original return to the caller at `0x31742c`, including its
   f32 score/threshold comparison and branch;
4. original candidate-index C++ vector growth, per-vertex signed
   W32 degree counts and **minimum score of all scored triangles**.

The test creates one native-memory graph with original 128-byte record
layout, source 12-byte signed-i32 triplets and original source
allocation/copy. **No scorer-result stub is used in this integrated
experiment**. Only the external `acosf`/`sinf` imports and libc
allocation/memcpy are stubbed test-only.

The experiment checks actual source-executed score words and that the
native candidate/degree/minimum buffers match an independent
reference computed from the numeric scores observed on the
`0x31742c` return boundary. It also pins expected accepted-index
sets **independently of the numeric output**, to catch incorrect
threshold interpretation.

| Controlled source input | Original score | Native threshold | Original accepted indices |
| --- | ---: | ---: | --- |
| Identity rotation | 0° | 10° | none |
| 5° Z rotation | ~5° | 10° | none |
| **10° Z rotation** | **10.00000095°** | **10°** | **[0]** |
| 30° Z rotation | 30° | 30° | none |
| 30° Z rotation | 30° | 29° | [0] |
| Consecutive 5° / 30° rotations sharing vertices | ~5°, 30° | 10° | [1] |
| Z(30°), Z(60°), Z(30°) consistent triangle | 0° | 10° | none |
| Noncommuting X/Y/Z triangle | 69.355873° | 10° | [0] |
| Four accepted identical triangles | four 30° scores | 10° | [0, 1, 2, 3] |

All **18/18 source cases passed**. The original graph candidate
vector is grown dynamically, and repeated triangle endpoints increment
the count multiple times as in checkpoint335.

The **10.00000095° threshold case is a real f32 boundary hazard**:
a cleaner mathematical approximation may return a slightly
different score and therefore must not promise exact native
`score > 10` classification.

Real Android bionic math, native graph preparation, original
pair-record producer/ownership and device pixel output remain
unverified. The input matrices and triangle topology are synthetic.
This experiment is a **bounded join of verified stages**, not a
whole-photo-sphere parity proof.

## Rust app companion and deliberate limitations

The separate, isolated app model
`src/native_graph_triangle_numeric.rs` reproduces the
rotation-matrix composition and evaluates the equivalent
orthonormal rotation angle, with a strictly checked
finite, proper-rotation input domain.

The corresponding compact 31-case fixture
`tests/fixtures/native_original_triangle_numeric_336.json`
includes the exact 32-bit native numerical results and
matrix generation specifications. Public Playground
compares these fields and input matrix bit patterns
against the original ARM64-generated artifact before
running the Rust differential tests.

The Rust result is **not guaranteed bitwise identical**:
it uses a mathematically equivalent trace-angle computation,
but does not yet reproduce the native metric's skew-vector
rounding, imported bionic `acosf`/`sinf`, or near-180°
fallback. Focused differential tests enforce an angular
deviation below **0.0001 degrees** for the 31 tested cases.

A separate **0.001° empirical boundary guard** deliberately
declares close threshold comparisons **unverified**.
For example, the source Z(10°) score is 10.00000095°,
which could change an exact `score > 10.0` decision if
a port rounded differently; the test-only Rust model
must not silently call it an exact native candidate.

This is NOT connected to live production camera alignment,
graph decisions or panorama rendering.

## Next parity targets

1. Verify the near-zero and near-180° helper branches including
   the original `1e-05` threshold.
2. Source-execute original `0x317b28` triangle preparation and
   its `0x318354` helper on realistic graph records.
3. Verify transfer/alias of estimator-owned `+0xf8` pair records
   to the FOV owner's `+0x48` (registration configuration `+0x68`).
4. Compare actual original-device camera corrections,
   Ceres optimizations, seams and stitched pixel output.

All GitHub Actions run in **public Persie0/Playground only**
with pinned read-only private source checkouts and token fallback
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
