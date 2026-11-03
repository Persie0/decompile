# Checkpoint 284 — original eligibility indirect-call ABI triage

## Verified source and public CI

[Public Playground corrected classification run #41568650097](https://github.com/Persie0/Playground/actions/runs/41568650097) **passed** using the exact 39 original +0x70 executable-section callsite contexts from the SHA256-pinned [checkpoint283 original ELF disassembly](https://github.com/Persie0/Playground/actions/runs/41562370692).

The original `BundleAdjustedEstimator` constructor installs object vptr `0x3fdca0`; its virtual slot **`+0x70`** contains `0x11ef24`, the per-image largest-component eligibility function. Its ABI is `x0=estimator`, `w1=image index`, `w0=boolean-like result`. Merely finding `ldr [vptr,#0x70]` and nearby `blr` does **not** prove the receiver is that estimator type.

## Original candidate partition

The conservative backward scan tracks explicit writes to `w1/x1` within the preceding 0x24-byte code window, stopping at a preceding call, `ret` or unconditional branch. The initial public test had a false potential integer clue at `0x17cc24` from an instruction before a function-ending `ret`; this was corrected before the final pinned run.

| Heuristic class | Candidates | Interpretation |
| --- | ---: | --- |
| Explicit recent integer-sized write to `w1` | **7** | Potentially compatible with native image-index ABI; receiver identity still unknown |
| Recent `x1` 64-bit/pointer-looking write | **15** | Often incompatible with image-index semantics; not proof of exclusion without dataflow |
| No recent identifiable write | **15** | Insufficient local context to classify |
| `x1` is itself the indirect `br` target | **2** | The `+0x70` value is the called function pointer, not a normal image-index argument |

The seven **priority investigation** source PCs, in original ELF coordinates, are:

```text
0x0f1ebc → blr 0x0f1ec0  // ldp w1,w2,[...]
0x11b950 → blr 0x11b954  // ldp w2,w1,[...]
0x11bed0 → blr 0x11bed4  // ldp w1,w2,[...]
0x322280 → blr 0x322284  // mov w1,w23
0x323bf8 → blr 0x323bfc  // mov w1,w2
0x344ee4 → blr 0x344ee8  // mov w1,w0
0x3450a8 → blr 0x3450ac  // mov w1,w0
```

These callsites **are not yet confirmed** to dispatch to `0x11ef24`. Multiple other original C++ classes can have a method at `+0x70`, and an integer first argument alone does not identify the receiver.

Representative negative evidence:
- `0x11b8f4 → 0x11b8f8` supplies `x1=sp+8`, a pointer-like argument.
- `0x11d6f4 → 0x11d6f8` supplies `x1=x8-0x18`, a pointer-like argument. The native estimator function at this address is **calling another object**, not invoking its own component query.
- `0xefd24` and `0x10fc38` load `x1` as the **indirect branch target**.
- `0x17cc24` no longer counts the prior function's `mov w1,#0x40` after correctly respecting the `ret` boundary.

## How to continue without false parity claims

For the seven index-shaped sites, inspect larger original call-function contexts and trace the object pointer passed in `x0` backward to its constructor or session owner. In particular, original session decompilation locates the `SessionImpl` estimator pointer at **`SessionImpl+0x48`**, so proving that a candidate's receiver came from this field (and has vptr `0x3fdca0`) would be much stronger than relying on the call offset alone.

The original `0x11bed0` candidate retrieves its receiver from `[x20,#0x58]`, which is **not** the established session estimator offset `+0x48`; the identity of `x20` still needs to be verified at its function entry before treating this as an exclusion.

The full classification with callsite-level context remains available in the public [checkpoint284 original evidence artifact](https://github.com/Persie0/Playground/actions/runs/41568650097). A source-controlled compact JSON retains the four groups, seven candidate PCs and original fingerprint.

## Limits

This is a static original-binary ABI heuristic, not executed original caller dispatch. It does not prove when actual GCam capture, preview, session flush or final rendering invokes component eligibility. **Do not enable runtime image filtering based on this checkpoint.**

Only public `Persie0/Playground` Actions ran. Actual Android Bionic RNG, device-camera calibration/correction, seam provenance and final stitched pixel parity remain unverified.
