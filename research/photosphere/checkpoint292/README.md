# Checkpoint 292 — native 36-byte pose-vector assignment through original ARM64

## Original code and source ownership

Original GCam 8.8.225 `liblightcycle.so` (SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`)
was disassembled in [public Playground #41582584713](https://github.com/Persie0/Playground/actions/runs/41582584713).
The prior checkpoint291 established a source-backed
`StandardRosette` vptr `0x40dc10`, `+0x70 → 0x3454ec`.
That method tests `x1 == rosette+0x10` for direct self-alias and otherwise
loads the begin/end pointers from `rosette+0x10` and tail-branches to the
original helper **`0x124510`**. The constructor path at `0x343f28`
also calls `0x124510` directly.

`0x124510` receives `(destination_vector,source_begin,source_end)`.
Original size/capacity arithmetic contains a 36-byte stride, including
the explicit `mov w8,#0x24` at `0x12462c` and `0x1246b0`;
the destination is a three-pointer C++ vector. Depending on
destination capacity, it reuses storage or allocates a new range,
performs byte copies, and adjusts the end pointer. A zero-length
source clears the output logical range; existing capacity may remain.

This is not the estimator's graph eligibility routine `0x11ef24`
and not evidence that GCam has a production eligibility caller.

## Original native execution

[Public Playground run #41582901226](https://github.com/Persie0/Playground/actions/runs/41582901226)
**passed 10 controlled original ARM64 cases**:

| Case | Initial destination length/capacity | Source length | Original output | Reuses original allocation |
| --- | --- | --- | --- | --- |
| empty_to_two | 0/0 | 2 | 2 | no |
| two_to_two_reserved_four | 2/4 | 2 | 2 | yes |
| one_to_three_reserved_four | 1/4 | 3 | 3 | yes |
| four_to_one_reserved_four | 4/4 | 1 | 1 | yes |
| one_to_four_reallocate | 1/1 | 4 | 4 | no |
| two_to_zero_reserved_four | 2/4 | 0 | 0 | yes |
| empty_to_empty | 0/0 | 0 | 0 | no |
| two_to_two_exact_capacity | 2/2 | 2 | 2 | yes |
| rosette_wrapper_two | 1/1 | 2 | 2 | no |
| rosette_self_assignment | rosette's own vector | 2 | unchanged | bypass helper |

Each case checks the original native return state, exact 36-byte
payload, source preservation, and bounded vector pointers; raw
output bytes are in `original-native-pose-vector-fixtures.json`.

Source and destination vectors are explicitly **synthetic**.
The emulator executes original ARM64 vector/copy/bookkeeping code
and original rosette branch instructions; allocator, free and
memmove imports are replaced by bounded host VM services.
The original full AddImage, real pose-calibration and physical
device output were **not** executed.

## Reproduction

```bash
# Pinned original ELF must be available at research/native/liblightcycle.so
python3 -m pip install unicorn capstone pyelftools
python3 research/photosphere/checkpoint292/native_original_pose_vector_assign.py
```

The new private `PhotosphereCleanroom` Rust helper represents
each native 36-byte pose as nine `u32` words and preserves raw bits
during a safe vector assignment. This is an **isolated** port with
original ARM64 regression fixtures; native C++ heap pointers and
capacity policy are not Rust API requirements or portability claims.
No production camera-selection or eligibility-filtering changes.

All Actions validation ran **only** in public `Persie0/Playground`
with checkout access through `secrets.PRIVATE_REPO_TOKEN ||
secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. No private-repository Actions.
