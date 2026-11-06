# Checkpoint 340 — status 5 → 6 source mutation and 24-byte auxiliary **tree** ownership

## Original source binary and experiments

Original Google Camera 8.8.225.510547499.09 ARM64
`liblightcycle.so` SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

- [Public Playground original run #42311581668](https://github.com/Persie0/Playground/actions/runs/42311581668):
  **15 original AddImage-producer → graph-group status writer → FOV
  deep-copy joins, 27 pinned opcodes; plus 19 original
  24-byte auxiliary ordered-tree assignments, 10 pinned opcodes;
  plus 7 complete source-original instruction window scans**.
  All passed.
- Earlier source survey [#42310540656](https://github.com/Persie0/Playground/actions/runs/42310540656)
  verified original `0x124880–0x124adc` FDE and status-writer
  function body (5 function windows). The original callback
  `0x124e14` constructor and `0x124adc` in-place copier were
  later source-disassembled fully: 198 and 206 instructions,
  respectively.
- The first 24-byte dynamic experiment had incorrectly used
  *null* as an empty C++ ordered-tree begin iterator. Its
  original constructor dereferenced address 0x1c. This was
  a **synthetic input ABI error**, not evidence of a real
  Google Camera crash. The corrected experiment uses the
  **in-object end sentinel** as the empty begin iterator.

## One native memory chain: record creation → status 6 → FOV copy

Original `AlignmentEstimator::AddImage` at `0x11de34` calls
the original record constructor `0x316e24`, which sets
initial full 32-bit status 10. Original `0x11de44` patches
that record to status 5, and `0x11de48` calls `0x3171cc` to
append it to the estimator's `+0xf8` 128-byte pair vector.

Checkpoint340 then runs the original group-selector and
status writer **on that same constructed native record**:

| Native instruction | Observed action |
| --- | --- |
| `0x317920–0x317994` | Traverse a test-supplied original-ABI vector of group record indices; select the minimum-score record |
| `0x3179a0–0x3179b8` | Apply full u32 status eligibility mask `status<=10 && ((1<<status)&0x6a1)!=0` |
| `0x3179c4` | Store binary32 `-1.0` (bits `0xbf800000`) to original record+0x24 |
| `0x3179cc` | Set nested28.end = nested28.begin, retaining capacity |
| `0x3179d8` | Store full u32 status **6** to record+0x40 |
| `0x3179dc` | Increment local marked count |
| `0x11ec00–0x11ec18` | Original finalizer fetches the actual estimator+0xf8 vector and copies it into distinct FOV owner+0x48 via original `0x124098` |

The 15 source-original cases re-use all checkpoint339 synthetic
camera rotations, 0/1/2 prior records and capacity-reuse/growth
scenarios. The source graph group contains a *single synthetic
record index*: the newly created status-5 record. The source
selector, membership lookup, original eligibility write and
FOV transfer *all execute on the same emulated memory*.

Each resulting FOV record has status **6**, score **-1.0f**,
unchanged matrix rotation/indices and separately owned record
storage. Earlier records, including full 32-bit high-bit
statuses, remain unchanged. Source original pair metadata
was not modified by copying into the FOV owner.

**Scope restriction:** the original **parent 0x3172a4 graph
partition/group builder is NOT executed here**. Original
actual-camera group membership cannot be inferred. Real
image registration, full AddImage/finalizer, numerical Ceres
optimization and final panorama pixels remain unverified.
This run uses explicit synthetic rotations and test-only
imported allocator/opaque C++ member-copy stubs. A status-6
outcome here is not permission to mark all status-5 pairs
during real-camera stitching.

Reproduce with:
`research/photosphere/checkpoint340/native_original_status_group_handoff.py`

## 24-byte record is an ordered-tree header, NOT a flat vector

Original camera update `0x11ee68–0x11ee74` passes
estimator+0x110 vector of **24-byte C++ tree-object records**
to original assignment `0x124880` into FOV-owner+0x60.
Finalizer also has the corresponding source copy.

Each outer record contains a C++ binary-tree object:

| Record offset | Verified field |
| --- | --- |
| `+0` | In-order begin iterator pointer; **empty** tree begin is the in-object end sentinel at record+8, **not null** |
| `+8` | Parent/root-pointer slot of embedded end sentinel |
| `+16` | Tree node count (u64) |

Nodes are **40-byte** objects with child pointers `+0/+8`,
parent `+0x10`, color flag `+0x18` and two u32
key/value words at `+0x1c/+0x20`.

Original code calls:
- outer vector assignment `0x124880–0x124adc` (151 instructions);
- tree assignment `0x124adc–0x124e14` (206);
- tree copy constructor `0x124e14–0x12512c` (198);
- tree destructor `0xf1728`;
- original red-black insertion rebalance `0x110170`.

These actual original code bodies are executed in
the successful 19-case corpus. Only external malloc/free/
memcpy/memmove are test-only stand-ins. The allocated
40-byte tree node preserves its original u32 key/value.
The source tree nodes and source outer descriptors remain
unchanged. The destination's tree nodes are separately
owned, not aliased.

The executed topology cases include:
- 0/1/2/3 outer records, empty trees and reserved capacity;
- 1 or 2 keyed elements copied into a new outer vector;
- reuse of spare outer capacity with nonempty source tree;
- overwrite of an empty destination tree with a one-node
  source tree; old empty-tree destruction/shrink;
- reallocation of outer vector when capacity is insufficient;
- actual ARM64 tree rebalance for one/two node insertions.

Example source original allocator requests:
- 1 empty 24-byte outer tree record: **[24]**;
- 1 record with one tree key/value: **[24, 40]**;
- 1 record with two tree entries: **[24, 40, 40]**;
- 2 outer records, first holding one tree entry:
  **[48, 40]**;
- 1 record reusing outer capacity 2, first holding
  one tree entry: **[40]** (no outer allocation);
- source copied to three records over a full
  capacity-two destination: **[72]** (3×24).

Original `0x124e14` calls real `0x110170` rebalance
on the nonempty source-tree cases; the destination's
key/value entries remain sorted. The source does
not use libc memcpy for these node copies.

**Important limitations:** All prior *destination* trees
were originally empty; destruction/reuse of a previously
populated destination tree has not been demonstrated.
Input source trees contain at most **two** ordered nodes;
duplicates, arbitrary tree colors and other C++ edge
cases are untested. Native specific object addresses
and tree rotations cannot be assumed from Rust's safe
`BTreeMap` representation. The actual upstream producer
of estimator+0x110 tree records is still unverified.

Reproduce:
`research/photosphere/checkpoint340/native_original_aux24.py`
and `scan_original_aux24_status.py`.

## Rust compatibility model and regression constraints

Isolated modules in `Persie0/PhotosphereCleanroom`:

- `src/native_status_handoff.rs` combines the checkpoint339
  producer model, checkpoint333 selected-group status mutation
  and checkpoint338 separately owned FOV transfer.
  The source-backed 15-case fixture preserves actual matrix
  binary32 bits, full u32 statuses and score/indices.
- `src/native_aux24_tree.rs` uses owned
  `BTreeMap<u32,u32>` to represent the *verified key/value
  semantics*, with original logical outer capacity, a
  40-byte allocation trace for each copied node and
  branch flags for constructor, assign, destructor and
  rebalance. Does NOT model C++ node pointers/color memory.
  Rejects source maps larger than two keys and any
  preexisting nonempty destination trees rather than
  inventing source-native behavior.

Original source fixtures are independently verified
against public Playground artifact:
- `tests/fixtures/native_original_status_handoff_340.json`:
  15 native source status joins;
- `tests/fixtures/native_original_aux24_tree_340.json`:
  19 source-owned tree copy cases.

Both remain intentionally **isolated**. No production
Photosphere registration, FOV optimizer or rendering
changes were made. Full 1:1 pixel/device parity remains
outstanding.

## Remaining priorities

1. Execute original full `0x3172a4` graph partitioner
   and genuine group construction after image-backed
   AddImage, rather than injecting one graph member.
2. Execute actual source semantics of estimator+0x110
   tree-record producer; test native assignment when
   the prior destination contains nonempty owned trees.
3. Trace why FOV status gate requires all-zero statuses
   while the observed pair-producing and graph-marking
   paths create statuses 5 and 6, without conflating
   distinct caller phases or producer records.
4. Continue actual calibrated cameras/refit, Bionic
   RNG, seam provenance and final original-device pixels.

All CI runs only in **public Persie0/Playground** with
SHA-pinned private read-only source and approved token
fallback
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
Original proprietary ELF/APK never appears in artifacts.
