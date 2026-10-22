# Checkpoint186: higher-level signed-i16 reducer port

## Port status

Added a crate-internal `reduce_source_plane_i16` kernel to
`engine186/src/fixed_point.rs`. It is intentionally limited to the native
higher-level reducer at `0x3a4740`; it is not integrated into RGB/YUV builders
and makes no claim about the separate level-zero predictor at `0x3a3d48`.
There is no `lib.rs` change or public API exposure.

The checked contract is:

| Property | Contract |
|---|---|
| Source | signed i16 plane; each dimension at least 3 |
| Destination | exact dimensions `floor(width/2)+1` by `floor(height/2)+1` |
| Strides | source and destination row strides are measured in i16 samples and must be at least their logical widths |
| Kernel | separable 5-tap `[1,4,6,4,1]`, with first/right endpoint phases described below |
| Pass order | horizontal then vertical; each pass performs `(+8) arithmetic_shift_right 4`, narrows to i16, then feeds the next pass |
| Writes | only active output samples; padding is preserved |
| Errors | dimension, stride, length, overflow, or allocation errors are returned before any destination writes |

For an axis of source length `n`, each output is centered at source position
`2*k`. The first output is `[11,4,1]`; interior outputs are `[1,4,6,4,1]`.
Odd `n` uses `[1,4,11]` at its last sample. Even `n` uses `[1,4,6,5]` at
center `n-2`, followed by `[1,15]` at center `n`. The kernel uses i32
accumulation. The native rounded value is narrowed to i16 after each pass;
the helper does not apply the saturating `[-32767,32767]` clamp used by other
fixed-point paths.

## Oracle-derived tests

`native_color_reduce.py --fixtures` captures the source and exact destination
pixels from the pinned original ELF. The Rust unit test loads those captured
pixels rather than computing an expected result with a second copy of the Rust
formula. The eight fixtures include 3x3, 4x4, 5x4, 17x3, 18x4, 33x5, 34x6, and
a 17x5 alternating `-32768`, `32767`, `-1`, and `0` input. They cover odd/even
right and bottom edges, small extents, and widths around 16/32-element vector
and tail boundaries. Every case uses padded source and destination strides;
the test checks all output samples and confirms destination padding stays at
its sentinel value.

The self-contained Rust fixture is
[`tests/fixtures/native_source_reduce.json`](https://github.com/Persie0/PhotosphereCleanroom/blob/830a8efc077dfc7ed763d0f8a7a93299b7466ffa/tests/fixtures/native_source_reduce.json).
It contains only numeric dimensions and input/output pixels, with no ELF
metadata or build-time dependency on the private research tree. Its SHA-256 is
`a9fe06cf66860686a3078293c8552c5f29aa94f62ee5d9fc283401c9336e6be7`.
The original-oracle capture with provenance remains in
[`native-color-reduce-fixtures.json`](native-color-reduce-fixtures.json).

The fixture generator continues to assert its output against the independent
two-pass equation and verifies the pinned ELF hash before emulation:

`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
The binary was restored from the private
`research/native-fixture-878feb4a` branch at
`ceff85d80605a108ea844d0f55597d821f2eb2e0`, as recorded in
[`artifacts.md`](artifacts.md); an earlier source-ref label in the builder
report was corrected to this verified fixture source.

A separate Rust test rejects too-small dimensions, short source/destination
buffers, too-small strides, and wrong output dimensions, then checks that the
destination remained byte-for-byte unchanged. Scratch/output allocations use
`try_reserve_exact`; all output is staged before active destination rows are
committed.

## RED/GREEN and reproduction

The RED test was added first and run before implementing the API. It failed at
compile time because `reduce_source_plane_i16` was not yet defined, as
expected. Captured log: [`native-reducer-red.log`](native-reducer-red.log).
After implementation, both reducer tests passed. Captured log:
[`native-reducer-green.log`](native-reducer-green.log).
The full `fixed_point::tests` module also passed 19 tests (captured in
[`native-reducer-module-tests.log`](native-reducer-module-tests.log)). The
native fixture replay passed all 8 fixtures, and the existing native shape
corpus replay passed all 169 cases with the pinned ELF hash.

Run from `engine186/` with the task-local toolchain and target directory:

```sh
RUSTUP_HOME=/workspace/scratch/a2ee55373e22/toolchain/rustup \
CARGO_HOME=/workspace/scratch/a2ee55373e22/toolchain/cargo \
CARGO_TARGET_DIR=/workspace/scratch/a2ee55373e22/target186-native \
CARGO_INCREMENTAL=0 \
/workspace/scratch/a2ee55373e22/toolchain/cargo/bin/cargo test --lib fixed_point::tests::source_reducer
```

Native direct-oracle probe commands, from the workspace root:

```sh
python3 research/photosphere/checkpoint186/native_color_reduce.py --fixtures
python3 research/photosphere/checkpoint186/native_color_reduce.py
```

The first writes the eight captured fixtures in
[`native-color-reduce-fixtures.json`](native-color-reduce-fixtures.json); the
second replays the prior 169 odd/even dimension pairs. Both enter native
`0x3a4740` and intercept only the temporary-image constructor and unused
temporary wrapper destructor described in
[`native-color-builder.md`](native-color-builder.md).

## Limits

This port proves and implements only the higher-level signed-i16 reducer
contract. It does not establish or emulate base-plane construction, chroma
resize ownership, `0x3297ec` full builder layouts, level-zero prediction at
`0x3a3d48`, residual phase branches, or collapse behavior. It has not been
connected to production image construction. The parent agent is independently
rerunning the native oracle before accepting the port.
