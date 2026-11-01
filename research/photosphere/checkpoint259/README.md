# Checkpoint 259 — original native robust-match minimum threshold branch

## Grounded ARM64 caller and native configuration

Checkpoint258 [research PR #66](https://github.com/Persie0/decompile/pull/66)
executed the original ARM64 robust configuration constructor
`0x11d0f0` and real higher-level matcher `0x120600`
from the second `AlignmentEstimator::AddImage`.
The actual original 20-byte raw matcher records were 5
at 96×72 and 25 at 128×96. All 30 raw records (150 f32
words) were identical to the independent checkpoint254
original matcher output. Its probe stopped at `0x1206e4`,
before even testing the minimum count.

The original constructor's native config fields include
`[35,550,5000,7,150,...]`; original ARM64 matcher instructions
read config `+0x0c` as signed `min_raw_matches=7`
at `0x1206ec`. The original assembly performs its
20-byte-vector length/count computation at
`0x1206e4..0x120704` and branches:
- At least seven matches: `b.hs 0x1208a0` at `0x120708`.
- Fewer than seven matches: fallthrough to `0x12070c`.

This experiment continues through those **actual original
ARM64 instructions** and stops immediately at whichever
branch target the native code selects. The original raw
match record provenance and 0xc8-byte constructor state
must still pass checkpoint258's original validator.

## Precise scope

This *proves the original native minimum-raw-match control flow*
for 5 and 25 native descriptors without inventing scores
or setting flags. It does **not** yet execute the
post-threshold model sampler, randomized RANSAC hypotheses,
robust-score selection, refit or graph edges. The native
first-image AddImage registration-tree postlude remains
incomplete in the controlled test harness.

The probe also archives disassembly of the original
`0x1206e4..0x120be4` robust control region, which
is the next source map for executing candidate sampling.
Missing Bionic imports use explicit host math shims,
not bit-identical Android libm.

## Source and CI

Pinned original Google Camera 8.8.225.510547499.09 APK:
`9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`
SHA256. Original ELF:
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
Run only public `Persie0/Playground` GitHub Actions,
using `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.
Never run private Actions.


## Original ARM64 public result — PASSED

[Public original native run #41360978763](https://github.com/Persie0/Playground/actions/runs/41360978763)
**PASSED** the full native pinned-source chain
`AddImage(1)` → original overlap gate → original configured
higher-level matcher `0x120600` → native descriptor matcher
`0x1263f0` → native original match-count branch
`0x120704..0x120708`.

| Original grayscale case | Original raw matches | Native config minimum | Original branch observed |
| --- | ---: | ---: | --- |
| 96×72, x and x+1 | 5 | 7 | `0x12070c`, below threshold |
| 128×96, x and x+1 | 25 | 7 | `0x1208a0`, qualifies |

The original robust-match configuration was constructed by
native `0x11d0f0`, not written by the probe. Its
`config+0x0c` native minimum is seven; the original
20-byte raw match vectors were bit-for-bit compared to
independently executed original checkpoint254 native
descriptor outputs before the branch.

Original ELF disassembly captured in this run shows
the qualifying native path at `0x1208a0` sets up
the match vector/rosette/image indices and invokes
`0x127bac` preprocessing at `0x1208cc`, followed
by the native robust rotation estimator `0x30f860`
at `0x120914`. Neither function was executed in
this bounded checkpoint259 branch probe.

The below-threshold path starts at `0x12070c`,
constructs alternate fallback/insufficient-match
state and later invokes `0x316d94` and
`0x317060`. Do **not** infer that it always
rejects the pair without executing and verifying
the actual original return/registration output.

`native-robust-threshold-compact.json` records original
source, threshold and branch addresses. The full native
JSON, original disassembly stderr and validator are in
public Playground artifact `checkpoint259-original-robust-threshold`.

**Potential cleanroom divergence:** current Rust
`build_pair_edge` has `matches.len() < 2` as its
early guard, whereas native threshold control enters
a separate branch below seven. This does *not*
yet license simply changing that guard to seven:
the original below-seven branch has different work
and may still produce a registration decision.
Compare original full native fallback outcomes before
making a behavioral production change.
