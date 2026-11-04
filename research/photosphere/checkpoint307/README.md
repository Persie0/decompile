# Checkpoint 307 — original LineAligner CFG and process-wide RNG provenance

## Original source and reproducibility

Original Google Camera 8.8.225 ARM64 `liblightcycle.so`, SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
Original source experiments are in this directory:

- `verify_original_line_cfg.py` — original ARM64 SHA/opcode/FDE verification and 1,608-instruction CFG of `LineAlignerImpl`.
- `native_original_line_multidraw.py` — actual original ARM64 candidate choice and active-count machine instructions, reentered with controlled inputs over 11 sequences, 45 intermediate draws and seven terminal count-one draws (52 total); generates full and compact regression JSON.
- `device-process-libc-rng.frida.js` — **optional, unexecuted, read-only** recorder for exported process-global Android Bionic `rand` and `srand`, LineAligner entry, candidate and RANSAC callsites. Syntax-tested only; does not alter RNG, read image data or make network calls.
- `analyze_device_rng_trace.py` — offline JSONL auditor with synthetic self-tests. Rejects malformed rand words, notes missing sequence numbers, event caps, nonlocal callers and all observed reseeds; never assumes a capped trace proves the absence of more calls.

## Original same-activation call-order finding

Full original `.eh_frame` function `0x303cf8–0x305618` contains 1,608 original ARM64 instructions and 1,758 intraprocedural CFG edges (including original conditional branches). The direct line-candidate call is at `0x304254`; the RANSAC bridge is at `0x304f48`.

Original branches allow **RANSAC without the earlier line-candidate call**. They also allow line-candidate processing followed by the later RANSAC bridge; within the original same-activation *synchronous-call abstraction*, no path leads from the later RANSAC bridge back to the earlier callsite. The conditional path can be bypassed at original mode flag `0x30420c` and via additional guards in lower-level functions.

This establishes an ordering *only when both direct callsites execute within one activation*. It does not prove either actually runs in an image capture, nor rule out asynchronous callback/reentry, other threads/libraries, different source modules, Ceres `srand`, alternate symbol bypasses or real capture-time random draw order.

## Real original ARM64 multi-draw execution

Source-derived independent Unicorn tests execute the **original** ARM64 post-`rand` choice fragment `0x313950–0x313968` and separately the original count-loopback branch `0x3140b0–0x3140c0`, using synthetic, declared, nonnegative Bionic-style `rand` return values. The original candidate array remains mutated between draws, not reset after each. Tests cover:

- 11 independent scenarios, 45 intermediate candidate selections and seven count-one terminal selections (52 total).
- Complete shrinking sequences from 2, 3, 5, 7 and 11 candidate records to one, plus partial sequences starting with 7, 25, 50 and 100.
- Multiple repeated first/last picks and maximum positive `rand` word (`2147483647`).
- 8-byte packed candidates, modulo-selected word, copied last entry, active-count decrement, **one extra original rand draw at count one**, and the non-decrementing count-one exit branch.

**Important corrected off-by-one:** the original loop guard at
`0x3140b0` checks the pre-decrement count. At count two, it does
**not** exit; `0x3140bc` reduces the count to one, then
`0x3140c0` branches to `0x313948`, immediately followed by an
unconditional **`BL rand` at `0x31394c`**. The next selection
therefore consumes a final random return at count one, with a
single candidate and without removing that last record. At the
subsequent isolated count-one guard the original code branches to
`0x314380` without decrementing. The extended native probe executes
the original SUB, BL, selection and branch instructions for each
of the seven terminal scenarios with a synthetic libc `rand`
return stub; **Bionic RNG itself is not executed**. This fixes the
previous test's incorrect assumption that reaching a pool of one
immediately stops random draws. Whether the surrounding geometry
actually reaches those guards on a real capture remains unknown.

Original segment **between** the sample and decrement gate (geometric line-validation logic) is *not executed*. Reaching the decrement in these synthetic cases is deliberate; no claim about actual line-candidate acceptance, full `LineAlignerImpl` behavior or device-level rand draw counts follows from this experiment.

`checkpoint307-native-multidraw-compact.json` is generated freshly from the source-executed original in the public Playground workflow and compared against the companion app fixture `tests/fixtures/native_original_line_multidraw_307.json`. Rust tests replay 45 intermediate draws using the existing `native_line_candidate_swap_remove`, plus seven actual original count-one terminal picks using an additional isolated non-removing helper. Neither path is wired into production capture.

## Device RNG gap and validation boundary

The optional Frida recorder collects the order *observed by the tracer*, caller offsets and the process-wide exported libc RNG stream. Tracing can attach late, stop at the 4,000-event cap, miss inlined/alternate symbols, and perturb execution. Cross-thread event arrival ordering alone is **not** a demonstrated global happens-before relationship. Do not treat an omitted seed or other RNG consumer as evidence of absence.

Without original-device traces and verified camera settings/poses, real Android Bionic process state, Ceres reseeding, seam provenance and final pixel-level 1:1 parity remain **unproven**. Keep production XorShift and stitching unchanged.

GitHub Actions execute **exclusively** in public `Persie0/Playground`, using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN` for private source checkouts. No Actions in private repositories.
