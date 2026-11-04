# Checkpoint 304 — Ceres virtual dispatch joins Photo Sphere optimizer to an RNG-using numerical path

## Exact original source

GCam 8.8.225.510547499.09 ARM64 `liblightcycle.so`,
SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

The new checker `verify_original_ceres_rng_bridge.py` pins original
instructions, 5 ELF vtable relocations and their original Itanium RTTI,
`.eh_frame` FDE boundaries and **the full transitive direct-call graph**.
The separate `native_original_ceres_schur_type.py` executes the
**original three ARM64 classifier instructions** at `0x1ba858/5c/60`
and the original `0x1adb7c..8c` preprocessor branch gate (including the
original `BL` and `RET`) for 12 controlled solver-type words. Neither
successor body nor the entire Ceres solve/libc is executed.

## Why the six-deep direct-call graph was not enough

The complete direct-call ancestors of the two Ceres numeric seed paths
contain 15 and 10 FDE-owned functions respectively. Original RANSAC
`0x30f860` has 6. No common ancestors exist through direct BL or
function-*entrypoint* tail-B calls. But **this does not imply independent
runtime state or no connection to Photo Sphere**.

Original function-pointer relocations now identify three of the Ceres
parents:

| Original method | Actual original class |
| --- | --- |
| `0x17d724` | `ceres::internal::SuiteSparseCholesky` |
| `0x1955a4` | `ceres::internal::DynamicSparseNormalCholeskySolver` |
| `0x1ad7f4` | `ceres::internal::TrustRegionPreprocessor` |

RANSAC ancestors' relocated methods instead belong to
`cityblock::portable::BundleAdjustedEstimator` (`0x11d570`) and
`cityblock::portable::LineAlignerImpl` (`0x303cf8`).

## A real, original virtual bridge

The Google `BundleAdjusterGlobalFocalLength` at `0x1287c0` builds
the Ceres options record and calls Ceres via `0x129564 → 0x153900`.
Original rodata at `0x622f0` provides options' initial four words
`[1,2,1,0]`, where `1` selects `TRUST_REGION`.
The original solver at `0x1527e8` loads the copied mode and calls
`0x15ee4c`. Its type-1 factory constructs a vptr `0x401470`.
The original solver calls that vptr's `+0x10` at `0x152814`;
the exact `R_AARCH64_RELATIVE` relocation resolves to **`0x1ad7f4`**.

Thus there *is* an original conditional source-level connection from
Photo Sphere bundle adjustment to the Ceres trust-region preprocessor,
despite disjoint *direct-only* graphs. This is not evidence that a
particular real capture entered the solver or seeded its RNG.

## The seed descendant is conditional, not an unconditional side effect

Original `TrustRegionPreprocessor` contains a solver-type check:
`0x1adb80 → 0x1ba858`, returning true exactly for unsigned
`w0 ∈ {3,4,5}` (12 genuine original ARM64 input cases).
On the true branch it calls `0x1aefb8`. Other conditional branches
call `0x1af5c0` at `0x1adbe8` or `0x1adc30` for type-2/type-6
configurations; that routine can call `0x17d30c`, which may reach
the numeric solver `0x2ba04c → 0x2b9a80 → 0x2bbe10`
and the default/null-config seed wrapper at `0x2bc1f4`.

Importantly, original `0x1ada24/2c` can **change the internal solver
type** during preprocessing depending on problem-dependent control flow.
The original BA options request `DENSE_SCHUR` (previous checkpoint22),
but this alone does **not** prove the run-time branch outcome or that
no other Schur implementation touches process-global libc RNG.

An original null-config seed wrapper uses argument word **4321**
(checkpoints301–303), but it remains **unproven whether or when normal
Photo Sphere capture actually reaches that seed code**.

## Validation and next step

All GitHub Actions are exclusively in public `Persie0/Playground`
with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`
for private source checkouts. No private-repo Actions.

The paired PhotosphereCleanroom regression ports only the **isolated
original Schur-type classifier** and compares it to the actual 12
original ARM64 outputs; it does not re-seed the live Rust RANSAC.

To close the runtime gap, observe real original-device preprocessor
type/branch outcomes and `srand`/RANSAC order, then reproduce Android
Bionic's process-global draw stream including any interleaving. The
existing read-only checkpoint303 device hook is a starting point;
without those measurements, no production RNG switch or output-pixel
parity assertion is justified.

## Read-only physical-device observation plan

`device-ceres-rng-trace.frida.js` optionally observes the exact original
TrustRegionPreprocessor entry/return, its output effective solver-type
words, entry into the conditional numeric helper, mode-2 config-nullness,
actual seed entry and RANSAC entry/return on a real phone. The script
must be syntax-checked before use and has **not** been executed against
any phone. It emits no images, location, JPEG bytes or sensitive input
buffers, does not hook libc draws, and never alters the RNG. Its own
instrumentation can perturb timing. The original device and library hash
must be verified separately before interpreting any logs.
