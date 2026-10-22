# Checkpoint 192: phase-leading source-pyramid build and collapse

## Result

The nonzero-origin source pyramid and both original collapse entries form a
bounded, numerically verified port domain. The pinned ELF's complete builder
`0x3297ec` and normal/special collapse entries `0x32b348` / `0x32cb18` were
run together for 48 synthetic single-channel cases: 9×7, 18×17, and 33×34;
eight signed even origins per size; both collapse modes. All 48 builders and
collapses returned to the harness sentinel with zero invalid memory accesses.
For the three synthetic ramp shapes in this initial corpus, normal collapse
reproduced every source byte in all 24 origin/mode-0 runs. This is specific to
those ramp fixtures, not a general roundtrip guarantee: the independent
non-ramp holdouts match pre-collapse owner coefficients but often lose source
detail during normal collapse (see `origins-holdout-findings.md`).

## Phase-leading contract

For each next-level axis, the phase pair is a leading subview offset as well
as an allocation adjustment. The builder retains the aligned origin and
phase pair at each level:

| Value | Rule |
|---|---|
| `half` | signed division by 2, truncating toward zero |
| `phase` | `half & 1` |
| `aligned` | `half - phase` |
| allocated extent | `floor(previous_extent / 2) + 1 + phase` |
| reducer output view | `floor(previous_extent / 2) + 1` |
| reducer view start | `(phase_x, phase_y)` inside allocated plane |

The native reducer receives the phase in `x2`/`x3`; its output wrapper points
into the allocated level at byte offset `2*phase_x + row_stride_bytes*phase_y`.
The same relationship holds for the first-level `0x3a3a8c` predictor and the
higher-level `0x3a3b48` reducer. It is also visible at their caller's returned
view `0x3299fc`.

The phase does **not** shift filter centers in the input. At every transition,
the filter centers remain `2*k` on each axis; phase chooses where the output
view is written. The five-tap reducer uses weights `[1,4,6,4,1]`, clamps the
source index at each edge, adds 8 before arithmetic shift by 4, and narrows
after each axis pass. The first byte-domain predictor rounds both passes in
the byte domain and then scales its signed-i16 results by 128. Once the view
is written, the native builder fills a leading phase column by copying column
1 into column 0, then fills a leading phase row by copying row 1 into row 0.
When both phases are set, the corner therefore copies the first interior
sample. These operations initialize the entire allocated owner plane before
the next level consumes it.

Collapse preserves the same alignment. At every `0x32bf50` upsample-add, the
native child source wrapper starts at that child's phase offset and has the
reducer-view dimensions. The destination is the whole allocated parent plane.
The full expansion is cropped from its right/bottom edges to the destination
extent. The independent Q15 expansion plus signed saturating-add reference
matches every recorded destination sample for normal and special collapse.

The alternate edge path also reads each phase-offset child interior view. I
checked all 112 calls to `0x32cc34` across the 24 special-collapse runs. Every
view starts at `allocation_data + 2*phase_x + phase_y*stride_bytes`, retains
the allocation stride, and has extent `floor(parent_extent/2)+1` on each axis.
For the coarsest level of 33×34 at origin (−2,−2), the allocation is 7×7 with
14-byte stride, while `0x32cc34` receives the 6×6 interior at byte offset 16
(one 2-byte column plus one 14-byte row). This confirms the special edge passes
operate on the interior child view, not its phase-leading allocation.

Example: 9×7 at origin `(-2,-2)` has level dimensions 9×7, 6×5, 5×4 and
phases `(0,0)`, `(1,1)`, `(1,1)`. The 5×4 reducer view in the 6×5 plane starts
one column and row inward. The next 4×3 view in the 5×4 plane has the same
leading offset. Collapse reads that 4×3 view, expands it to 7×5, and crops one
trailing column to reconstruct the 6×5 parent.

## Evidence and scope

`origins-native-collapse-cases.json` preserves each complete native run,
including owner vectors, phase/origin arrays, reducer arguments, intermediate
views, collapse traces, and final bytes. `origins-numeric-verification.json`
records the independent collapse assertions over all 48 cases.
`origins-phase-reference-fixtures.json` contains expected base residuals and
all signed-i16 owner coefficients for each run; its independent calculation
matches 10,288 signed coefficients and 23,856 base residual bytes exactly.
This closes the paired-phase ambiguity by checking coefficients before
collapse as well as collapse destination output. The holdout corpus contains
12 separate varied-pattern builds and both normal/special outputs;
`origins-holdout-summary.json` provides compact counts and canonical
input/pre-collapse/output SHA-256 digests. Reproduce with:

```sh
python3 decompile189/research/photosphere/checkpoint192/origins-native-collapse-probe.py
python3 decompile189/research/photosphere/checkpoint192/origins-verify-numeric-contract.py
python3 decompile189/research/photosphere/checkpoint192/origins-phase-filter-reference.py
python3 decompile189/research/photosphere/checkpoint192/origins-holdout-probe.py
```

The ELF SHA-256 is
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.
The source uses a padded byte stride and a deterministic nonconstant ramp.
Allocator/image construction and two virtual-image destructor callsites are
bounded harness stubs; builder filters, residual writes, collapse edge passes,
upsample-add and byte reconstruction execute from the original ELF. This is
single-channel source-pyramid evidence, not a full YUV renderer/camera claim.

An early hypothesis that phase also shifted input filter centers was rejected:
testing offsets `−1`, `0`, and `+1` on both axes across the 24 unique builds
produced 0/4,712 mismatches only at zero shift. For example, an x-only shift
of −1 mismatched 2,157/4,712 coefficients; an x-only shift of +1 mismatched
2,160/4,712. The phase-independent-center model matches all 10,288 owner
coefficients in the 48 mode-specific runs, while phase still moves each output
view and initializes its leading margins as described above.

The prior generic vector decoder treated any nonzero eight-byte word as an
object pointer. A nonzero `+0x58` phase pair then looked like an unmapped
address. This was a post-emulation harness error; coordinate/phase vectors
must be decoded as two signed i32 values, while object-pointer decoding is
limited to owner fields `+0x10` and `+0x28`. A second provisional assumption,
that phase only changed extents and collapse crop sizes, was incomplete. The
native reducer and collapse both select a phase-offset interior view.

## Independent-port recommendation

Extend the isolated source-pyramid owner with aligned-origin/phase metadata.
Allocate `floor(n/2)+1+phase` at each level, create a reducer view beginning
at `(phase_x, phase_y)`, and pass both phase values through the first and
higher reducer calls. For collapse, pass the child interior view, then expand
and crop into the entire parent allocation. Keep the existing Q15 arithmetic,
signed narrowing, and saturating add contracts. Do not wire this into the
production renderer from this evidence alone; the source-pyramid and collapse
numeric contract is covered, while camera-derived Y/Cb/Cr origins, full
renderer call policy, and device captures remain separate joins.

The bounded app constructor also constrains native positive signed-i32 width,
height and level-count words before source-buffer access or per-level preflight.
The isolated evidence does not establish a narrower maximum count, so
in-range allocation failures remain fallible instead of introducing an
empirical level cap. Collapse applies the same bounds to the owner and each
stored plane before using its metadata.
