# Independent phase/source holdouts

`origins-holdout-probe.py` and `origins-holdout-cases.json` add twelve complete
native source-pyramid cases independent of the original ramp corpus. Each case
runs both original collapse entries, for 24 builder/collapse runs. The sources
cover zero, 255, checkerboard, centered impulse, and seeded deterministic
random patterns. Shapes include portrait 7×11 and 8×13 plus 9×12 and 10×14;
row strides include exact width and padded odd/even values. Signed even origins
include −2,147,483,648, −2,147,483,646, +2,147,483,646, zero, axis-only values,
and mixed pairs.

An independent phase-aware reference matches all 1,282 signed-i16 owner
coefficients and all 2,314 byte-domain base residual samples before collapse.
The phase still changes only the output allocation/view placement and its
leading copied margins. At every first and later reduction, filter centers
remain `2*k`; phase is not an input-center shift. This checks the generated
coefficient planes directly, so paired filter/collapse behavior cannot mask an
incorrect phase model.

All 24 native runs returned cleanly. Normal collapse reproduced the original
source exactly in only four of the twelve varied-pattern cases; the other eight
had 1–54 differing pixels. Thus, the ramp corpus's exact roundtrip must not be
treated as a general identity guarantee. Port comparisons should preserve the
pre-collapse coefficient/base-residual contract and separately compare both
native collapse outputs. The JSON records every source matrix, expected owner
and base-residual matrix, native pre-collapse values, and normal/special output
pixels and descriptors.

Reproduce with:

```sh
python3 decompile189/research/photosphere/checkpoint192/origins-holdout-probe.py
```

This remains bounded to synthetic single-channel source-pyramid construction
and collapse; it does not claim camera/YUV rendering behavior.
