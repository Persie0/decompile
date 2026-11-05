# Checkpoint 320 — original severity-1 logger finalizer and atomic threshold

Original `liblightcycle.so`, Google Camera 8.8.225.510547499.09
(ARM64), SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Original machine-code evidence

Checkpoint319 established that the LineFinder diagnostic at
`0x3142f0` uses logging severity **1**, not the severity-3
special branch, and that the original outer accumulator loop
conditionally resumes at `0x3142dc` **if** its logger calls return.

This checkpoint executes more of that *actual* logging call chain:

- `0x3b6b58` — original finalizer (source `RET 0x3b6b9c`);
- `0x3b6ba0` — original writer (source `RET 0x3b6ce0`);
- `0x3b87f4` — original four-instruction atomic severity-threshold
  getter: `ADRP X8,#0x42d000; ADD X8,X8,#0x854;
  LDAR W0,[X8]; RET`, loading from original global
  address `0x42d854`;
- `0x3b70b8` — original flush, bypassing both `severity == 3`
  special paths at `0x3b70c8` and `0x3b710c` for severity 1;
- `0x3b6ce4` — original message teardown, which zeros the owner's
  backing pointer `[x0]` before a conditional object teardown
  and an eventual tail branch to the allocator.

The `native_original_logger_finalizer.py` harness executes
**source-original instructions** through all five routines
for **9 controlled severity 0/1/2 and threshold 0–3 cases**.
It pins **33 exact opcodes** and verifies actual threshold `LDAR`,
writer branch choice, nested flush, destructor owner zeroing,
explicit writer/finalizer `RET`, and preservation of the original
saved `errno`.

Observed: 7 writer returns, 9 finalizer returns, 4 original flush
paths, source owner pointer = 0 after destructor for every case.
For source severity 1, threshold 0/1 enters output; threshold
2/3 suppresses output, while logger teardown still returns under
the harness assumptions.

The **lower-level helper functions are still substituted with
RET-only test shims**, currently original native addresses:

- `0x3b67cc` — output message preparation;
- `0x3b8144` — output emission;
- `0x3d1270` — destructor metadata cleanup;
- `0x3f1a98` — allocator release (including tail branch);
- `0x3fc090` — `__errno` import, with controlled result pointer.

These helpers are *not* source-executed in the composite harness.
The `0x3b87f4` threshold getter, `0x3b70b8` flush and
`0x3b6ce4` destructor **are** executed unmodified. The
real threshold global's actual value on an Android device is
not established; synthetic RAM is used at `0x42d854`.
The actual native log object's lifetime, output effects and
exceptional conditions remain unverified.

`scan_original_logger_helpers.py` also source-disassembles
six related helper functions (192 instructions), retaining the
source-original `.eh_frame` ownership, calls and branch excerpts.
The exact original full instruction lists remain in the public
runner artifact.

## Rust model and parity boundary

The Rust companion `native_line_logger_finalizer_if_subcalls_return`
is an **isolated, bounds-limited** model for the nine
source-executed cases. It reflects threshold decisions, expected
native helper-call order, owner-pointer reset and errno restoration,
**without actually logging or freeing native memory**.
No current app stitching behavior was changed.

Original complete logging helper execution, device-specific
log threshold, JVM/Bionic process state, capture data, seams,
calibration and stitched pixels remain outside this evidence.
**Real unconditional diagnostic return and full Photo Sphere
1:1 parity have not been proven.**

All GitHub Actions are on public `Persie0/Playground` only.
Private repositories are checked out read-only using
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
