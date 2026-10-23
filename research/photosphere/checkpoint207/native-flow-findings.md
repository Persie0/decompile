# Retained flow source constraints and binary32 intensity/row callbacks

Target ELF SHA-256: `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

The native path is inverse-compositional in the bounded sense established here: source point triples and source gradient records are retained while projected target intensity/residuals change. No fractional target-gradient lookup occurs. Checkpoint178 already traced the retained gradient lifecycle; its earlier numerical experiment used the update convention corrected by checkpoint206 and did not also replace transformed-point Jacobian coordinates.

`0xfefdc`'s ordinary constructor writes source `(pixel_x-cx)/fx`, `-(pixel_y-cy)/fy`, `-1` triples (scalar path0xff124..0xff14c and vector path0xff19c..0xff1b8). `0xff1c8` builds the source focal-scaled gradient records as documented in173/178. The current projected sample vector is separate from those records.

`0xffab0` calls the target sampler, selects valid source indices, copies the original three-float point columns and two-float gradient metadata unchanged, and subtracts the stored source intensity in f32. Original `0xfdcc0` then reads the first two retained point components directly and computes each Jacobian row. It does not divide newly rotated points by z or read a target gradient table.

The fresh probe runs the complete compaction and Jacobian callbacks from the original ELF. Target image samples/validity and preallocated matrix resize are controlled; copying, compaction, residual subtraction and all row arithmetic remain original. Seven cases produce14 rows, including sparse/all-invalid selections, changed target projections with identical retained inputs, the old checkpoint39 numeric row and signed zeros. Exact IEEE byte strings avoid decimal parsing ambiguity.

The complete ordinary target sampler `0xff7dc` also executes, with only focal/principal getters controlled to fx=fy=1,cx=cy=0. It applies strict `1<u<W-1`, `1<v<H-1`, truncates to the bilinear cell, and evaluates weights/additions in separate f32 operations. Two original tight/padded planes cover34 coordinates, including immediate boundary neighbors, NaN and infinity. Invalid entries do not become usable intensity samples.

The port freezes source x/y, positive source focal-scaled derivatives and source byte intensity, uses y-up source coordinates, reproduces binary32 Jacobian/interpolation order and corrects the former2-pixel margin. Its public image-pose transform and regularized f64 normal-equation solve remain independent. The native camera-correction branch, original mixed-pose accumulation/caller acceptance, image decoding and whole original optimizer are not proven equal by these callbacks.

Reproduction: install `unicorn`, `capstone`, `pyelftools`; run `native_flow_constraints_probe.py` and `native_flow_sampling_probe.py` with the original hash-pinned ELF at research/native/liblightcycle.so. Numerical outputs are in the sibling JSON files. The probes publish no original binary or full decompiled method body.
