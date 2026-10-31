# Checkpoint 235 — original feature processor reaches extractor entry

The original `0x125998` feature-processor parent constructor is now used
inside the bounded original ARM64 `AlignmentEstimator::AddImage` probe.
Four controlled first-image cases execute the original `0x126188` feature
wrapper and reach the original extractor `0x3a2560` **without entering its
body**. The formerly null estimator `+0x08` parent is now a real native
constructed object.

Extractor entry arguments are `x0 = processor+0x10`, `x1 = synthetic image`,
`w2 = 3` from constructor field `+0x134`, and `x3 = processor+0x170`
output vector. The imported `atan2f` in the wrapper and `sincosf`/`tanf`
are explicitly injected host math, so external libm rounding is not proven.

[Original native instruction evidence, retained corpus, limitations](../../research/photosphere/checkpoint235/original-processor-extractor-handoff.md) ·
[successful public Playground run 41156899101](https://github.com/Persie0/Playground/actions/runs/41156899101).

No original feature pixels, keypoints or rays were executed; synthetic image
descriptor/provider objects remain a blocker to full registration and rendering
parity. The app's runtime behavior is unchanged in this research checkpoint.
