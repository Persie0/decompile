# Checkpoint 308 — full original early mask/retry loop

## Source and verified boundary

Original Google Camera 8.8.225.510547499.09 ARM64 `liblightcycle.so` pinned to
SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Earlier checkpoint307 executed an isolated random candidate picker and
count-one gate. This checkpoint executes the **continuous original
ARM64 control-flow path** from the original `0x313948` selection,
through the candidate-coordinate mask read and branch at
`0x31396c–0x313998`, and back through the original
`0x3140b0–0x3140c0` retry/count loop. No replacement Python
implementation of the loop controls original branch outcomes.

The only intercepted external function is imported `rand()`:
its original BL transfers to a single test-only `RET` stub whose
W0 return word is supplied by an explicit synthetic fixture.
The native candidate memory, signed quotient/remainder, candidate
coordinates, pixel pointer/stride, mask loads and all other original
instructions remain unmodified.

## Original branch and marker semantics

Original source pins in `verify_original_line_mask_cfg.py`
cover **32 original ARM64 instructions** and the complete
`0x31367c–0x3145c8` function CFG (**979 instructions, 1,067 edges**),
plus 8,546 FDEs.

- `0x31396c` loads the selected packed word as **w19=x, w20=y**.
- `0x313970–0x313990` loads the source mask structure and uses
  a **signed stride**, reads `mask[y*stride+x]`.
- `0x313994` compares the mask byte against **`0xc8` (200)**.
- `0x313998` branches immediately to `0x3140b0` if
  the byte is **not 200**, avoiding the geometric validator.
- If the byte is 200, it falls through to `0x31399c` for the
  downstream geometric check — **200 is eligible for geometry,
  not proof the candidate is ultimately accepted.**
- `0x3140b0` compares the **pre-decrement** active count to two;
  for count >=2, it decrements at `0x3140bc` and loops to
  `0x313948`. For count one, it exits at `0x314380`.
  The final one-candidate draw is still consumed.
- In the *later* unexecuted geometry path, `0x313ac0–0x313ac4`
  writes byte `0x96` (**150**) to the pixel mask; this is a
  separately verified instruction, not a state transition exercised
  by this early-rejection experiment.

The earlier `0x313914` check branches away for zero candidates;
a single candidate is not rejected by this initial count check
(`cmp w9,#1; b.lt`). The original loop's entry setup is
outside the bounded fragment and is not source-executed here.

## Continuous original machine-code execution

`native_original_line_mask_retry.py` builds small synthetic
32x32 image masks, signed 32-byte stride, and original packed x/y
records. A bounded Unicorn run executes actual original ARM64
instructions from `0x313948` and stops at one of two true
control-flow boundaries:

- `0x31399c`: a candidate with mask **200** needs downstream
  geometric validation; the native array's selected slot has
  already been overwritten by the last active candidate, but
  active count has **not** decreased.
- `0x314380`: all candidates have failed the early mask
  check, including the final count-one candidate whose extra
  `rand` return is still consumed.

The **10 native scenarios / 26 synthetic rand outputs** include:
repeated failures from masks 0, 100, 150, and 255;
source-ready mask 200 on the first attempt, after one or two
rejects, and after shrinkage to count one; and both count-one
entry/exit boundaries. All original source PC markers,
selected candidate words, mask bytes, physical candidate memory
after each copy, pre-count gates and terminal states are frozen
as `checkpoint308-original-mask-retry.json`.

The paired Rust app test compares every case with the freshly
generated original source oracle and replays its same 26 controlled
`rand` outputs through an isolated Rust mask precheck. No live
stitching, camera correction/calibration, refit, native Ceres,
seam or pixel-comparison path is modified.

## Limits

The original imported Bionic `rand` implementation is **not**
executed; its returns are synthetic. The original geometry
routine **after** `0x31399c` is not executed by this experiment.
Original capture-time input masks, draw interleaving across
threads/libraries, `srand` timing and final Photo Sphere output
are **unknown**. This improves an isolated native parity boundary
but does **not** establish original-device 1:1 parity.

Run all GitHub Actions only in **public `Persie0/Playground`**;
use the configured
`secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`
for read-only checkouts of private app/research files. No private
repository Actions were run.
