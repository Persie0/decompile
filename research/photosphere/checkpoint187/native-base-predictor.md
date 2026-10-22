# Checkpoint187: direct native level-zero predictor

## Result

Directly executed `0x3a3d48` against synthetic one-channel byte source images
and signed-i16 destination images. The predictor creates an unsigned-byte
horizontal intermediate, reduces both axes with the same endpoint-aware
five-tap phases as the later-level reducer `0x3a4740`, and writes the vertical
result with halfword stores. For values in `0..255`, its i16 output is exactly
the output of `0x3a4740` on the same numeric samples represented as i16. This
was checked by two independently executed native entries over 169 odd/even
shape pairs; all destination pixels and row-padding sentinels matched.

The builder's level-zero path then calls `0x3a3a8c`, which invokes
`0x3a3d48` and scales the predictor's signed-halfword samples by 128 using
halfword left shifts. Eight direct `0x3a3a8c` executions matched the same
two-pass reference followed by `i16(value * 128)`. Because the predictor output
is in `0..255`, this particular scale lands in `0..32640`; the wrapper does
not saturate those values.

This resolves the predictor kernel and its relationship to the copied byte
base plane. It does **not** execute the complete `0x3297ec` builder, its
residual (`0x325e50`) writes, or downstream collapse. The exact generated
signed residual planes and builder object layout therefore remain open.

## Pinned artifact and execution boundary

The ELF is the private `research/native/liblightcycle.so` fixture restored
from `Persie0/decompile`, branch `research/native-fixture-878feb4a`, commit
`ceff85d80605a108ea844d0f55597d821f2eb2e0`, manifest entry
`lib/arm64-v8a/liblightcycle.so`. It is 4,286,776 bytes and has SHA-256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
Restoration evidence is in [`artifacts.md`](../checkpoint186/artifacts.md).

`native_base_predictor.py` enters either `0x3a3d48` or its calling wrapper
`0x3a3a8c`. It supplies source and destination wrappers/descriptors directly.
The only intercepted native calls are `0xf0b28`, the temporary 8-bit image
constructor, where the harness installs the descriptor and scratch backing
store, and `0x3f1a98`, the unused temporary wrapper destructor, which returns
directly. The predictor, both filtering passes, the Q7 scale loop, and their
scalar/NEON paths execute from the ELF. The probes do not replace filtering or
copy code with host implementations.

## Predictor contract observed at `0x3a3d48`

Arguments are a source image wrapper in `x0` and an output wrapper in `x1`.
The descriptor pointers are at wrapper offset `+8`; the descriptor's width,
height, data pointer, and byte row stride are at `+8`, `+0xc`, `+0`, and
`+0x14`. Native `ldrb` operations read the source, and native `strh` operations
write the output. The required destination dimensions are
`floor(source_width / 2)+1` by `floor(source_height / 2)+1`.

The temporary image is created as one-channel 8-bit data with dimensions
`floor(W/2)+1` by `H+(H even)`. Horizontal samples are rounded and stored to
that byte intermediate before the vertical pass. Both passes use the exact
axis phases below, with `(+8) >> 4` after each weighted sum:

| Output phase | Source weights |
|---|---|
| First sample | `[11, 4, 1]` |
| Interior center `2k` | `[1, 4, 6, 4, 1]` |
| Odd-length final source sample | `[1, 4, 11]` |
| Even-length final pair, at `n-2` | `[1, 4, 6, 5]` |
| Even-length extra output, at center `n` | `[1, 15]` |

The implementation has vector and tail paths; corpus widths include 15/16/17
and 32/33/34. Its pixel results match native `0x3a4740` for byte-domain
inputs represented as signed i16, establishing that the two pyramid paths
share the numerical reducer for this input domain. The byte intermediate is
important: the first pass rounds into u8 before the vertical pass, not into an
i16 scratch plane.

## Relationship to byte base copy and the full builder

`0x329d24` and `0x3a3d48` are different level-zero operations:

