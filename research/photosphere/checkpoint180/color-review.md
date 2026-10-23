# Checkpoint 180 native color port review

## Scope

Reviewed `engine/src/native_color.rs` and its `lib.rs` registration against the verified native conversion contract in `source-planes.md`. The helper remains crate-private and is isolated; it is not yet wired into the production YUV pipeline.

## Findings

No correctness or safety defects found in the reviewed helper.

- The signed Q22 coefficient bit patterns match the checkpoint table. The explicit `u32 as i32` conversions preserve the negative Cb/Cr coefficients, and the positive coefficients remain in range.
- The Y bias is `2^21`; Cb and Cr use `128 * 2^22 + 2^21`. Each product and accumulation is performed with 32-bit semantics, then cast to `u32` for a logical right shift by 22 and capped at 255. For RGB8 inputs, the exact coefficient extrema plus bias remain nonnegative and below the 32-bit wrap boundary; the cap yields the documented 0..255 plane values without needing a lower clamp.
- All dimension, row-stride, checked row-byte, required-buffer-length, and slice-length validation completes before any destination mutation. Per-plane row offsets are bounded by those checked lengths. Destination strides are independent, active pixels are written only, and padding is preserved. The three mutable slice arguments cannot alias under safe Rust borrowing.
- The `usize` source-stride API deliberately supports top-down slice traversal and omits negative strides. It accepts nonnegative padded strides and does not claim parity for native signed-stride reverse traversal.

## Verification

- `cargo test --lib native_color` passed all five focused tests, including distinct short Y/Cb/Cr buffer cases, arithmetic overflow, input/layout failures, independent padded strides, and padding preservation.
- Ran the verified Unicorn oracle (`source_planes_oracle.py --random 512`): its 522 scalar pixels and 27-pixel padded-row case matched its fixed-point expression with zero mismatches.
- Reproducible Rust/native differential: `python3 tools/photosphere/checkpoint180/color_rust_differential.py --rust-source engine/src/native_color.rs --rustc toolchain/rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu/bin/rustc`. This generated a deterministic 64×16 RGB corpus with source stride 197 (seed `0x180c0de`) and matched all 1,024 pixels across all three planes byte-for-byte. Corpus SHA-256 (source, native planes, tie source and planes): `d26aaea35a1ce890d9eb3ffd3b3ecb3a905352b4aa62b32a538c0b5a74a61009`. The script verifies the pinned ELF SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` and accepts `--rust-source` to select the module under review.
- The same harness checks Cb and Cr exact half-LSB cases `(1,1,2)` and `(2,1,1)` against native oracle outputs. The Rust helper matches the native round-up-at-half results, including Cb/Cr outputs 129 for the tied plane.

## Boundary

This review establishes the isolated RGB8-to-full-resolution Y/Cb/Cr conversion only. It does not establish chroma downsampling, signed pyramid-plane centering, or end-to-end YUV integration behavior.
