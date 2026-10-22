# Checkpoint188: direct native `0x3297ec` source pyramid builder

## Result

The complete `0x3297ec` source-pyramid builder now runs under the bounded ARM64 harness against the pinned ELF. For nine small, odd/even and vector-tail test shapes, its byte base-copy stage, Q7 level-zero predictor, higher-level signed-i16 reducers, base residual, and between-level residuals all match a separate composition of the corresponding original ELF routines. The comparison covers 17 generated signed-i16 planes plus the base residual for every case; every output pixel matches. The builder returns normally and all destination data is read back from its native-owned descriptors.

This establishes the signed-i16 plane chain for zero-origin input and the observed renderer call convention (`base offset = 0`). It does not identify camera-derived chroma resize footprints, nonzero builder origins, or later collapse/blending semantics.

## Pinned binary and invocation ABI

The probe uses the private ELF fixture restored from `Persie0/decompile`, branch `research/native-fixture-878feb4a`, commit `ceff85d80605a108ea844d0f55597d821f2eb2e0`, manifest entry `lib/arm64-v8a/liblightcycle.so`. The 4,286,776-byte object has SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

At `0x3297ec`, the harness enters with `x0=builder storage`, `x1=byte-image wrapper`, `x2=base x offset`, `x3=level count`, and `x4=an 8-byte zero-origin/options block`. The tested source wrapper has its descriptor at `+8`; the descriptor stores data pointer, width, height and signed byte row stride at `+0`, `+8`, `+0xc` and `+0x14`. Cases use `x2=0`, an input stride of `width+5`, and level counts 2, 3 or 4. The options and crop/origin values are zero.

The builder object is initialized with vector-shaped fields whose begin, end and capacity pointers reference bounded arena buffers. The `+0x10`, `+0x28`, `+0x40`, `+0x58`, and `+0x70` vector fields have capacity for the requested count; the last field uses 24-byte elements and the others use 8-byte elements. The harness starts those vectors empty and uses the original builder to populate/extend them. It does not prefill output planes or vector entries.

## Native execution boundary

The following original ELF paths execute: `0x3297ec`, base byte copy `0x329d24`, base predictor wrapper `0x3a3a8c` and kernel `0x3a3d48`, later reducer wrapper `0x3a3b48` (a branch to `0x3a4740`), base residual `0x325e50`, inter-level residual `0x3269ac`, region-view construction `0x325c40` and its native helper path. The corpus records per-case addresses reached.

Only support plumbing is intercepted:

| Address | Harness action |
|---|---|
| `0x3f19f4` | Return a bounded arena allocation for native object/descriptor storage. |
| `0xf0b28` | Interpret the constructor's format tag (`8` for byte planes; `0x80000010` for signed-i16), allocate plane bytes and install the descriptor pointer in the caller's output slot. It does not write/filter plane pixels. |
| `0x3fbba0` | Zero-fill the requested vector extension. |
| `0x3fbb60` | Copy the requested vector storage range. |
| `0x3f1a98` | Return from the temporary/shared wrapper destructor without freeing the arena. |

The initial constructor probe treated `0x80000010` as a literal bit count and attempted an invalidly large allocation. After correcting that scaffolding interpretation to two bytes per signed-i16 sample, all builder paths ran. The failure was in the harness format decoding, not in a native builder call.

## Output ownership and levels

The copied base image is held through the builder object's `+8` member and is a tightly row-packed, 8-bit `width × height` plane. At the first level predictor join, its bytes exactly equal the supplied source's active pixels; the source padding is not copied. `0x325e50` then replaces those bytes with the builder's base residual representation. In the corpus, interpreting the resulting bytes as signed i8 agrees byte-for-byte with the separately invoked native residual path.

The vector at builder offset `+0x10` has `N` pointer slots for level count `N`. Slot zero remains null because the base plane is stored separately at `+8`; slots 1 through `N−1` point to generated signed-i16 planes. For each transition, the generated dimensions are `floor(previous_width/2)+1` by `floor(previous_height/2)+1`, and the active row stride is `2*width` bytes. For example, a 9×7 input with `N=3` yields 5×4 and 3×3 i16 planes; 18×17 with `N=4` yields 10×9, 6×5 and 4×3.

The region-view calls in these zero-origin cases receive `x2=0` and `x3=0`. The auxiliary `+0x40` and `+0x58` arrays contain zero 8-byte records and `+0x70` contains zero 24-byte records for the synthetic case setup; this observation is limited to zero-origin probes and does not assign undocumented semantic names to those fields. The `+0x28` vector owns `N` empty 8-bit wrapper objects (their descriptors remain zero-sized in this setup), separate from the pixel-bearing i16 output vector.

After each next level is generated, `0x3269ac` updates the previous i16 source plane into residual form. Consequently, with `N=2` the sole generated plane remains the Q7 base prediction; with `N≥3`, a previous plane is changed in place after it has predicted its successor. The newest plane remains the filtered prediction until a subsequent level consumes it.

## Direct differential and fixtures

`native_builder_probe.py` enters `0x3297ec`, reads the final owner vectors and planes, and independently runs the native helper composition on equivalent descriptors. That composition creates region views with `0x325c40`, runs `0x3a3a8c` plus `0x325e50` for the base join, then uses `0x3a3b48`/`0x3a4740` plus `0x3269ac` for each higher transition. Across nine cases, the base input copy before residual, final base residual bytes, and every generated i16 output plane match exactly. The numeric plane fixture includes source pixels, every generated signed-i16 pixel, signed-i8 base residual pixels, call addresses, and per-case equality flags in [`native-builder-cases.json`](native-builder-cases.json).

Cases cover 3×3, 4×4, 5×4, 9×7, 10×8, 17×16, 18×17, 33×34 and 34×33, with 2–4 levels. These include all endpoint parity combinations, dimensions around 8/16/32 vector/tail boundaries, and growing level counts. The compact corpus reports nine builder executions, 17 exact i16 plane comparisons, all plane comparisons equal, and exact base residual joins.

An early standalone residual call omitted the region wrapper created by `0x325c40`; `0x325e50` then entered its native dimension-validation/error path rather than providing a valid comparison. Retaining the original view-construction helper with zero origin resolved this ABI issue and enabled the successful differential above. No residual arithmetic was reimplemented in the harness.

Reproduce from the workspace root:

```sh
python3 research/photosphere/checkpoint188/native_builder_probe.py
python3 research/photosphere/checkpoint188/native_builder_corpus.py
```

## Proven limits

**Established:** direct whole-builder execution; base plane ownership and active-byte copy; input stride handling; zero source offset; generated level count/storage slots; generated i16 dimensions and row stride; Q7 predictor output; base and inter-level residual joins; exact native component differentials through all observed levels for nine shapes.

**Still open:** nonzero base offsets and crop origins; production Cb/Cr resize footprints and camera-derived origins before builder entry; full renderer-level layouts across actual Y/Cb/Cr plane dimensions and level-count choices; later collapse/blending semantics; inputs outside the tested 8-bit byte domain and level counts 2–4. No production builder changes were made from this report.
