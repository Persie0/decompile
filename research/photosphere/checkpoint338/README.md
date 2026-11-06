# Checkpoint 338 — original estimator→FOV deep-copy pair transfer

## Resolved upstream-to-FOV ownership link

Original Google Camera 8.8.225.510547499.09 ARM64 liblightcycle.so,
SHA256 878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1.

Checkpoint334 proved that the original factory stores the FOV owner's
address in the estimator at +0x270. Checkpoint332 proved that the
original collector reads the FOV owner+0x48 pair-vector header, which
also appears as the registration configuration+0x68 header.

**Checkpoint338 establishes the missing explicit transfer, not an
alias of the two vector headers.**

The original finalizer and camera update both load:

| Stage | Finalizer | Camera update | Meaning |
| --- | --- | --- | --- |
| FOV-owner load | 0x11ec00 | 0x11ee4c | LDR [estimator+0x270] |
| Destination header | 0x11ec04 | 0x11ee54 | FOV-owner+0x48 |
| Alias guard | 0x11ec08/0c | 0x11ee58/5c | Skip if destination equals protected original pointer |
| Source begin/end | 0x11ec10 | 0x11ee60 | LDP X1,X2,[estimator+0xf8] |
| Assignment call | **0x11ec14** | **0x11ee64** | **BL #0x124098** |

Additionally, source camera update at 0x11ee50 checks the owner
pointer for NULL before accessing owner+0x48. The bounded
finalizer window does not have an equivalent null-owner guard.

