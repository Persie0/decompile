# Checkpoint 252 — original native two-frame matcher ABI discovery

## Background and exact baseline

[Checkpoint251 research PR #59](https://github.com/Persie0/decompile/pull/59)
executed the original Google Camera ARM64 `AlignmentEstimator::AddImage`
through the native feature wrapper and returned at `0x11d9cc`, with
all 56 feature records retained in its caller's `x4` output.
It verified exact 9- and 47-feature native converter permutations
and 30 signed-integer latitude bin boundaries per level. The Rust
sort/bin replay was merged in PhotosphereCleanroom PR #94.

That work does **not** exercise two different images or the original
descriptor matcher/RANSAC. Before passing native object pointers into
the original matcher, reconstruct the ABI from the actual ELF.

## Instrumentation

`disassemble_original_matcher.py` reads only the real mapped
`liblightcycle.so` (GCam 8.8.225.510547499.09, SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`).
It disassembles original instruction windows for:

- `AddImage` after the first extractor return (`0x11d9cc`)
- higher-level native matcher bridge `0x120600`
- three-level matcher `0x1263f0`
- per-level matcher at `0x126614`
- latitude-bin helper `0x126020`
- feature wrapper `0x126188`

It archives all addresses/mnemonics/operand strings and direct calls in
`native-matcher-abi.json`, with a human-readable subset in the run
log. It deliberately **does not invoke an unverified native matcher
signature or fabricate two-frame fixtures**.

## Running and boundary

Only public `Persie0/Playground` CI is permitted, with pinning and
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
Private repos have no Actions runs.

After checking exact called instructions and register argument setup,
continue with a bounded **two-frame original-execution probe** that
constructs two different original-native sorted feature/descriptor and
camera/rosette records and tests accepted matches and order. If these
records cannot be built from the actual native path, do not claim
matching/refit parity. Device calibration/correction, Bionic libm
rounding, seams, and final output remain open.

**Status:** original disassembly probe validated through public CI; runtime native matcher not yet invoked.


## Original instruction evidence — validated

[Public Playground run #41350753931](https://github.com/Persie0/Playground/actions/runs/41350753931)
**PASSED** pinned original APK/ELF hash checks and full original
Capstone disassembly for all six regions, archiving
`native-matcher-abi.json` and the callsite log.

The original `AddImage` bridge at `0x11db64..0x11db88` passes:
- `x0 = [estimator+0x28]` matching/robust config,
  `x1 = [estimator+0x68]` native rosette,
- `w2 = current image index` and `w4 = image count`,
- `x3 = feature-record base + currentIndex * 24`,
  `x5 = feature-record base + comparisonIndex * 24`,
- `x6 = [estimator+8]` native feature processor,
  and `x7` a nonnull context pointer from caller stack `+0x28`.

Original matcher wrapper `0x120600` checks `x7 != 0`, then
at `0x120660..0x12067c` forwards:
`x0=processor,` `x1=current-frame per-level vector,`
`x2=other-frame per-level vector,` `x3=rosette,`
`w4=current index,` `w5=other index,`
`x6=local output match vector` to native
`0x1263f0` (three-level matcher).

`0x1263f0` checks both input vectors have exactly
`processor+0x134` level records, then `0x126544..0x126568`
passes each 48-byte level record to original per-level
`0x126614`, along with the rosette and both indices.
Per-level `0x126634..0x126654` validates equal counts of
30 bin boundary entries. At `0x1266c8` it calls native
target-range helper `0x1260b8`; subsequent geometry and
descriptor gates run in `0x126614`.

This is a verified **ABI mapping** to build a safe bounded native
matcher fixture. It is **not yet a proof of native accepted match
records** or correct RANSAC/refit behavior. The original
`x7` context and config dependencies must be handled explicitly
before continuing through the higher-level registration bridge.
