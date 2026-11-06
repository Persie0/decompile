# Checkpoint 329 — original FOV collector to acceptance gate

Binary: Google Camera 8.8.225.510547499.09 ARM64 `liblightcycle.so`,
SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Executed original instructions

[Public Playground run #42156887530](https://github.com/Persie0/Playground/actions/runs/42156887530)
passed **12 test cases with 12 exact ARM64 opcode pins**.
The bounded harness executed original machine-code bodies for:

1. `0x318770`: the **complete pair collector**, from entry through
   its normal return, for synthetic input records with ordered endpoints
   (including zero-input, unmatched, negative-index, direct-insert and
   growth scenarios).
2. `0x3170a4`: the **selected-record helper**, with explicit
   external string and nested-vector helpers stubbed.
3. `0x1246e8`: the complete result-record copy constructor, with
   opaque member and memory-service calls stubbed.
4. `0x318b28`: complete vector growth, including relocation
   of old 128-byte output records, when needed.
5. `0xf10ec..0xf1174`: the **original FOV acceptance-gate
   instructions**, applied to the *same actual memory* returned by
   the collector. The original model's virtual getter was replaced
   with deterministic ABI stubs returning float32 72.25.

The output vector and status gate share live emulator memory; the
status-gate input is **not reconstructed** from Python expected values.

The experiment's source file is
`research/photosphere/checkpoint329/native_original_collector_gate.py`.
It requires the checksum-pinned ELF, not committed here.
Reproduce:

```bash
python3 -m pip install capstone unicorn
python3 research/photosphere/checkpoint329/native_original_collector_gate.py \
  original.so --output checkpoint329-integrated-collector.json
```

## Source-observed cases

| Case | Records constructed | Native allocation bytes | Gate |
| --- | ---: | --- | --- |
| Empty input; unmatched input | 0 | none | accepts |
| Single matching first endpoint, zero status | 1 | 128 | accepts |
| Single matching second endpoint, high-bit status | 1 | 128 | rejects index 0 |
| Later selected record, status 1 | 1 | 128 | rejects index 0 |
| Three matching, all zero | 3 | 128, 256, 512 | accepts |
| Three matching, first nonzero | 3 | 128, 256, 512 | rejects index 0 |
| Four matching, second nonzero | 4 | 128, 256, 512 | rejects index 1 |
| Three matching, last nonzero | 3 | 128, 256, 512 | rejects index 2 |
| Three matching, output capacity preallocated as 4 | 3 | none | rejects index 1 |
| Two matching negative-index records | 2 | 128, 256 | accepts |
| Unmatched reversed-index record, later valid match | 1 | 128 | accepts |

All original outputs carry *full u32 status words* at +0x40 and
signed i32 endpoints at +0x44/+0x48. The outer vector doubles
capacity at the expected boundaries, and direct insertion uses
preallocated slots without new outer allocations. The original
gate rejects the **first nonzero status**, not merely the low bit.
The two getter calls execute only when all selected statuses are zero.

## Source execution limitations

- Synthetic input records, not real registration output.
- The original registration producer, real camera model getter,
  camera optimizer, and device pipeline were not executed.
- Original calls to the allocator/free/memcpy boundaries and opaque
  copy helpers (`0x3f2d5c`, `0x3cd2bc`, `0x124330`,
  `0x124510`, `0x3f1e70`) are stubbed with explicit
  test-only call behavior. No nested-input data were supplied.
- The original invalid *matching* endpoint-order diagnostic path
  at `0x318928` was not run to completion; checkpoint326
  stopped at its entry. Reversed *unmatched* records are safely skipped.
- A zero-record gate succeeds only **conditional on earlier
  registration success**, which this bounded harness does not verify.
- This is not a stitched panorama, original numerical calibration,
  or end-to-end 1:1 pixel comparison.

## Rust integration

`PhotosphereCleanroom/src/native_fov_collector_full.rs` models the
validated all-match scan, append/growth sequence and status gate.
It safely rejects opaque native C++ string/vector fields rather than
shallow-copying pointers or assuming missing data. Its fixture is
a compact source-executed 12-case oracle. The app's **production
FOV calibration is unchanged** pending real producer and camera
solver verification.

All Actions run in public `Persie0/Playground` with read-only private
checkout and token fallback
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