Exact original ARM64 opcode/FDE survey:
[public Playground #42266227523](https://github.com/Persie0/Playground/actions/runs/42266227523),
**5 FDEs and 8 original opcode pins passed**.

## 128-byte vector deep-copy assignment: original 0x124098

Original EH-frame FDE: **0x124098–0x12429c**, 129 instructions.

| Original instructions | Verified semantics |
| --- | --- |
| 0x1240b0–0x1240d4 | Compute source 128-byte record count and compare with destination capacity |
| 0x1240d8–0x124155 | Insufficient capacity: destruct/reset destination, allocate new buffer, deep-copy each record with 0x1246e8 |
| 0x12415c–0x1241e8 | Capacity fits: update original existing records and nested arrays in place |
| 0x1241f0–0x124220 | Append new tail records with original 0x1246e8 where source length exceeds old length but fits capacity |
| 0x124228–0x124290 | Destroy surplus destination records when assigning a shorter source |
| 0x12424c | Normal return |

**Important distinction from checkpoint328 append growth:** vector
**assignment** with source record count greater than destination
capacity first clears/destroys the destination header, then allocates
**exactly new_count × 128 bytes**, *not twice the previous capacity*.
If source count fits existing capacity, no outer allocation is needed.

Assignment preserves full original **u32 status at +0x40**, signed i32
endpoints at +0x44/+0x48, first 40 prefix bytes and record order.
The source remains byte-identical. Destination records occupy their own
128-byte buffer. Nested owned vectors of 28-byte elements at +0x50
and 36-byte elements at +0x68 are allocated and deep-copied instead
of sharing source array pointers.

The original record constructor 0x1246e8 is source-executed within
0x124098 on growth and new-tail paths; in-place assignment uses the
original nested 0x124330 / 0x124510 routines.

**Bounded test ABI:** imported allocation, free, memcpy, and opaque
+0x28 C++ member copy/assignment are replaced with test-only stubs.
The remaining actual original ARM64 vector/record source code executes
unchanged. Existing destination nested arrays were empty in the tested
cases; reusing allocated preexisting nested elements remains untested.

### Source-executed helper evidence

[Public Playground #42267227150](https://github.com/Persie0/Playground/actions/runs/42267227150):
**25 source-original helper scenarios, 18 opcode pins passed.**

Cases include 0/1/2/3 output records, unusual/high-bit statuses,
new allocation, reuse of spare capacity, overwrite, shortening,
new buffer when capacity insufficient, 28/36 nested arrays with
in-place overwrite, shrink, reuse and new-buffer growth.

Exact source request samples:

| Source vs destination | Original outer capacity | Original malloc requests |
| --- | ---: | --- |
| Three records assigned to empty vector | 3 | 384 bytes |
| Three assigned over two records, capacity two | 3 | 384 bytes and free old |
| One assigned to capacity-three vector | 3 | 0 outer bytes |
| One record with two nested28 rows and one nested36 | 1 | 128, 56, 36 bytes |
| Same with existing destination capacity one | 1 | 56, 36 bytes |

## Joined original finalizer/camera-update execution

The same [run #42267227150](https://github.com/Persie0/Playground/actions/runs/42267227150)
executed **14 caller→transfer cases with 13 additional opcode pins**.

The original finalizer starts at **0x11ec00** and runs through
**0x11ec18** (after the original BL 0x124098 returns), or stops
at **0x11ec3c** when the original destination alias guard skips.
The original camera-update window starts at **0x11ee4c** and
runs through **0x11ee68**, or stops at **0x11ee8c** when its
null-owner or alias guard skips.

The caller's real LDR/ADD/CMP/LDP/BL instructions and the deep-copy
helper execute on the *same source and destination native memory*.
The test asserts untouched original source data, exact original
destination status/endpoints and independent output ownership.
It includes null-owner and protected-destination skip cases.

This resolves the **ownership-transfer** question, but NOT the
source producer that originally creates estimator+0xf8 records.
Only the bounded transfer windows execute: original AddImage,
complete finalizer, Ceres numerical optimization and real
photo capture are not run.

### Additional, separately owned vector outputs

The adjacent source finalizer/update code also assigns:
- FOV owner+0x60 from estimator+0x110 through 0x124880,
  with a 24-byte record element stride;
- FOV owner+0x78 from estimator+0x128 through 0x12512c,
  with a 12-byte element stride;
- FOV owner+0x90 from estimator+0x140 through 0x12512c,
  with another 12-byte element stride.

These additional callsites are **statically** established by
the same scan, but their complete input/output semantics have
not been source-executed in checkpoint338. The paired vector
metadata is not permission to assume any image or pose semantics.

## Rust companion

The isolated module
PhotosphereCleanroom/src/native_fov_pair_transfer.rs
implements source-derived assignment using the verified
NativeFovOutputRecord owned fields from checkpoint328.
It preserves original logical capacity and branch traces,
constructs separate owned nested arrays and deliberately
rejects reuse/destruction of untested already-populated
destination nested buffers.

The separate wrapper models the native finalizer/camera-update
null-owner and alias guards. **This is not wired into live
FOV calibration, registration or panorama stitching.**

The source-based fixtures:
- tests/fixtures/native_original_pair_transfer_338.json (25 cases);
- tests/fixtures/native_original_pair_transfer_caller_338.json (14 cases).

Reproduction scripts:
- research/photosphere/checkpoint338/scan_original_pair_transfer.py
- research/photosphere/checkpoint338/native_original_pair_transfer.py
- research/photosphere/checkpoint338/native_original_pair_transfer_caller.py

All Actions run only in **public Persie0/Playground** with pinned
read-only private checkouts and token fallback
secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN.
Original proprietary APK/ELF files are not committed or uploaded as artifacts.

## Remaining source-parity gates

1. Identify original 128-byte estimator-owned pair **creator** and
   its matcher/RANSAC/refit status provenance, not just transfer.
2. Verify original opaque +0x28 nested member copy/assignment,
   existing nested destination reuse, and the auxiliary vector
   transfer functions.
3. Execute complete original Ceres camera calibration and rosette
   update using real image and camera metadata.
4. Verify seam provenance, original device execution and final
   panorama pixels before claiming full 1:1 parity.
