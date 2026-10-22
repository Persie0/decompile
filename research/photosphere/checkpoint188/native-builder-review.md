# Independent review: checkpoint188 native pyramid builder

## Result

The checkpoint188 harness and corpus pass an independent rerun against the pinned ELF. The nine cases compare 17 generated signed-i16 planes (1,174 pixels total) plus the base residual against a composition of original native routines; every checked byte matches. Each main builder emulation returns with PC at the configured `0x70000000` sentinel, and the native-entry counts match the per-level call structure. I found no filtering or residual arithmetic stub in the harness.

## ABI, scaffolding, and execution boundary

The call setup matches the observed entry layout: `x0` is builder storage, `x1` the byte-image wrapper, `x2` the base x offset, `x3` the requested level count, and `x4` the options block. The wrapper points at a descriptor at `+8`; the descriptor fields used here are data at `+0`, width at `+8`, height at `+0xc`, and signed byte stride at `+0x14`. The test sets base offset and option bytes to zero, uses a padded source stride (`width + 5`), and initializes the builder's vector-shaped fields with bounded backing buffers and capacities. The builder itself extends/populates those initially empty vectors.

The intercepted code is limited to support plumbing: bounded allocation (`0x3f19f4`), image descriptor and plane allocation (`0xf0b28`), vector zero-fill/copy (`0x3fbba0`, `0x3fbb60`), and destructor return (`0x3f1a98`). The copy, region-view, predictor, reducer, residual, and builder functions execute from the ELF. The output planes start with a sentinel fill; the intercepted image constructor does not calculate or filter their pixel values.

The harness's tag handling for `0x80000010` is consistent with the original constructor helper `0xf0c44`: it masks the sign/flag bits when deriving bytes per sample, yielding two bytes for a one-channel signed-i16 plane. This produces a `2 * width` row stride. The builder creates more image wrappers than its pyramid level count because temporary wrappers and region views also use the constructor; the added review instrumentation checked that all `0xf0b28` instruction entries across the builder and direct-comparison emulations equal the image-constructor support events recorded by the harness. For example, the 3×3, two-level case has 8 constructor entries in the main builder emulation and 12 across all four emulations, matched by 12 support events. These are expected scaffolding calls, not additional generated pyramid planes.

## Native call and output checks

The independent instrumentation reran all nine corpus inputs and recorded instruction counts per emulation, separating the main builder run from the later direct comparisons. In every case, `0x3297ec`, base copy `0x329d24`, base predictor `0x3a3a8c`, its kernel `0x3a3d48`, and base residual `0x325e50` each execute once. For `N` levels, the later reducer wrapper `0x3a3b48`, its target `0x3a4740`, and inter-level residual `0x3269ac` each execute `max(N−2, 0)` times. Every main run reaches the sentinel with no Unicorn exception or invalid memory access.

The corpus rerun compares the active-byte base copy before residual, final base residual bytes, base signed-i16 prediction, and every generated signed-i16 plane against the direct native component composition. The composition uses the original region-view/predictor/residual routines on equivalent descriptors. Equality is byte-exact for all 1,174 i16 pixels and all base residual cases. This is a useful independent harness check, though it does not constitute a second implementation of the numeric filter math.

## Limits and provenance

These results establish the zero-origin, zero-options path with grayscale 8-bit ramp input, padded input rows, and 2–4 levels over small odd/even and vector-tail dimensions. They do not establish nonzero origin behavior, production chroma plane footprints, camera-derived resize geometry, full renderer plane layout, downstream collapse/blend behavior, broader source formats, or device performance.

The ELF SHA-256 is `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Reproduction used `native_builder_corpus.py` followed by `native-builder-review.py`; both completed successfully. The review instrumentation is `native-builder-review.py`, with results in `native-builder-review.json`. SHA-256 values at review time: probe `be75c3e12d00b1f481e8da8687171a42971f9f4cd33a47990fae097d1fe1091a`; corpus runner `c29883fec4e26302af67189a1c96b5e060d3eb8f8eb599bdb26fc9d377eaf492`; review instrumentation `259b484b3aabfa807566190b67ab977d8673e38df354386c2dcad6ef6e495856`; numeric corpus `f5cb01a0af0fde2c445a3d1d86f3b4fa40d7543d68db0b5e429970ed09343c7f`.
