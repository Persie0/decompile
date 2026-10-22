# Independent review: checkpoint 192 phase-aware source pyramid

## Verdict

The checkpoint 192 implementation, with the scoped native-bound fix reviewed below, complies with the reviewed signed-even-origin builder and collapse contract. The initial review missed an unbounded preflight case; the follow-up review confirmed the issue and verified the new guard and regressions address it. The builder preserves the zero-origin entry point, derives signed phases with truncation toward zero, allocates the phase-leading margin, writes and consumes the active interior view, and keeps the mask API separate. The reported focused numerical results match the test structure and the supplied requirements; the full frozen matrix remains for the root reviewer to run.

## Findings

- `build_source_pyramid` delegates to the explicit-origin constructor with `(0, 0)`, keeping the old call signature. Odd origins, invalid source layouts, unsupported dimensions, and level counts are rejected before an owner is returned.
- Origin arithmetic is safe at both i32 extremes: division by two is representable, the low-bit phase is 0 or 1, and subtracting it from the halved coordinate cannot overflow. Per-axis phases remain independent.
- The allocation dimensions use `floor(parent/2)+1+phase`; reduction and expansion address the phase-offset active view with the full allocation stride. The leading column is copied before the leading row, including the phased corner.
- Collapse validates base size, metadata lengths, every aligned origin/phase transition, and every plane's exact dimensions and sample count before it takes or mutates a level. It passes only the phase-offset child view to inverse-add and alternate edge correction, with the allocated stride. This matches the native interior-view requirement.
- Checked products and fallible reserves cover source/base/plane and metadata allocations. The constructor now validates positive signed-i32 representability for dimensions and level count before reading the source or entering preflight. Collapse validates the same native bounds for the owner and each plane. This immediately rejects out-of-domain counts even when phase and geometry would otherwise remain constant.
- Tests compare pre-collapse residual bytes, every allocated signed coefficient, origins/phases, and all 72 captured collapse outputs. They include i32 minima/maxima, odd/even shapes, padded source strides, mixed x/y phases, and varied holdout patterns. They correctly avoid assuming normal collapse is a generic identity.

## Tests and follow-up

The implementation note records a deliberate RED test followed by focused GREEN runs: phase tests 7/7, source-pyramid tests 6/6, collapse tests 3/3, and mask tests 4/4. These focused runs are consistent with the reviewed suite. I did not run the full all-target frozen matrix, which is explicitly assigned to the root reviewer.

The new regression tests cover the exact stable-phase cycle with both an empty source (proving the native-bound guard precedes source-buffer access) and a valid nine-byte source, plus oversized dimensions/counts and malformed slot-zero collapse metadata. No remaining confirmed defect was found in the scoped fix.

## Scope

Review covered the implementation diff, checkpoint 192 numeric fixture, implementation notes, and the three required research documents. The port remains isolated from production rendering, and the documented native evidence is limited to the single-channel synthetic source-pyramid domain.

## Follow-up review: phase-cycle preflight defect and scoped fix

The initial review incorrectly assumed dimensions always shrink and stated that the preflight was bounded by geometry. That claim was false and is superseded here. With a 3x3 source and origin `(-2, -2)`, every transition computes half coordinate `-1`, phase `1`, and aligned origin `-2`; allocated dimensions therefore remain 3x3. Before the fix, requesting `usize::MAX` levels kept allocating metadata instead of returning an error. I did not execute that dangerous call.

The scoped patch adds an entry guard requiring width, height, and level count to fit positive signed i32, before source-buffer validation and preflight. Collapse applies the corresponding bounds to owner dimensions/count and each plane. Regressions exercise the exact `3x3`, `(-2,-2)`, `usize::MAX` request with an empty source and with a valid source, confirming immediate error precedence; further tests cover oversized dimensions/counts and malformed slot-zero metadata. I reviewed the before/after patch and current code without running Cargo, as requested.

**Verdict on the finding: addressed for the specified native-domain boundary.** The exact usize-level request is rejected before preflight, and native-unrepresentable dimensions/counts are rejected on both build and collapse paths. Accepted counts up to i32::MAX can still request very large work in a stable phase cycle; the patch intentionally imposes no narrower cap without native evidence. That is a bounded but potentially resource-intensive in-domain request, not the original out-of-domain/unbounded-count defect.
