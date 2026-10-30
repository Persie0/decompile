# Checkpoint 232 — original AddImage wrapper and native extractor initialization gate

Pinned original: Google Camera 8.8.225.510547499.09,
APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`,
ARM64 `liblightcycle.so` SHA256
`878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Executed native caller progress

[Public original-code run 40994280351](https://github.com/Persie0/Playground/actions/runs/40994280351)
passed all four valid first-image source sizes through `0x1261d0`.
It enters the real original `AlignmentEstimator::AddImage(0x11d570)`
and actual wrapper `0x126188`, invokes `StandardRosette`'s native
virtual `+0x30` pose lookup, and retains its nine binary32 pose words.
The controlled source orientation was an identity f32 3×3, and the
native method returned the identity nine-word matrix
`[0x3f800000,0,0,0,0x3f800000,0,0,0,0x3f800000]`
without substituting the rosette method.

The parent pointer at estimator `+0x08` is deliberately a synthetic
zero-filled object. The image wrapper, two image-provider append/count
methods and imported `tanf` are also synthetic. The original extractor
has **not yet run**. The sole runtime native-path skip before this
stage remains Android diagnostic string formatting on width mismatch
(never the camera resize, feature vector, rosette or pose methods).

## Imported trigonometry and initialization barrier

The original wrapper `0x126200` calls PLT `0x3fbc30` and
uses its binary32 output as part of the feature extractor orientation
setup. The exact symbol was resolved from the original ELF's
`.plt`/`.rela.plt`: **`atan2f`**, taking f32 operands in ARM64
registers `S0` and `S1`. The first continuation run
[40994474273](https://github.com/Persie0/Playground/actions/runs/40994474273)
failed because that import was unresolved (reached null in the
synthetic Android runtime). A diagnostic
[40994703340](https://github.com/Persie0/Playground/actions/runs/40994703340)
confirmed `atan2f` and deliberately refused to substitute an
unverified single-argument math function.

The next attempted run
[40994819251](https://github.com/Persie0/Playground/actions/runs/40994819251)
used **only** a Python `math.atan2(y,x)` rounded to f32 for this
externally imported Bionic function, keeping original GCam ARM64
instructions unchanged. The original wrapper then called the real
oriented-patch extractor pose configuration at `0x3a1da0`, where
the zero-initialized parent failed the **actual native assertion**
in `cityblock/portable/vision/image_features/oriented_patch_features.cc`
line 50. The original native code tests extractor byte
`[extractor+0xd9]` and treats zero as *not initialized*.
The native extractor at `0x3a2560` was not reached in that run.

This is a meaningful construction dependency, **not** proof that
zero flags can be bypassed safely or that the actual image pipeline
has run. Earlier static research
[checkpoint42](../../docs/photosphere/google-camera-photosphere-checkpoint-42-oriented-patch-feature-records.md)
identified setup `0x125ae4 -> 0x3a1808` with integer configuration
arguments 8 and 6, used to initialize the 16 oriented sampling grids.
The full parent constructor/FAST detector ownership needs recovery
before calling the real feature extractor.

## Pending controlled probes

- `native_extractor_pose_gate_probe.py`: eight controlled orientation
  matrices; runs original wrapper and records the two original
  `atan2f` input-register values and the f32 result of the **explicit
  Python libm replacement**. Stops before `0x3a1da0` to avoid
  the known invalid synthetic extractor. This can validate the
  original argument expression, **not** Bionic `atan2f` bits.
- `native_extractor_ctor_disasm.py`: original constructor and
  initializer disassembly around `0x125ae4`/`0x3a1808`,
  permitting a later properly initialized extractor.
- Both run from public `Persie0/Playground`, after checking the
  original APK/ELF SHA256 values; never via private repository Actions.

## Remaining exact-parity boundary

Actual original `0x3a1808` constructor execution, interest-point
detector ownership, decoded image pixel buffers and native feature
extraction/descriptors/rays are **not yet verified**. No production
camera or registration changes should be inferred. The controlled
pose and external math tests cannot prove full original GCam image
or physical-device equality.
