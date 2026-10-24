# Checkpoint216: actual serial warp and color source worker

The private app adapter now composes original source clipping, ROI-anchored FastMapper behavior and the recovered color worker. Nine original-entry cases compare 552 point callbacks, 100 cumulative plane hashes/metadata and 13,890 complete final RGB bytes. The full original chain executes with one mapping thread; only point coordinates and declared storage/logging services are supplied.

The prior thread-runtime blocker was caused by the checkpoint215 harness passing ten as the constructor's thread-count argument. Both original constructor cases and the exact instruction/field handoff are retained here. This is a correction to the previous probe interpretation, not a replacement threading implementation.

Files:

- `native_source_worker_probe.py` and `native-source-worker-fixtures.json`: original `0x32114c`, actual serial `0x33ea50`, extension, conversion, builders, masks, occupancy, accumulation, normalization, collapse and RGB export. Nine cases, ten source submissions, eight active contributions and 1,383 sampler calls. Each sample record is `[patch_x, patch_y, source_x_f32_bits, source_y_f32_bits]`; output coordinates derive from the sampler destination pointer, not scratch argument registers.
- `native_thread_contract_probe.py` and `native-thread-contract.json`: actual factory arguments, stored fields and bounded disassembly of the serial/parallel branch.
- `implementation-plan.md`, `progress-ledger.md`, `product-review.md`: decisions, workspace recovery, corrections, rejected scope and author review.
- `source-pin.json`, `source-proof.json`, `probe-validation.json`: original/source/workflow pins and product comparison. All 143 product files match the tested source.
- `rust-all-targets.log`: grouped local suite, 359 checks across 17 targets.
- `artifact-manifest.json`: bytes and SHA-256 for every other file in this checkpoint directory.

Reproduce from research base `44d98cb7ccac2fb0895af9865b927c8f25119933` plus this checkpoint. Keep the existing checkpoint188/209/210/211 Python helpers and hash-pinned `research/native/liblightcycle.so`. Install `requirements.txt`, then run the two probe scripts. No original ELF, decompiled dump or user image is placed in the public runner repository. The worker VM preallocates occupancy capacity 511, supplies image/memory allocation and skips the inherited nonfatal logger at 0x325150 plus degenerate-ROI logger 0x323560. It does not emulate hash-table growth, allocator failures, Bionic synchronization or actual camera calibration. Native pixel arithmetic and warp/worker control flow are not replaced.

The app's live renderer selection is unchanged. Actual source-camera constructor/session pointer identity and calibration, upstream seam labels/bounds, global native-canvas memory integration, wrapped/parallel whole-worker coverage and physical photo/UI/timing/encoding equality remain open. Four Y levels, contrast level two, no wrapping and controlled point coordinates define this new corpus. No full 1:1 or dark-frame cause claim follows.
