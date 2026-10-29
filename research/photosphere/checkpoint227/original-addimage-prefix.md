# Checkpoint 227 — original AlignmentEstimator::AddImage camera prefix

Target original GCam 8.8.225.510547499.09:
APK SHA-256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`;
ELF SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## New original integrated execution

Unlike checkpoint226's replay of a statically reconstructed call order,
the [public checkpoint227 ARM64 run](https://github.com/Persie0/Playground/actions/runs/40909723533)
actually **enters original `AlignmentEstimator::AddImage` at 0x11d570**
in Unicorn and executes all original instructions through
`0x11d5f0` (exclusive), including the real native camera vtable clone
and conditional width-resize methods.

The harness supplies a minimal estimator with `estimator+0x78`
virtual count/index method and `estimator+0x88` matcher width, a
fresh null-correction native LinearCamera constructed at 1600×1200
then resized to the supplied decoded image dimensions using the
original camera methods, and a dummy saved pose pointer.

The original `AddImage` function itself:
- Reads `estimator+0x78` and calls its virtual `+0x20` at
  `0x11d5b0`, obtaining the injected index.
- Calls incoming camera virtual `+0x10` at `0x11d5c4`, preserving
  the source camera and producing a distinct native clone.
- If `estimator+0x88 != 0`, calls cloned camera virtual `+0x18`
  for width and compares it with the matcher width
  (`0x11d5c8–0x11d5ec`).
- For mismatch, branches to `0x11e0b0`. The original
  `0x11e0b0–0x11e144` code only constructs an Android diagnostic
  message, which crashes when its process-global logger is absent
  in the bounded test VM. The **only bypass** replaces that logging
  region with a direct jump to `0x11e148`, leaving the native
  `+0x68` width-resize call at `0x11e158` intact and preserving
  the real return to `0x11d5f0` via `0x11e15c`.
- The probe terminates immediately before `0x11d5f0`;
  it never executes feature extraction, alignment registration
  child insertion, or the complete AddImage return.

## Reproduced native results

| Case | Decoded dimensions | Matcher width | Branch | Final native clone |
|---|---|---:|---|---|
| identity_width | 1600×1200 | 1600 | no | 1600×1200 |
| match_image_1280 | 1280×960 | 1280 | no | 1280×960 |
| normalize_1280 | 1280×960 | 1600 | yes | 1600×1200 |
| normalize_portrait | 3024×4032 | 1600 | yes | **1600×2133** |

All four original-entry cases succeeded, including the check that
the pre-call source camera words were unchanged. The records in
[native-addimage-prefix.json](native-addimage-prefix.json) retain
nine f32/u32 camera words at source, initial clone and final clone,
the branch outcomes, count-provider calls and native `tanf`
argument/result words.

The first two attempts failed **only in the Android logging initializer**
before reaching native camera resize; this is specifically disclosed.
See [run 40909251200](https://github.com/Persie0/Playground/actions/runs/40909251200)
and [run 40909484712](https://github.com/Persie0/Playground/actions/runs/40909484712)
for auditability. The successful run uses the logging-only skip and
executes the native width-resize virtual call.

## Rust implementation boundary

App checkpoint227 adds a separate
`NativeLinearCamera::estimator_addimage_camera` method which invokes
the native-compatible reconstructing clone and conditional width
resize on **that clone**, leaving its source untouched. It is
explicit/opt-in only and shared by the checkpoint226 fresh-handoff
helper. The Rust regression compares all four original-entry cases,
including all 36 source, 36 clone and 36 final native words, and
the captured `tanf` call order.

No selection of the unknown original camera for arbitrary stored or
imported source images has been changed. No original native feature
descriptors, ray alignment, Java execution, original non-null
correction state, physical capture or pixel equality has been proved.

## Follow-up priority

To go beyond `0x11d5f0` with real AddImage instructions, reconstruct
estimator vector objects `+0x38/+0x40/+0x68/+0x70/+0x78/+0x80`,
feature extractor inputs, feature ownership and child vtables.
That must use bounded valid native object layouts, not blind pointer
stubs or mutating the public camera policy.
