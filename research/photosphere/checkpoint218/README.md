# Checkpoint218: complete camera reconstruction and overlap budget

The original no-correction constructor/initializer now executes through clone, resize and pixel operations; checkpoint217 intercepted the initializer. Eleven cases retain 43 states, 387 camera words, 258 projection validity results, 290 valid projected scalars and 516 inverse scalars. Original clone sources are unchanged. The only math replacement is imported tanf (Python host math rounded to float); this does not prove Android/Bionic or calibrated-device pixel equality.

The private `NativeLinearCamera` preserves stored radians/current intrinsics/cached reciprocals and exposes reconstruction separately from Rust value copying. Compatibility fixes follow reciprocal multiplication, unchanged-width identity, zero-height shrink, float-before-subtract centers and the native degree conversion multiplier. Fifty recorded inverse pixel pairs differ from the former division formula, including repeated states rather than unique image defects.

The strip follow-up finds nine retained original dispatch rectangles of 5002x1000 that the former five-million-pixel cap rejected. The shared fixed budget is now 5,032,768 pixels, allowing a native core plus two columns through height16,384 without moving native strip boundaries or mapper anchors. RGB is bounded to15,098,304 bytes; maximum grid payload is8,052,448 bytes (<8MiB). This does not prove complete large-image split output or global process memory.

- `native_linear_clone_probe.py`, `native-linear-clone-fixtures.json`, `native-linear-clone-probe.log`: complete native initializer, clones, resizes and point methods, with declared tanf/storage services only.
- `arithmetic_counterexamples.py`, `arithmetic-counterexamples.json`: replay the former divide formula against measured inverse outputs; eight examples retained.
- `strip_overlap_budget_probe.py`, `strip-overlap-budget.json`, `strip-overlap-budget.log`: original call-dimension provenance, 21 retained split calls / nine former rejections, bounded RGB/grid shape evaluation. This is dimension/resource arithmetic, not large-image execution.
- `implementation-plan.md`, `progress-ledger.md`, `product-review.md`: decisions, source restoration, late strip finding, author review and limits.
- `source-pin.json`, `source-proof.json`, `probe-validation.json`: exact native/app/workflow pins and all147 product files. The camera-only preliminary source/run is retained separately from the final camera+overlap source.
- `rust-all-targets.log`: final grouped suite,366 checks /17 targets. `rust-camera-only-preliminary.log` is the earlier365-check group and is not recounted as new tests.
- `artifact-manifest.json`: hashes and bytes of every other checkpoint artifact.

Reproduce with the pinned research base plus this checkpoint, the existing checkpoint188/209/210/211 runtime helpers and hash-pinned `research/native/liblightcycle.so`. Install `requirements.txt` and run the camera/counterexample scripts. The strip script accepts an explicit path to the pinned product `tests/fixtures/native_blend_bounds.json`; its default is the sibling engine218 checkout. No original ELF, decompiled dump or photograph is placed in the public runner.

Camera factory/renderer selection is unchanged. The explicit type covers null correction and checked finite FOV/geometry; zero-width/singular inputs and normalized-height resize from zero height remain rejected. Default wrappers use platform f32::tan; numeric tests inject measured tangent results. Actual FOV/later correction state, full seam/native-canvas integration, native-YUV live selection, encoding and real-device capture/UI/exposure/timing comparisons remain open.
