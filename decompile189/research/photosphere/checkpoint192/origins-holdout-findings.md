# Phase holdout findings

`origins-holdout-probe.py` ran 12 independent source configurations through
the original builder and both collapse entries (24 complete runs). The sources
were zero, all-255, checkerboard, centered impulse, and deterministic random;
the dimensions were 7×11, 8×13, 9×12, and 10×14. Row strides ranged from exact
width to padded odd/even values. Origins included −2,147,483,648,
−2,147,483,646, 0, and +2,147,483,646, including mixed-axis pairs. All 24
builders/collapses returned cleanly with no invalid-memory reports.

The independent reference matched all 1,282 signed-i16 owner coefficients and
2,314 base-residual bytes before collapse. This validates the phase filter
equation on varied inputs: filter centers remain `2*k`; phase selects the
leading output view and its allocation, and leading rows/columns copy from the
first interior samples. Both normal and special collapse outputs are retained
as native logical pixels and complete plane descriptors in the JSON.

Normal collapse was source-exact in 4/12 cases: the two zero and two all-255
fixtures. The remaining eight were not exact: checkerboards lost 39, 52, and
54 pixels; impulses lost 1 pixel in each of two shapes; random sources lost 2,
2, and 3 pixels. Across the full holdout set, the per-case difference count
ranged from 0 to 54. This is the observed boundary for the identity claim: the
original ramp corpus is exact for its 24 synthetic ramp cases, while arbitrary
source data is not guaranteed to survive normal collapse unchanged. The port
must compare pre-collapse owner coefficients and collapse outputs separately.

For compact comparison, the following SHA-256 values cover ordered holdout
data. Each digest hashes UTF-8 output of Python
`json.dumps(value, sort_keys=True, separators=(",", ":"))`:

| Data | Selection | SHA-256 |
|---|---|---|
| Inputs | Ordered case size, levels, pattern, seed, stride, origin, and source pixels | `307dc92d33012be85345442c25d3ad12ae9c198d029d8b046fb41d220ec1328b` |
| Pre-collapse | For each case, native mode-0 base-residual and owner-i16 logical matrices | `b7046a9e3b07402ee059dff9bec4d2051442f7135cb65d2e658d46e4b7833b14` |
| Outputs | Ordered case/mode records for both native modes: logical pixels and full base-plane width, height, stride, and bytes | `69d77f48302540c3884c342618a4f6853dfe4e7a01301d2a1bbab5d1b0ccac27` |

## Special collapse interior-view check

I independently checked the alternate edge call at `0x32cc34` for every
special collapse in the original 48-case corpus. All 112 captured calls matched
the corresponding child's phase-offset interior: the view data pointer was
`allocation_data + 2*phase_x + phase_y*stride_bytes`, the stride was unchanged,
and each view extent was `floor(parent_extent/2)+1`. The calls comprise 48 each
for levels 1 and 2, plus 16 for level 3. Of the 112 calls, 72 had a nonzero
phase pair and therefore a nonzero interior pointer offset.

The concrete 33×34, origin (−2,−2), coarsest example has a 7×7 child
allocation, 14-byte stride, and phase (1,1). At `0x32cc34`, the observed child
view is 6×6 at `allocation_data + 16` (`2*1 + 14*1`), with the same 14-byte
stride. This pins the phase handling at the edge pass itself: it reads the
interior view and does not include the allocated leading row or column.

The executable fixture and full native records are in
`origins-holdout-cases.json`. This remains single-channel synthetic
source-pyramid evidence, not a camera/YUV rendering claim.
