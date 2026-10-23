# Checkpoint 181: source chroma resize call edge and 0x11fc18 oracle

## Result

The function selected for this probe, `0x11fc18`, is not the full-resolution-to-half-resolution chroma downsampler used by the `0x32114c` source-plane producer. The source plane is at `sp+0x88` (Cb) / `sp+0xa0` (Cr), and the newly allocated destination is at `sp+0xc8` / `sp+0xb8`. The caller passes source first and destination second to `0x11fb6c` (`0x3212bc` and `0x321314`).

In `0x11fb6c`, the branch compares source dimensions against destination dimensions. If source width and height are each at least destination width and height, it calls `0x39e91c` at `0x11fbc8`. This is the source-chroma downsize path. If either source dimension is smaller, it branches to `0x11fc18`; that routine accepts destination dimensions greater than or equal to source dimensions and rejects a destination smaller on either axis. The earlier checkpoint 180 wording that attributed the downsize to `0x11fc18` was incorrect. Its note that this alternate path uses unsigned byte values and does not subtract 128 remains supported, but it does not establish the downsize filter.

The destination allocated by the source caller is `floor(W/2)+1` by `floor(H/2)+1` when the input origin offsets are zero. `0x11fc18` itself takes the dimensions from the descriptors and does not choose them. For the downsize, this descriptor size is passed into `0x39e91c`.

## Bounded native contract for 0x11fc18

The direct descriptor fixture is [chroma_resize_oracle.py](../../../tools/photosphere/checkpoint181/chroma_resize_oracle.py). Run it from the repository root:

```sh
python3 tools/photosphere/checkpoint181/chroma_resize_oracle.py
```

It verifies the pinned ELF SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, maps the full routine and supplies source/destination wrappers and descriptors, then executes `0x11fc18` through return. It is a full function call with synthetic descriptors, not an isolated interpolation loop or a call through the source producer. It stubs the identified `frexpf` PLT thunk at `0x3fbc90` only; the relocation for its GOT slot `0x414fe0` names `frexpf@LIBC`. The hook writes its exponent output and returns. Any other external control transfer, invalid read/write/fetch, or wrong fixture hash fails the run.

For dimensions with destination at least as large as source on both axes, the numerical path is half-pixel bilinear interpolation. For destination coordinate `j`, its source coordinate is `(j + 0.5) * source_size / destination_size - 0.5`, computed as ARM32-bit float operations; coordinates clamp to the first/last source pixel. The helper at `0x1204b8` combines the four unsigned source bytes, adds `0.5`, and converts with `fcvtzs`, producing nearest-integer rounding for nonnegative results. It caps values at 255 via the native `frexpf` exponent check. Since source and result are byte values, the bounded input cases do not underflow; the code's negative-result branch would store zero. Destination row padding and source bytes (including source row padding) are preserved. There is no XOR or `-128` operation in this routine: it uses `ldrb`, `ucvtf`, and `strb`.

The script exercises 51 odd, tiny, padded, extreme-value, constant-plane, and seeded-random dimension/pixel cases. Native output agrees with the scalar float32 model within one unit for every random pixel; exact half-unit cases can differ by one because the model and ARM single-precision instruction sequence round intermediate values independently. The fixture's native byte output is the exact oracle for those ties. Constant values 0, 128, and 255 remain unchanged. This validates the alternate upscale route only.

## Downsize path still outstanding

`0x39e91c` initializes a context with `0x39e5c8` and advances it through `0x39e718`. At the `0x11fb6c` call site, the source width/height/stride and destination width/height/stride are passed, with the extra channel-count argument set to `1`. The setup at `0x39e5c8` records that count; `0x39e718` processes unsigned bytes and indexes the lookup table for each input byte, so this is the single-channel route used for Cb and Cr. The tables at `0x8eb74` and `0x8ef74` have been identified elsewhere in this repository as gamma-1.6 / inverse-0.625 transfer tables. The path therefore applies those LUTs to the byte samples. The exact downsize footprint, edge phases, accumulator rounding, and final table quantization still need a separate `0x39e91c` descriptor fixture; none should be inferred from the `0x11fc18` upscale oracle.
