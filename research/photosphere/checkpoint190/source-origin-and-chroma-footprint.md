# Builder coordinate/phase producer and chroma footprint correction

The fifth argument of source builder `0x3297ec` points to two signed coordinate integers. Previous notes called its two tested zero words “options/flags.” That description was provisional and is superseded: the original entry requires even coordinates, copies the pair into owner vector `+0x40` slot zero, and creates per-level aligned coordinate and phase pairs. The scalar third argument remains the independent source-copy byte offset; it is not this coordinate pair.

For each axis at the next level, the builder computes:

| Quantity | Recovered equation |
|---|---|
| Half coordinate | `trunc_toward_zero(previous_coordinate / 2)` |
| Phase | `half_coordinate & 1` |
| Aligned coordinate | `half_coordinate - phase` |
| Allocated level extent | `floor(previous_extent / 2) + 1 + phase` |

The aligned coordinates are stored in owner vector `+0x40`; phase pairs in `+0x58`. The complete mask caller uses those phase pairs as the selected top-left view origin. They are 0/1 phases, not independent physical-camera poses. The renderer's projected-region producer still needs a full semantic/runtime join.

## Original-code evidence

`source-origin-builder-join.py` executes 18 complete original builders over two shapes and nine signed even coordinate pairs, including positive/negative values. Every returned coordinate vector, phase vector and allocated plane dimension matches the equations. All calls return normally with no invalid native memory access.

It separately executes the original parent's straight-line footprint block `0x321228..0x32128c` with equivalent source dimensions and coordinates. All 18 chroma footprint/aligned-origin results agree with the builder's first level. This is a direct original arithmetic-block measurement and a static caller join, not execution of the entire parent `0x32114c`.

The parent obtains its region pair from `0x323310` into stack `+0x130`, copies it to `+0x148`, and passes that pair to the Y builder at `0x321420`. The first chroma footprint and aligned origin are derived from that pair; the aligned chroma pair is passed to the Cb/Cr builders at `0x3213e8` and `0x3214ec`. Both use N−1 levels. The two one-channel resizes execute earlier at `0x3212c8` and `0x321318`.

## Material correction

`floor(W/2)+1` by `floor(H/2)+1` is the **zero-phase** chroma footprint. A nonzero phase adds one on that axis. For example, 9×7 input at base coordinate `(2,2)` gives first-level/chroma extent 6×5; zero origin gives 5×4. At `(-2,-2)`, the signed half/parity rule also gives phase `(1,1)` and later phases can remain nonzero.

The checkpoint-189 isolated builder deliberately supports zero origins and remains correct within that stated contract. The checkpoint-190 byte-plane resize helper accepts explicit output extents and supports all the measured non-increasing dimensions; its numeric implementation does not hard-code the zero-phase footprint. Production integration must carry the recovered phase and extents rather than infer them only from image dimensions.

The first attempt to inspect nonzero vectors triggered a **post-emulation harness read**: the older probe treated every nonzero eight-byte vector item as an object pointer. Coordinate/phase pairs must be decoded as two i32 values. The corrected probe inspects object pointers only in the actual image-wrapper vectors. No native fault is inferred from that harness error.
