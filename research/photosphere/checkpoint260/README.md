# Checkpoint 260 — real original robust ray-vector preparation and estimator ABI

Checkpoint259 [research PR #67](https://github.com/Persie0/decompile/pull/67)
proved the original high-level matcher threshold: five native
accepted raw 20-byte matches fall through to `0x12070c` below
native `config+0x0c=7`, while 25 native matches take the
qualified branch at `0x1208a0`.

The original native source disassembly identifies the actual
qualified path:
- `0x1208a0..0x1208cc`: make native vector arguments,
  invoke **original `0x127bac`** to convert accepted
  feature pixel matches into camera/world ray preparation.
- `0x1208f8..0x120914`: load two original vector
  descriptors at native stack `SP+0x1c0` and `SP+0x1a8`,
  set `x2=config+4`, `w3=1`, and output pointers
  `x4, x5, x6`; call native robust rotation
  estimator **`0x30f860`**.
- `0x120914` is the strict stop BEFORE the
  randomized estimator instruction executes.

This experiment executes real original GCam ARM64
`AlignmentEstimator::AddImage` (two sources), original
accepted overlap gate, original constructed robust config,
original high-level wrapper `0x120600`, original descriptor
matcher `0x1263f0` and, for 25 matches, **original
`0x127bac`** ray preprocessing. It preserves complete
binary32 preprocessed vector bytes and SHA256 in the full
native original output; no camera ray values are invented.

The 5-match shortfall case is still stopped at its
original `0x12070c` branch, not run through its
fallback (yet).

## Strict scope

The native robust rotation solver `0x30f860`
**is not called** by this bounded experiment; it
will be the next native checkpoint. That solver's
random sampler, SVD, model refit, inlier mask, and
return/registration acceptance remain unknown in
this exact two-source AddImage context. Previous
standalone native SVD probes do not establish this.

The first AddImage's own original post-extraction
graph insertion was previously skipped, and the
grayscale image sources and provider callbacks are
synthetic. Bionic math uses explicitly declared
host stubs. Camera correction, seams, Android
JPEG/device output parity remain open.

## Source identity and CI

Pinned original GCam 8.8.225.510547499.09
liblightcycle.so SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
Validate exclusively in public `Persie0/Playground` with
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`
and single-use path-filtered workflow. Never use private Actions.


## Verified original execution

[Public pinned original ARM64 Playground #41361798390](https://github.com/Persie0/Playground/actions/runs/41361798390)
**PASSED** actual two-source AddImage and configured
`0x120600` original high-level matcher, with 5/7 original
matches taking the `0x12070c` shortfall branch and 25/7
taking the qualifying `0x1208a0` branch.

The qualifying case executed real native `0x127bac`
preprocessing, producing two different 300-byte
(25 × 12-byte XYZ) original native ray vectors before
the true `0x30f860` callsite `0x120914`.
Their actual original SHA256 fingerprints are:

- Source native vector:
  `ce66adbcdef882f06347910e8e8076f674cdebb68a724978b710210986a7ddf4`
- Target native vector:
  `056d5ce2295a43df7316a7edd4c89e00580e9e54c220ac4840ab66b985ae75eb`

The first original rays are
`[0.13613248,0.15490937,-1]` versus
`[0.12674403,0.15490937,-1]` in target, consistent
with the one-pixel shifted synthetic input. The native
estimator ABI uses two 3-pointer vector owners, native
options `x2=config+4`, `w3=1`, and output pointers
`x4..x6`. The complete original vector contents
and exact binary32 words are preserved in original
Playground run artifact
`checkpoint260-original-robust-ray-inputs`.
The compact native ownership/digests and ABI are
archived as `native-original-robust-ray-inputs-compact.json`.

**The actual robust estimator `0x30f860` was NOT
entered.** Sampling, model selection/refit, inlier
mask and registration acceptance remain unverified.
