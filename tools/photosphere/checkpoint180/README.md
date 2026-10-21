# Checkpoint180 private native probes and renderer measurements

Input is the complete original ARM64 liblightcycle.so,4,286,776 bytes, SHA-256878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1. Restore it at `research/native/liblightcycle.so` using the private `research/native-fixture-878feb4a` branch manifest. Fetch complete blob content, verify each decoded part and final hash, assemble to a temporary file and rename only after validation. An incomplete4,101,952-byte intermediate was rejected during restoration; never analyze it as authoritative. Original Java is the verified12,693,580-byte ZIP recorded in the checkpoint.

From the decompile repo root, install the probe-only dependencies Capstone5.0.7, pyelftools0.33, Unicorn2.1.4 and NumPy. Scripts locate the repository root by its research/tools directories; each original execution verifies the native digest. See manifest.json and research/photosphere/checkpoint180/probe-verification.json for hashes and exact successful invocations (their original workspace paths are preserved).

- `source_planes_oracle.py`:549 RGB input/output pixel comparisons, full-resolution Q22 Y/Cb/Cr planes and padded source rows.
- `color_rust_differential.py --rust-source ../PhotosphereCleanroom/src/native_color.rs --rustc /path/to/rustc`:1024 deterministic Rust/native pixels plus exact half-ties. Requires the independent implementation source; it does not vendor that source here.
- `forward_pyramid_oracle.py`:48 feature/image horizontal rows and28 vertical edge pairs. This is not the blend color pyramid.
- `forward_mask_pyramid_oracle.py`:48 native per-level mask rows, exact byte sampling/zero fill.
- `centering_native_probe.py`:6 byte and5 signed16 merge cases; direct sign extension/sentinel behavior, not a completed converter pointer join.
- `flow_fdcc0_unicorn.py`:one original nonzero-residual Jacobian row, preallocated descriptors, no import stubs.
- `flow_equation_probe.py` and `flow_disasm.py`:separate equation/static evidence; only the Unicorn script is direct numeric native execution.
- `mask_native_trace.py` / `mask_feather_fixture.py`:concrete factory/virtual/mode ancestry versus independent arithmetic fixture. Dynamic active projection ownership remains conditional.
- `research/photosphere/checkpoint180/capture_modes_arithmetic_probe.py`:horizontal/vertical native count/step blocks, including float32 discontinuities.
- `research/photosphere/checkpoint180/final_pose_join_probe.py`:guarded bounded static pose/provider evidence.

`render_mask_bench.py BEFORE_EXECUTABLE AFTER_EXECUTABLE OUTPUT_JSON` runs the implementation's unmodified `stitch_speed` fixture in ABBA order and preserves both process CPU and wall time. Build the before binary from PhotosphereCleanroom c34530897c4a44173b26073a1502a046798c379d and the after binary from9a6c86e1a7ddda9217ce7470b2b4ce6c86121cb8, using Rust1.99.1, locked dependencies and release profile; copy executables aside before rebuilding. The fixed fixture is six1024×768 JPEGs,4096 output width,10 bands,two workers, five renders per invocation. Digests are FNV-1a over decoded RGB, not a claim of original-stock pixel equality. Wall-time samples were noisy; report all samples and the CPU follow-up separately. Component microbenchmarks are not full stitch/phone speed measurements.

All source files, raw traces, numeric cases and rejected assumptions remain private. No Google binaries, decompiled bodies or artwork are added to the independent implementation or public Actions artifacts/caches. The scripts alone do not establish end-to-end1:1 parity.
