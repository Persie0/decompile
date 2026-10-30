# Checkpoint 230 — original AddImage after two rosette insertions

## Target and scope

Google Camera `8.8.225.510547499.09` (versionCode `66251366`).
Original ARM64 `liblightcycle.so` SHA-256:
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
All addresses are ELF relative virtual addresses.

Checkpoint 229 confirmed the real C++ `AlignmentEstimator::AddImage`
entry `0x11d570` through both original `StandardRosette::+0x60`
camera/pose insertions for four first-image shapes, stopping
at `0x11d7d8` before the caller's post-insertion checks.
The input provider append and count callbacks, plus imported `tanf`,
are synthetic; this is **not** a complete original camera session.

## Next original caller checks

The checkpoint187 independent static disassembly
`research/photosphere/checkpoint187/live-rosette-camera-calibration.json`
confirms:

| Address | Original effect |
|---|---|
| `0x11d7d8` | `ldr x0,[estimator+0x78]`: first image-provider object |
| `0x11d7dc–0x11d7ec` | read native feature-record vector begin/end at estimator `+0x98/+0xa0`; its count is `(end-begin)/8`; fetch first provider's virtual count slot `+0x20` |
| `0x11d7f0–0x11d7f8` | call first count, compare with native record count, branch to failure handling `0x11e1d8` on mismatch |
| `0x11d7fc–0x11d80c` | call second provider `+0x80` virtual count slot `+0x20`, compare with same native feature-record count |
| `0x11d810+` | pending disassembly and native execution; do not assume this reaches feature extraction |

This is a **three-way consistency invariant**: two appended image
source counts and native feature-state pointer record count must agree
for a successful first-frame native path.

The original [public Playground run 40989080674](https://github.com/Persie0/Playground/actions/runs/40989080674)
**passed all four first-image geometries through `0x11d820`**,
including both native image-provider/feature-record count comparisons.
Each provider had one image and the original native 48-byte
feature record vector had one record. The actual original
`0x11d7d8–0x11d810` instruction sequence executed without
bypassing the checks; only the previously documented Android
logger and provider/`tanf` shims were used. The full native states
are preserved in `native-post-rosette-counts.json`.

The original dynamic disassembly additionally confirms:

- At `0x11d814–0x11d840`, original `StandardRosette` camera counts
  from children `+0x68` and `+0x70` are compared with that same
  native feature record count; mismatches branch to error handlers.
- `0x11d844–0x11d8d4` grows and modifies a per-image registration
  bitset maintained at estimator offsets `+0x50/+0x58/+0x60`.
  The original camera-model virtual `+0x18` returns image width.
- `0x11d8d8–0x11d90c` reads the incoming image descriptor's width
  from `[image+0x08]+0x08`; a mismatch invokes `0x11f3c4`
  with the camera width. This handoff requires a valid original
  image input rather than a null placeholder.
- The later entry `0x11d9c8` calls `0x126188`, known from
  prior checkpoints to reach feature extraction at `0x3a2560`.
  This remains a **static call edge**, not a newly run feature extractor.

The reproducible
`research/photosphere/checkpoint230/native_addimage_post_rosette_probe.py`
enters the original function at `0x11d570`, retains original camera
allocation, camera cloning, C++ feature-record vector and both original
rosette methods, and now attempts execution through `0x11d8d8`.
It captures original native disassembly for the following `0x350`
bytes and records the first-image count-provider observations.
For these controlled cases, provider counts increase from 0 to 1
on the prior image append stubs.

## Second native execution: original bitset allocator

The [follow-up original ARM64 run 40989582549](https://github.com/Persie0/Playground/actions/runs/40989582549)
**passed all four cases** through `0x11d8d8`. It executed the
original native `StandardRosette` count calls at `0x11d820` and
`0x11d838`, both returning **1**. The original feature record
count is also one, so all four consistency checks passed.

It then executed the original per-image bitset growth helper
`0x11f6ec` and original instructions `0x11d890–0x11d8c4`:
the bitset's pointer was non-null, its image count became **1**,
capacity became **one 64-bit word**, and its first word was
**0** (the native code clears bit 0). The 4-case native corpus
is preserved in `native-post-rosette-bitset.json`. The incoming
image pointer is intentionally still null because the execution
stops immediately **before** its first descriptor dereference
at `0x11d8d8`.

This proves the controlled original native pre-image registration
bookkeeping, not image extraction or per-image feature rays.

## Validation plan and limits

The public [Playground checkpoint230 workflow](https://github.com/Persie0/Playground/actions/workflows/photosphere-addimage-post-rosette-230.yml)
checks the original GCam APK and ELF hashes before the Unicorn
probe; no private GitHub Actions workflows are run. Both original count and bitset native runs succeeded and are retained. The following synthetic-image feature entry is a separate, still-unverified checkpoint231 probe.

Exact image extraction, first feature pixel/ray, real Android
provider object ownership, non-null camera corrections, global
registration, seam masks and physical-device image parity are all
outstanding.
