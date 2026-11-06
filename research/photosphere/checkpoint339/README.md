# Checkpoint 339 — original ARM64 pair-record producer and auxiliary 12-byte assignment

## Original source and executed evidence

Original Google Camera 8.8.225.510547499.09 ARM64
`liblightcycle.so` SHA-256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

**Major upstream provenance gap resolved.** The original
`AlignmentEstimator::AddImage` explicitly constructs and appends
the original **128-byte estimator-owned pair records**.

| Source instruction | What the actual original ARM64 does |
| --- | --- |
| `0x11dae4` | `ADD X8, X20, #0xf8`: address estimator pair-vector header |
| `0x11daec` | `STR X8, [SP,#0x28]`: save destination header |
| `0x11de1c` | Initialize float32 score accumulator to zero |
| `0x11de20–0x11de30` | Pass destination stack record, two image indices W26/W21, two original 3×3 float32 camera matrices |
| **`0x11de34`** | **`BL 0x316e24`**: source-native constructor |
| `0x316e4c` | `STP W8,W1,[X0,#0x40]`: native initial **u32 status 10** and first signed index |
| `0x316e50` | `STR W2,[X0,#0x48]`: second signed index |
| **`0x11de44`** | **`STR W8,[SP,#0x130]`**, after `MOV W8,#5`: change the new record's status from **10 to 5** |
| **`0x11de48`** | **`BL 0x3171cc`**: append original record to the **estimator+0xf8** vector |

The real `0x3171cc–0x3172a4` append helper checks signed
`0 <= first_image_index < second_image_index`; then constructs
a 128-byte record with original `0x1246e8` when capacity is
available or tail-dispatches to original `0x318b28` grower.

The constructor initializes the 3×3 float32 rotation at
record `+0x00..+0x23`, initial zero float32 score at `+0x24`,
status at `+0x40`, signed endpoints at `+0x44/+0x48` and
empty nested 28-byte/36-byte owned vectors at `+0x50/+0x68`.
On the **15 tested synthetic rotations** the new 3×3
record is **second_cameraᵀ × first_camera** (NOT
first × second). Identity/±30° Z, 90° X/Y and mixed
axis inputs were tested against the source's exact nine
binary32 output bitwords, including f32 sin/cos residuals.

### Genuine original ARM64 source execution: creator → FOV transfer

