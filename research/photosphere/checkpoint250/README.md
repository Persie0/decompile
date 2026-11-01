# Checkpoint 250 — original AddImage retained feature-vector inspection (instrumentation)

## Verified baseline

Checkpoint 249 finished the original `AlignmentEstimator::AddImage` feature
wrapper, stopped at ARM64 `0x11d9cc`, and confirmed the original detector,
converter and nonzero world rays from two controlled 62° FOV, identity-pose
synthetic images. Its original result contained 9 and 47 converted feature
records respectively. The merged app regression compared all 56 original
pre-libm ray operands against Rust bit-for-bit. This checkpoint does **not**
reinterpret imported host `hypotf`, `atan2f` or `tanf` as Bionic parity.

## New instrumentation

`native_addimage_retained_vectors.py` is derived from the checkpoint249
probe and executes the **same original ARM64 routine**, stopping at the same
callsite *after the original extractor wrapper returned*. In addition to the
previous native descriptor/pose/camera probes, it:

1. Inspects the original output vector at `processor+0x170` as a
   bounded vector of 72-byte level records; the checkpoint249 saved
   begin/end pointers differ by **72 bytes** in both cases.
2. Captures all 72 original bytes of each level record and its nine u64
   words. Each of the three 24-byte regions is treated as an **opaque
   candidate vector**, not prematurely assigned a feature/key/bin type.
3. For credible, bounded nested vectors (≤128 KiB), captures exact bytes
   and SHA256. Invalid/unknown layouts are recorded without dereferencing
   arbitrary pointers. The outer record and owner slots fail closed.
4. Verifies the estimator's first-image owner vector `+0x98` still points
   to the original allocated feature record from `0x11d5fc` and
   `0x11d628`.
5. Prints new `CHECKPOINT250_NATIVE_ADDIMAGE_FEATURE_BEGIN/END` JSON
   markers for a reproducible oracle.

`validate_native_state.py` verifies original checksum, two native
feature counts, first-image ownership, output record size, raw-record
roundtrip and nested payload hashes. It reports where original 16-byte
XY+direction f32 patterns occur in retained payloads **without assuming a
record stride**. Those hits are **diagnostics**, not proof of original
matcher input ordering.

## How to execute

Run on the original ARM64 emulation environment established for
checkpoint249. The original APK SHA-256 is
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`;
ELF SHA-256 is
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

```bash
python3 research/photosphere/checkpoint250/native_addimage_retained_vectors.py > checkpoint250-original.log 2> checkpoint250-original.stderr
python3 research/photosphere/checkpoint250/validate_native_state.py checkpoint250-original.log
```

**Execution must use only public `Persie0/Playground` GitHub Actions**, if
remote CI is required. Never run Actions in the two private repositories;
use `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
A manual-only `workflow_dispatch` should be used to avoid unexpected
fan-out.


## Original ARM64 execution — passed

[Public Playground run #41341862284](https://github.com/Persie0/Playground/actions/runs/41341862284)
**PASSED** the pinned APK/ELF checksum verification, original native
execution, retained-memory structural/ownership validator and exact
checkpoint249 converter/descriptor/pose/ray replay. It archived the
native JSON, original disassembly trace and validation text as an
artifact for 14 days. Exact research source commit
`eac31572a6ec57cc082caee379c85a2966bb7805`.

For both source images (96×72: 9 converted records; 128×96: 47),
the outer vector at `processor+0x170` retained **one 72-byte record**,
but **all nine u64 words in that record were zero** at return.
All three 24-byte candidate subrecords are therefore empty. The
estimator's first-image owner vector still points to the original
allocated record. These facts are **observed** rather than guessed;
the original feature conversion remains nonempty and matches
checkpoint249 exactly.

### Why the temporary extractor record is empty

The original wrapper disassembly printed in this same run reveals an
explicit native move/swap, not loss of all features:

- `0x126238–0x126240` resizes the caller-provided `x19` vector using
  original `processor+0x134 == 3` levels. The original resize helper
  `0x126308` uses **48-byte output records**.
- `0x126260` loads the extractor's `processor+0x170` vector base.
  `0x126278–0x1262b0` swaps three 64-bit words between each
  **24-byte extractor level record** and the first 24 bytes of
  the caller's corresponding **48-byte output record**.
- `0x1262b4` builds per-feature spherical latitude keys,
  `0x1262c0` sorts the moved feature records using these keys,
  and `0x1262d0` constructs inclusive latitude-bin boundaries
  in the output record's second 24-byte field.
- The wrapper increments extractor offsets by **24 bytes** and output
  offsets by **48 bytes** for each of the three levels.

The native caller's `x4` pointer was observed as
`2014848432` in both deterministic cases (VM allocation addresses
are not transferable across real devices). **The actual contents of
the three destination feature/boundary records were not yet captured.**
The next original code experiment must follow this caller-owned vector
rather than assuming `processor+0x170` is persistent feature storage.

No native matching, 1:1 calibration, seam, final image or Bionic-libm
output parity is inferred from this result.

## What remains pending

The original ARM64 probe and structural validator **passed** on public
Playground CI. The extractor's three temporary vectors are empty after
the wrapper swaps them into its caller-provided output. Do not port
the opaque level record layout as production behavior yet. The next
experiment must snapshot `x4`'s three 48-byte destination records,
determine their concrete feature and 30-bin vector element sizes, and
compare original sorted matcher inputs against the Rust implementation.
Camera calibration/correction, actual multi-image matching/refit, seam
provenance, real device pixels and output encoder still require separate
verification.