| Address | Input/output representation | Observed work |
|---|---|---|
| `0x329d24` | byte plane → byte plane | Copies each active source row, preserving byte values and using source/destination strides. It does not filter or center chroma. |
| `0x3a3d48` | byte plane → signed-i16 plane | Builds the low-pass predictor described above, with rounded u8 horizontal intermediate and signed-halfword final stores. |
| `0x3a3a8c` | byte plane → signed-i16 plane | Calls the predictor and scales each output by 128 for the Q7 base prediction. |

Static tracing of `0x3297ec` shows it initializes the byte level zero with
`0x329d24`, then its first level-prediction branch calls `0x3a3a8c`; it later
calls `0x325e50` for the residual. In the renderer caller, each builder call
passes base source offset `w2=0` (`0x3213d8`, `0x321414`, `0x3214dc`). The
separate `0x329d24` probe tested offsets 0 and 2 and found that it applies the
offset to source row pointers while copying the descriptor width unchanged;
the production join uses zero.

The renderer joins Cb and Cr after one-channel resize (`0x11fb6c`) and before
the builder; Y enters at full resolution. The prior checkpoint's disassembly
and callsite analysis found no subtract-128 in the resize/copy join. Neither
`0x3a3d48` nor `0x3a3a8c` subtracts 128 from its byte input: the predictor
reads u8 samples directly, emits their smoothed values as positive i16, and
then multiplies by 128. `0x325e50` subsequently combines prediction and
source bytes in the residual path; this checkpoint does not claim a complete
dynamic residual join or a `0x3297ec` whole-builder differential.

For chroma, these probes establish that the same numeric unsigned-byte
filter is used after resize; they do not establish every camera-derived resize
footprint/edge phase or the semantics of any nonzero crop/origin values in
other caller configurations. The renderer's observed builder offset is zero.

## Reproduction and corpus

Run from the workspace root:

```sh
python3 research/photosphere/checkpoint187/native_base_predictor.py
python3 research/photosphere/checkpoint187/native_base_predictor.py --corpus
python3 research/photosphere/checkpoint187/native_base_predictor.py --q7
python3 research/photosphere/checkpoint187/native_base_predictor_compare.py
python3 research/photosphere/checkpoint187/native_base_predictor_verify.py
```

The hardened verification run records per-call return-PC checks, native-entry
hits, exact constructor/destructor interception counts, output hashes and row
padding results in
[`native-base-predictor-verification.json`](native-base-predictor-verification.json).

- [`native-base-predictor-fixtures.json`](native-base-predictor-fixtures.json):
  14 direct predictor cases, including impulse inputs at both corners,
  dimensions below/at/above vector-tail boundaries, and padded rows.
- [`native-base-predictor-corpus.json`](native-base-predictor-corpus.json):
  169 direct predictor shapes, each checked against the independent
  byte-domain separable equation and destination padding sentinels.
- [`native-base-predictor-q7.json`](native-base-predictor-q7.json): eight
  direct wrapper cases for `0x3a3a8c`, including the `×128` halfword scale.
- [`native-base-vs-higher-corpus.json`](native-base-vs-higher-corpus.json):
  169 paired native calls for `0x3a3d48` (u8) and `0x3a4740` (i16 values
  `0..255`), with exact output equality and preserved padding in every case.

## Positive, negative, and open results

**Positive:** native predictor entry executes on synthetic padded planes;
destination shape; u8 horizontal scratch and i16 output; all right/bottom
edge phases; exact per-axis rounding; direct `0x3a3a8c` Q7 multiplication;
pixel equality with the higher-level i16 reducer over 169 shapes; row-padding
preservation; static `3297ec → 329d24` byte base and `3297ec → 3a3a8c` base
predictor callsites; renderer builder source offset `w2=0`.

**Negative:** no chroma-centering subtract was observed in the resize and byte
base copy join or in the predictor; the base predictor does not behave like
the byte identity copy; no separate base-predictor filtering formula is
needed for byte values represented as i16.

**Still open:** direct whole-function execution/differential of `0x3297ec`;
exact signed-i16 residual pixels from `0x325e50` across all phases; builder
level anchors/layout and collapse; production chroma resize footprints for
camera-derived origins; semantics of nonzero builder offsets outside the
observed renderer calls.
