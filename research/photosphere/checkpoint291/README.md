# Checkpoint 291 — original estimator-child +0x70 is a rosette dispatch

## Verified claim and limits

The remaining checkpoint290 `0x11d6f4 → 0x11d6f8` candidate is a virtual call **inside** original `AlignmentEstimator::AddImage` (`0x11d570`). The method's own `x20` receiver is retained from `x0` at `0x11d590`; at `0x11d6e4` it reads **`[x20+0x70]`**, not the estimator object's initial vptr. The call receives `x1 = [x20+0x40]-0x18`, a pointer-like entry, not a verified image index.

The independent original constructor chain recorded at checkpoint187 establishes that `estimator+0x70` is constructed through `0x343d24 → 0x343e74`, where the **`StandardRosette`** constructor stores vptr `0x40dc10` (`0x343e88 / 0x343e94 / 0x343ea8`).

The source-backed original ELF `R_AARCH64_RELATIVE` table gives:

| Object actually dispatched | C++ object vptr | `+0x70` method |
|---|---|---|
| Normal `StandardRosette` child | `0x40dc10` | **`0x3454ec`** |
| `BundleAdjustedEstimator` | `0x3fdca0` | **`0x11ef24`**, eligibility |

The original **rosette method body itself** was also recovered from the same pinned ELF:

```asm
0x3454ec  add x8, x0, #0x10
0x3454f0  cmp x8, x1
0x3454f4  b.eq #0x345508
0x3454f8  ldp x8, x2, [x0, #0x10]
0x3454fc  mov x0, x1
0x345500  mov x1, x8
0x345504  b #0x124510
0x345508  ret
```

On the non-alias path, this passes the `[rosette+0x10,rosette+0x18]` range and the output container pointer to helper `0x124510`; identical source/destination bypasses the helper. It is a **range-transfer operation**, not a per-image integer-index eligibility query. The precise copying/allocation behavior of `0x124510` has **not** been executed or separately decoded here; do not infer exact pose-vector copy/pixel parity from this tail-call alone.

Therefore **`0x11d6f4` does not call estimator eligibility on the verified ordinary AddImage child path**. This is a receiver-class distinction, not proof that all possible alternate imported subclasses behave like `StandardRosette` or that a real whole-session caller has been captured.

Two additional original `+0x70` patterns are not vtable method loads:
- `0xeeff0`: PC-relative global pointer lookup (`adrp x8, #0x412000`) followed by `ldrb w8,[x8]` and a flag branch.
- `0x349b40`: direct function-pointer **object field** load `ldr x8,[x19,#0x70]`, not `[vptr,#0x70]`. Its callback is passed `w0=1`, `x1=x2=x19+0x60`.

These conclusions are checked against original pinned ARM64 bytes, not only prior transcriptions. [Public Playground run #41582039198](https://github.com/Persie0/Playground/actions/runs/41582039198) passed the verifier and archived original disassembly of `0x3454ec`. The original APK/ELF are SHA256-pinned as in checkpoints 284–290: `liblightcycle.so` `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

The accounting is now **39 original slot-load patterns: 16 explained on verified paths / 23 unclassified**. This is not an exhaustive search for all possible virtual-call encodings or other original libraries. An actual production eligibility caller of `0x11ef24` remains unknown; keep the Rust component-eligibility helper isolated from runtime image filtering.

## Reproduction

```bash
python3 -m pip install capstone pyelftools
python3 research/photosphere/checkpoint291/verify_original_estimator_child_dispatch.py original.so \
  --output checkpoint291-original-verification.json
```

Original static verification runs **only in the public `Persie0/Playground`** workflow with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. No private repository Actions; no production `PhotosphereCleanroom` wiring unless the original method semantics, actual receiver, and session phase are demonstrated. Device camera correction, Android libc RNG, seams and pixel-output parity remain open.
