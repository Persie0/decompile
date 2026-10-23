# Checkpoint 180: isolated RGB-to-plane Rust port

`engine/src/native_color.rs` adds a crate-private `rgb_to_ycbcr_planes` helper. It implements the independently verified Q22 coefficients, 32-bit wrapping accumulation, logical shift, and upper cap recorded in [source-planes.md](source-planes.md). It produces three full-resolution byte planes in Y, Cb, Cr order and does not apply signed chroma centering or resize the chroma planes.

The host API takes a nonnegative `usize` source stride and three independent destination strides. Native stores its source stride as signed 32-bit and can represent reverse traversal; this top-down slice API deliberately excludes negative strides. Dimensions must be nonzero, each stride must fit its active row, and all required slice spans are checked for overflow and length before any plane is modified. Row padding remains unchanged.

The focused unit tests cover the ten fixed RGB vectors from the native oracle, multiple rows with padded source and independently padded destinations, retained padding, invalid dimensions/strides, too-short source and output slices, failure atomicity, and checked-size overflow.

## Verification

The RED run was captured by the parent task in `checkpoint180/color-red-confirmed.log`: `E0432` unresolved import of `rgb_to_ycbcr_planes` while the test module was visible and the implementation was temporarily absent. The implementation was then restored and the focused tests passed:

```sh
RUSTUP_HOME=/workspace/scratch/a2ee55373e22/toolchain/rustup \
CARGO_HOME=/workspace/scratch/a2ee55373e22/toolchain/cargo \
CARGO_TARGET_DIR=/workspace/scratch/a2ee55373e22/target180 \
CARGO_INCREMENTAL=0 \
/workspace/scratch/a2ee55373e22/toolchain/cargo/bin/cargo test --lib native_color
```

Result: 5 tests passed, 0 failed. The separate bounded native oracle remains the source of the 549-pixel differential result documented in `source-planes.md`; this Rust test suite currently exercises its ten selected vectors plus stride and safety cases, rather than embedding all 549 RGB/output pairs.
