# Checkpoint 312 — full original angular multi-bin collection

Pinned Google Camera 8.8.225 ARM64 `liblightcycle.so`
SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Source-executed operation

Unlike checkpoint311's isolated per-bin phase, this executes the
**complete original helper `0x3145c8..0x314864`** to its real
`RET`, and executes its actual direct original affine
callee **`0x313524`**, across multiple bins and paired result
vectors. The original source uses:

- A signed bin count from `[x0]`, iterating bins in ascending order.
- Per-bin single-precision midpoint phase and wrap-around
  shortest-arc comparison, with `BL fmodf` at `0x31468c`.
- Strict `B.GT` tolerance rejection; otherwise the **real**
  affine function maps signed x/y to a target index.
- One append to the mapped-index `std::vector<int32_t>` at
  `0x3146c4`, followed by the paired bin-index append at
  `0x314650`.
- Final equality check for the two vector lengths at
  `0x314838..0x31483c`; normal return at `0x314864`.

**Twelve original executable cases** with **52 actual original
`BL fmodf` callsites** and **30 actual original affine function
calls** cover zero bins, one eligible/rejected, all rejected,
all eligible, alternating, phase wrap-around, exact tolerance
equality, multi-bin mixes, and negative tolerance. Original
ARM64 selected-bin arrays and mapped-index arrays are inspected
from actual memory after the full native function returns.

The original *imported* Bionic `fmodf` implementation remains
unexecuted: a test-only RET stub returns one explicitly declared
float32 remainder per bin. Vector memory was preallocated by the
emulator to cover both original straight-line insertion paths;
native allocator/reallocation branches were **not** executed.
Neither was a real Google Camera capture.

`verify_original_multibin.py` pins **54 exact source ARM64
instructions** including both vector insertions, the original
angular comparison and original affine caller, `fmodf` PLT
import and **8,546 unwind FDEs**. `native_original_multibin.py`
generates full and compact source-original oracles.
The public Playground workflow regenerates the compact oracle
and compares every source-derived bin, imported float argument,
mapped destination and native output vector against the
companion Rust regression fixture.

## Companion PhotosphereCleanroom port

`src/native_line_multibin.rs` composes only source-verified
pieces from checkpoint310 (affine mapping) and checkpoint311
(angular phase/tolerance with an **explicitly supplied** `fmodf`
remainder), preserving original ascending bin order and
pairwise matched output arrays. It deliberately returns
`None` on unsupported affine diagnostics or invalid inputs.
It is **isolated** and is not connected to live stitching.

## Remaining parity boundaries

Actual Android Bionic `fmodf`, allocator growth, data with
nonzero existing vector contents, invalid float values, real
device camera/calibration, Bionic `rand/srand` global state,
other-thread RNG interleaving, subsequent line and seam
geometry and final pixel identity remain unverified.

No claims of complete 1:1 GCam Photo Sphere parity.

GitHub Actions execute **exclusively** in public
`Persie0/Playground`; private source checkouts are read-only,
using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
