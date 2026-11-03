# Checkpoint 283 — original executable-section virtual-call scan with positive control

## Original ELF validation

[Public Playground original GCam 8.8.225 ARM64 run #41562370692](https://github.com/Persie0/Playground/actions/runs/41562370692) **passed**, verifying exact original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

**Correction to checkpoint281's callsite scanner:** scanning a whole executable PT_LOAD segment linearly without a robust skip-data strategy can stop before later function bytes. A zero-result callsite search using that method is not adequate evidence of absence. This checkpoint instead disassembles the original ELF sections marked `SHF_EXECINSTR`, enables Capstone's `skipdata` handling, and validates a **known original C++ virtual call**.

### Positive control

Original `0x11e414: ldr x8,[x8,#0x20]` followed by `0x11e418: blr x8` was positively detected. The same original binary [checkpoint277 disassembly](https://github.com/Persie0/decompile/pull/85) established these instructions in an image-removal/provider path. The scanner refuses to pass if the positive control is missed.

### Original executable-section findings

| Vtable-style load displacement | Original loads found | Possible same-register `BLR/BR` within 16 instructions / 0x40 bytes |
| --- | ---: | ---: |
| `+0x20` (positive-control displacement) | 1,383 | **256** |
| `+0x30` (original estimator removal method offset when receiver has its vptr) | 872 | **160** |
| `+0x70` (original estimator eligibility method offset when receiver has its vptr) | 222 | **39** |

**These 39 are candidate instruction patterns, not 39 confirmed calls to the original estimator's largest-component eligibility method.** Other C++ object types have their own virtual table entries at `+0x70`, and nearby `BLR` instructions may be control-flow or dataflow unrelated to a preceding load.

Sample genuine candidate instruction pairs on `+0x70`: `0x11b8f4→0x11b8f8`, `0x11bed0→0x11bed4`, `0x11d6f4→0x11d6f8`, `0x10f8ac→0x10f8b0`, `0x31e104→0x31e108`. Their actual receiver identity is **unverified**. In particular the original estimator implementation at `0x11d6f4` loads its receiver from `[x20+0x70]` and passes a pointer as the next argument, so treating that offset match as its own image-eligibility call would be unfounded.

The full original disassembly contexts, including exact PCs, loaded registers, adjacent `BLR/BR`, original executable section coverage, and candidate lists, are archived in the [public workflow artifact](https://github.com/Persie0/Playground/actions/runs/41562370692).

## What has and has not been proved

- Original estimator **vptr `0x3fdca0`** and virtual method **`+0x70 → 0x11ef24`** are proven by checkpoint281's original constructor and relocation data.
- Calling the original native component method after loading the real vptr pointer yields the same four graph eligibility outcomes, as executed in [checkpoint282](https://github.com/Persie0/decompile/pull/90).
- The **production receiver and actual indirect callsite** of the virtual `+0x70` method are still **not** proven. An arbitrary load from a class vtable at `+0x70` does not establish that the receiver is the estimator.

Do not wire Rust component eligibility to pose optimization or final image output until its real session-stage caller and expected behavior are confirmed.

## Next step

For original `+0x70` candidates near native registration or session wrappers, trace the source of the object pointer loaded before the virtual call. Match its vptr to original `0x3fdca0` by class construction, stored-field provenance or a controlled runtime capture. Also inspect other original GCam native libraries if the call crosses a shared-library boundary.

No private-repository Actions were run. Original real Android RNG, camera calibration/correction, seam provenance and device output remain open.
