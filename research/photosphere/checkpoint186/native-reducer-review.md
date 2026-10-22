# Independent review: signed-i16 source reducer port

Reviewed `engine186/src/fixed_point.rs`, `engine186/tests/fixtures/native_source_reduce.json`, and the provenance/contract in `native-reducer-port.md` against `native_color_reduce.py` and the pinned ELF. The port is isolated in `engine186`; the production `engine` repository is clean, and `reduce_source_plane_i16` is only referenced by its unit tests. I found no correctness blocker in the reviewed scope.

The axis kernel matches the oracle's phase table. For each output center `2*k`, it uses `[11,4,1]` at the first edge, the five-tap `[1,4,6,4,1]` for interiors, `[1,4,11]` at an odd-length last source sample, and the two even-length right-edge phases `[1,4,6,5]` at `n-2` and `[1,15]` at center `n`. The dimension contract `floor(n/2)+1` places exactly those centers in the output. Horizontal reduction runs first; every sample is rounded with `(+8) >> 4` and narrowed to `i16`, then the vertical pass repeats the same operation on those stored values. The sum stays within `i32` for signed `i16` inputs and these coefficient totals.

Strides are consistently expressed in `i16` samples. `required_len` checks stride and the last active element with checked arithmetic before indexing. Scratch and full output sizes are checked, both vectors use `try_reserve_exact`, and all output is staged before the first destination copy. Thus validation and allocation errors leave the destination untouched; commit copies only active row samples, preserving padding. The atomic-error test exercises too-small source dimensions, short source stride, wrong destination dimensions, short destination stride, and short source/destination buffers. Source/destination aliasing is excluded by Rust's slice borrowing.

The eight numeric fixtures cover minimum 3- and 4-sample extents, mixed odd/even axes, larger odd/even widths across the 16- and 32-element boundaries, and signed extremes including `-32768`. I regenerated the fixture set from the pinned native ELF and compared all dimensions, source pixels, and destination pixels with the checked-in Rust fixture: all eight matched exactly. The native generator also reported its independent separable-reference and destination-padding checks true for each case. The targeted Rust tests passed: 2 passed, 0 failed.

The main coverage limit is that the Rust test replays eight captured cases, while the additional 169-case corpus cited in the port report validates the native probe/reference rather than this Rust function. The eight Rust fixtures cover every distinct edge phase and useful tail sizes, so this is a coverage limitation rather than a found defect. The function remains crate-internal and is not wired into production image construction; the separate level-zero predictor and builder ownership are outside this review.

Verification evidence:

- ELF SHA-256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
- Rust fixture SHA-256: `a9fe06cf66860686a3078293c8552c5f29aa94f62ee5d9fc283401c9336e6be7`.
- `python3 research/photosphere/checkpoint186/native_color_reduce.py --fixtures`: regenerated and exact-compared all 8 cases.
- From `engine186/`, targeted `cargo test --lib fixed_point::tests::source_reducer`: 2 passed, 0 failed.
- `git -C engine status --short`: no changes in production checkout. In `engine186`, reducer changes are confined to `src/fixed_point.rs` and its fixture/test; other uncommitted files in that isolated checkout belong to parallel checkpoint186 work.
