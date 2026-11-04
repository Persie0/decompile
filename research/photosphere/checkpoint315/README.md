# Checkpoint 315 — unequal initial output-vector descriptors

The original Google Camera 8.8.225.510547499.09 ARM64
`liblightcycle.so` (SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`)
uses two **independent** `std::vector<int32_t>` outputs in
`0x3145c8`: bin indices (`x19`) and mapped affine indices (`x20`).
Checkpoint314 used equal initial capacities for both; that cannot
exercise one-sided reallocations or independently retained allocations.

`native_original_asymmetric_vectors.py` extends checkpoint314's
source ARM64 execution harness with independent beginning capacity and
previously populated length for each output descriptor. The original
function clears the logical end of both vectors at entry but retains
each allocation. Eight additional cases cover:

- zero accepted candidates with unequal retained allocations;
- only the bin vector reallocating and only the mapped vector reallocating;
- both vectors reallocating at different candidate numbers;
- alternating eligibility, populated prior data, fully preallocated output;
- original capacity boundaries at 0, 1, 3, 7, 8 and 12 slots.

The harness executes original ARM64 capacity branches and affine
mapping. An independent Python checker asserts the exact observed
allocation order, `max(length+1,2*capacity)` capacity progression,
copy bytes and old i32 values, release count, final vector lengths
and capacities, and original machine-code observation PCs.

**Limits:** Local allocation/release helper bodies, imported
`memcpy` and `fmodf` implementations are ABI-correct test
stubs. This does **not** verify device Bionic or real captured
images, camera calibration, process-global random sequences,
seam ownership or final JPEG/pixels. Companion Rust implementation
remains an isolated source-derived parity model; this checkpoint
must not be described as production 1:1 Photo Sphere parity.

Run (from the decompile checkout parent):

```sh
PYTHONPATH=research python3 research/research/photosphere/checkpoint315/native_original_asymmetric_vectors.py original.so --output checkpoint315-original-asymmetric-vectors.json
```

Any GitHub Actions validation must run only in public
`Persie0/Playground` and use private source checkouts read-only with
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
