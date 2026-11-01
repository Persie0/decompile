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