[Public Playground original #42308493171](https://github.com/Persie0/Playground/actions/runs/42308493171)
**PASSED 15 synthetic cases with 24 exact opcode pins**.

The harness
`research/photosphere/checkpoint339/native_original_pair_creation_join.py`
runs these original machine-code bodies on **the same original
native-memory source records**:

1. Original AddImage `0x11de1c–0x11de4c` executes
   original `0x316e24` pair constructor.
2. Original ARM64 overrides status from **10 to 5**.
3. Original `0x3171cc` appends into actual synthetic
   `AlignmentEstimator+0xf8` vector, invoking original
   `0x1246e8` and `0x318b28` on appropriate capacity paths.
4. Original finalizer **`0x11ec00–0x11ec18`** reads
   estimator+0x270 owner, destination owner+0x48,
   estimator+0xf8 begin/end and invokes original
   **`0x124098`** deep-copy assignment.
5. Source verifies FOV destination's independent storage,
   *all* existing and newly constructed pair statuses,
   signed image indices, first 40 data bytes and empty
   nested ownership descriptors; verifies that source
   estimator bytes were not modified by FOV copy.

Unlike the prior checkpoint338 helper-only synthetic-record
test, **the records arriving in FOV memory here were
actually constructed by original AddImage native ARM64**
within the same emulated memory. This closes the main
source-level 128-byte record **producer → estimator owner
→ FOV collector owner** chain.

Examples:
- Empty source: record (0,1), status 5; native append malloc
  128 bytes, FOV deep-copy malloc 128 bytes.
- Two existing records with full capacity 2:
  128-byte original append grows capacity to 4 with
  512-byte request, then FOV transfer constructs 3
  records with exact 384-byte request.
- Two existing records with capacity 4: original append
  reuses storage, FOV assigns 3 records with 384 bytes.
- Distinct prior high-bit `u32` pair status remains untouched
  while new record is status 5.

**Strict boundary:** This test starts at the AddImage
record-constructor window after its normal matcher/graph
selection. The two 3×3 camera matrices and prior estimator
records are synthetic. The earlier image decoder,
real descriptor matching/RANSAC, full AddImage completion,
complete original finalizer, Ceres, Bionic and physical
Android capture/output **do not execute in this probe**.
The primitive native constructor and pair-copy bodies are
unmodified; only external allocator, free, memcpy and
opaque +0x28 C++ member-copy implementation are test shims.
The new status **5** here is *not* a claim all final
registration edges have status 5; later graph marking,
score adjustment and optimization can mutate records.

For the upstream source disassembly, see
`research/photosphere/checkpoint339/trace_original_pair_upstream.py`
and `scan_original_pair_producer.py`.

## Adjacent 12-byte auxiliary-vector assignment

[Public Playground original #42307394507](https://github.com/Persie0/Playground/actions/runs/42307394507)
**PASSED 18 original native `0x12512c` assignment cases,
13 opcode pins**, plus 12-function producer/callgraph survey
and 11 opcode pins. [Original extended survey
#42307727066](https://github.com/Persie0/Playground/actions/runs/42307727066)
passed 7 full original producer/helper FDE windows.

Source camera-update callsites:
- `0x11ee74–0x11ee7c`: estimator+0x128 →
  FOV-owner+0x78 through `0x12512c`;
- `0x11ee80–0x11ee88`: estimator+0x140 →
  FOV-owner+0x90 through the same `0x12512c`.

Source finalizer has equivalent calls at
`0x11ec24–0x11ec38`. These are distinct vectors
with **12-byte element stride**—not pair-record statuses.

The original helper `0x12512c–0x1252d4` was executed
with 0/1/2/3/4/5/6 synthetic 12-byte rows, including
empty vectors, no capacity, spare capacity, in-place
overwrite, append, shrink and reallocation.

- If source count exceeds destination capacity, source
  allocates **exactly source_count × 12 bytes** and copies
  the entire source through imported memcpy; frees previous
  allocation if one was present.
- If capacity suffices, original source memmoves
  **min(old_count,new_count) × 12 bytes** over existing
  rows, then appends any tail using imported memcpy.
  When shrinking, it retains original capacity.
- 18/18 source-executed cases preserve every source
  byte and the ordered 12-byte destination payload.

Only external libc allocator/free/memcpy/memmove imports
were test-only stubs. The original callers' two auxiliary
source generators and record semantics have not been
executed or named. The further `0x124880` auxiliary
**24-byte-stride** vector assignment remains static only.

## Isolated PhotosphereCleanroom Rust models

`src/native_pair_record_creation.rs` creates the verified
initial status-5 128-byte record on bounded proper
float32 camera rotations, appends using the existing
checkpoint328 source-calibrated grower, and copies to the
FOV owner using checkpoint338 separate-vector
ownership semantics.

`src/native_aux12.rs` reproduces bounded 12-byte
assignment bytes, exact original logical capacity,
allocator/memcpy/memmove sizes and old-buffer free rules.

Source-backed JSON fixtures:
- `tests/fixtures/native_original_pair_creation_339.json`
  (15 complete original creator→FOV handoff cases);
- `tests/fixtures/native_original_aux12_transfer_339.json`
  (18 complete original native auxiliary assignment cases).

Both modules remain isolated **test/compatibility
implementations**. No production calibration or stitching
is changed, and full 1:1 device/pixel parity is not claimed.

## Remaining work

- Execute actual live camera/image-backed AddImage
  *through* original pair-record creation and normal return,
  including original RANSAC/random sampler and graph
  bookkeeping; the previous two-image path stopped at
  the synthetic estimator's invalid tree pointer.
- Source-execute auxiliary 24-byte assignment `0x124880`
  with proper nested ownership, plus source record generation
  for both 12-byte vectors.
- Execute original full numerical Ceres updates and confirm
  correspondence between constructed statuses and finalized
  FOV results; confirm original device capture, seams
  and final panorama pixel parity.

All GitHub Actions run **exclusively in public
Persie0/Playground** with SHA-pinned private read-only
checkout and token fallback
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
Proprietary ELF/APK is never included in result artifacts.
