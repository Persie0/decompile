# Checkpoint 397 — native third AddImage second-candidate descriptor frontier

Original target: GCam 8.8.225 ARM64 `liblightcycle.so`, SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Verified predecessor

Public Playground run [#42736968489](https://github.com/Persie0/Playground/actions/runs/42736968489) reached the genuine source `0x11db88` matcher BL on third AddImage with `w21=2`, `w25=1`, after first successful original pair 0→2, native 550-trial RANSAC, native full-inlier refit, 25 source-owned point rows and two reciprocal `0x122dbc` graph-link calls. The earlier source probe stopped **before** the second matcher body.

## Native source-verified opt-in experiment

The source script `../checkpoint395/native_third_original_postlink_tree_frontier.py` now supports:

```bash
PHOTOSPHERE_EXTEND_SECOND_MATCHER=1 python3 research/photosphere/checkpoint395/native_third_original_postlink_tree_frontier.py
```

The existing default mode remains the checkpoint395 frontier, so older oracles/tests do not change.

The opt-in run carries the **same unchanged original VM** beyond the native `BL 0x120600` at `0x11db88`. It checks the actual caller/callee `x0..x7` ABI, `LR=0x11db8c`, current image 2/candidate image 1, and allows original `0x1263f0` low-level descriptor matching to execute. It records the source-owned original 20-byte row vector at high-level native `0x1206e4`. The source PC is then stopped **before** the threshold branch, ray conversion, next 550-trial RANSAC, refit or graph append.

A successful source-oracle receipt must have:

- `checkpoint391_third_matcher_owned.native_pair_first_second_i32 == [0,2]`, 25 real previous native rows and two genuine reciprocal graph links.
- `checkpoint395_third_postlink.original_source_endpoint == "second_matcher_descriptor_boundary"` and its first next-candidate callsite recorded in the native source trace.
- `checkpoint397_second_matcher_descriptor.source_native_raw_match_count` consistent with source-generated `source_native_raw_match_records_20_byte_hex`; no invented match count, second robust result or triangle success.
- No original native execution exception.

**Verified result:** [Public Playground #42859600031](https://github.com/Persie0/Playground/actions/runs/42859600031) passed the original ELF identity, existing status-0 0→2 graph/point evidence, original second 1→2 matcher source ABI, and bounded descriptor-return assertions. Its original native descriptor output contains **47 real 20-byte source-owned match records**. The grouped Rust all-targets differential also passed. These verified results do **not** establish success of the second RANSAC, a second pair link, or a complete triangle. The second fixture's third image has an independent pixel buffer but copied synthetic pixels from image1; host-controlled `rand()=[0,24]×550` is used for the earlier successful 0→2 pair, NOT native Android Bionic RNG.

Production panorama processing, actual Android camera calibration, Ceres, seams and output pixel parity remain out of scope. Use one combined public `Persie0/Playground` Actions validation with SHA-pinned, read-only private checkouts, token fallback `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`, and checksum original APK/ELF before executing. Do not archive proprietary binaries.
