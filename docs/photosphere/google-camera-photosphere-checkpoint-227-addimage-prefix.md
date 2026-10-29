# Checkpoint 227 — integrated native AddImage camera clone and width normalization

The original ARM64 `AlignmentEstimator::AddImage` entry
`0x11d570` now executes inside the controlled Unicorn runtime
through `0x11d5f0`, including native virtual clone, matcher-width
comparison and native width-only resize on the clone.
Android-only diagnostic log formatting is skipped on the mismatch
path; all camera operations execute the original library.

[Detailed original entry evidence](../../research/photosphere/checkpoint227/original-addimage-prefix.md) ·
[Four retained native fixtures](../../research/photosphere/checkpoint227/native-addimage-prefix.json) ·
[Successful public Playground run](https://github.com/Persie0/Playground/actions/runs/40909723533).

Corrected portrait example: 3024×4032 source is normalized to
**1600×2133** for a 1600-wide matcher, without mutating the input
camera. This proves the bounded native camera prefix, **not**
descriptor construction, actual feature rays, complete AddImage,
camera correction provenance, or original-device pixel equality.
