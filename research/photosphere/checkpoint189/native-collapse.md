# Checkpoint189: native fixed-point pyramid collapse join

## Result

The pinned LightCycle ELF's complete per-channel collapse routines now run on
the output object created by the already-verified `0x3297ec` source-pyramid
builder. Both normal entry `0x32b348` and alternate entry `0x32cb18` return to
the harness sentinel. The only added runtime stubs are bounded virtual image
destructor calls at the two native callsites `0x32b42c` and `0x32cc28`; pyramid
construction, edge passes, upsample-add, final byte reconstruction and level
dispatch all execute in the original ELF.

The collapse's actual upsample-add planes agree exactly with an independent
composition of the native full predictor/residual path and signed 16-bit
saturating addition. The full two-dimensional expansion is distributed
across `0x3269ac`/`0x32bf50`; helper `0x3a32a0` alone emits a sparse horizontal
intermediate with zero-filled odd rows. The differential checks every
destination sample after each native `0x32bf50` call, including odd/even
destination crops, across 10 joins from four dimensions/level-count
combinations.

## Fixture and execution boundary

The original ELF at `research/native/liblightcycle.so` is 4,286,776 bytes and
has SHA-256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
The harness first executes the complete `0x3297ec` builder on a nonconstant
byte ramp with padded source rows. It then enters the collapse function using
the exact builder-owned base image and level vectors. The synthetic plane is a
single channel, so this validates the channel-section contract, not the full
RGB/YUV renderer or camera-derived Cb/Cr footprints.

Only the final vector-element virtual destructor call is intercepted. On the
normal path `0x32b42c` is advanced to its native return PC `0x32b430`; on the
special path `0x32cc28` advances to `0x32cc2c`. These stubs do not free, resize,
or alter image pixels. Every collapse returned at `0x70000000`; no invalid
memory access was observed.

## Observed recursive dispatch

| Input | Levels | `0x32b348` normal | `0x32cb18` special | `0x32bf50` calls per path | `0x32b438` calls per path | `0x32cc34` special calls |
|---|---:|---:|---:|---:|---:|---:|
| 5×4 | 2 | 1 | 1 | 0 | 1 | 2 |
| 9×7 | 3 | 1 | 1 | 1 | 1 | 4 |
| 17×16 | 4 | 1 | 1 | 2 | 1 | 6 |
| 33×34 | 4 | 1 | 1 | 2 | 1 | 6 |

For `N` levels, the original normal dispatch calls `0x32bf50` `max(0,N−2)`
times and calls the final `0x32b438` once. The alternate dispatch uses the
same upsample-add/final sequence and calls `0x32cc34` twice for each of its
`N−1` descending levels. At each level the two edge passes precede the
upsample-add. The original edge helper is called at every level, but its own
native width check means it changes no pixels when width is below 6. Recorded
alternate-path dimensions include 3×3, 5×4, 5×5, 9×9, 5×6, 9×10 and 17×18.

## Numeric differential for each upsample join

At each original `0x32bf50` call, the harness records the coarse signed-i16
source, the existing signed-i16 destination, and the destination after return.
The independent reference models the full two-dimensional prediction
assembled by the native `0x3269ac`/`0x32bf50` path. Its one-dimensional
horizontal intermediate matches the checkpoint186/187 `0x3a32a0` contract:

- endpoints use `0x7333`/`0x0ccd` Q15 weights;
- odd positions use `(left + right + 1) >> 1`;
- interior even positions use `0x6666` on center and `0x0ccd` on each neighbor;
- each narrowing boundary wraps to signed i16; the parent plane is then
  cropped to its logical width/height and updated with signed saturation to
  `[-32767,32767]`.

All 10 destination images match pixel-for-pixel. This directly joins the
previously recovered helper arithmetic to the actual coarse-to-fine collapse
loop, rather than only checking isolated scalar examples.

The alternate edge treatment affects final output only when at least one
coarser level is wide enough for the native width≥6 gate. Normal and alternate
outputs matched on 5×4/N2 and 9×7/N3. They differed at 127/272 pixels on
17×16/N4 and 515/1122 pixels on 33×34/N4, consistent with the edge correction
being propagated through later upsample-add stages.

## Adversarial raw-expansion boundary

`native_3269ac_extreme_probe.py` separately invokes the original `0x3269ac`
residual path with zero-initialized parent planes, padded signed-i16 child
strides, and minimum/alternating/extreme samples. It recovers each raw
predictor by wrapping-negating the resulting parent residual, so final byte
quantization cannot hide `-32768`. Three cases return to the sentinel with
one `0x3269ac` entry, three `0x3a32a0` helper hits, and no invalid accesses.
The standalone `native_expand_extreme_probe.py` covers the `0x3a32a0`
horizontal intermediate directly and verifies that its odd rows are zero.
This corrects the initial harness interpretation that attributed the full
two-dimensional expansion to `0x3a32a0` alone; existing whole-builder and
whole-collapse numerical matches remain unchanged.

## Reproduction

From the workspace root:

```sh
python3 research/photosphere/checkpoint189/native_collapse_corpus.py
```

The probe runs both native entries and the builder for all four cases. The
corpus generator asserts native entry counts, helper-call counts, successful
sentinel returns, the independent upsample/add pixel differential, and
produces `native-collapse-cases.json` with intermediate i16 planes and final
byte outputs.

## Remaining renderer boundary

This closes the numerical join from source-builder planes through native
collapse for the observed zero-origin synthetic channel fixture. The full
renderer still needs the proven camera-derived origins and footprints for each
Y/Cb/Cr plane, invocation of the three channel sections through renderer
`FUN_0042169c` (Ghidra address notation), and production mode/cap state. No end-to-end captured Photo Sphere
render or production YUV parity is claimed here.
