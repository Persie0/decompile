# Checkpoint 213 progress ledger

- Resumed after workspace maintenance. The unmerged six-investigator files were no longer present. The conversation retained their findings; no old test result is counted as fresh evidence.
- Restored app main into isolated engine213. Compared all 160 restored non-validation files with GitHub blob IDs: zero baseline mismatches. Older engine/engine189 changes are preserved.
- Recreated the native probes sequentially. Original library SHA256: 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1.
- Executed actual FastPixelMapper factory, grid construction, serial interpolation and RGB sampling: eight cases, 1,357 sampler calls, padded source/output preservation. Controlled point callback is explicit.
- Executed actual blend driver: seven cases and 33 worker calls, including five overlapping strips, false predicate and false worker. Controlled geometry/predicate/worker methods are explicit.
- Executed projected mask expansion/clipping: eight cases. Executed reference-coordinate conversion: 11 pairs. Recreated ordered wrapping: 11 cases and level-distance query: 13 cases.
- Executed 21 instruction assertions correcting renderer state ownership: state+0x10 is blender, state+0x18 is DirectPixelMapper. Direct mapper+8 is rosette, +0x10 is output camera.
- Ruling: port the float kernels into the live NativeFast10 branch, and keep the strip/bounds helpers private until the real source-unit-mask adapter is established. This preserves coverage fallback and bounded renderer memory; complete YUV equivalence remains open.
- Ruling: retain current output-width alignment. Native BlendDistance(10)=512 is proven, but the full output-width rounding caller is not. Changing width from that query alone would assume an unproven contract.
- Camera resize is a revalidation of an existing port. The prior draft claiming a new fix was based on an obsolete worktree; no camera_models.rs change belongs to this checkpoint.
- Validation and merge results will be appended after the grouped run.
- Final grouped Rust run passed 346 checks across 17 targets, with zero failures. Source proof compares 135 product blobs with 1e2d2e9915e0b00163603a1dc752a3cbe83fc457: no mismatches.
- Final author review completed without a separate agent, per sequential-work preference; no blocking findings or deferred minors. The two rulings above preserve explicit native-adapter/width-policy boundaries and their remaining parity cost.
- Local release microbenchmark: former/new scalar sampler median 34.5013/18.9281 ms per million samples (1.8228x). This is kernel-only x86_64 evidence, not phone or whole-stitch timing.
- Public Playground Android run 40043157773 started at the exact tested app source. Its final result and merge pins remain to be recorded.

- Public Playground run 40043157773 completed successfully at source 1e2d2e9915e0b00163603a1dc752a3cbe83fc457: both release JNI ABIs, APK/instrumentation builds, 16 KB alignment and 28/28 Android tests. Private logs/screenshots are retained through app PR19 into the feature branch.

- App PR18 merged at eb2f92fdbbfaae1d226839b26a03a9f02cb91b58, including private diagnostics PR19. The merged main tree again matches all 135 tested product blobs. Research indexes now retain the complete findings and final evidence.
