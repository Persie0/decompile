# Checkpoint 285 — original session callsite receiver provenance

## Verified original GCam ARM64 execution evidence

[Pinned original GCam 8.8.225 ELF public Playground run #41569375115](https://github.com/Persie0/Playground/actions/runs/41569375115) **passed** after extending the original disassembly checks. The original APK SHA256 was `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and ELF SHA256 was `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Checkpoint284 identified seven +0x70 indirect calls with recent integer-looking `w1` assignments. A method offset or integer `w1` does **not** identify the receiver as the original `BundleAdjustedEstimator` whose native C++ vptr is `0x3fdca0` and eligibility method `+0x70 → 0x11ef24`.

This checkpoint disassembles larger original functions around two **session** candidates and two distant index-looking candidates, tracking actual register and object-field provenance.

## Session alignment helper: 0x11bed0 → 0x11bed4

The original `SessionImpl` one-image alignment helper begins at **`0x11be38`**, and its original assembly proves the method receiver is saved in `x20`:

```asm
0x11be4c  mov x20, x0
...
0x11bec0  ldr x0, [x20, #0x58]
0x11becc  ldp w1, w2, [x8, #8]
0x11bed0  ldr x8, [x9, #0x70]
0x11bed4  blr x8
0x11bed8  ldr x0, [x20, #0x48]
...
0x11bef0  ldr x8, [x8, #0x28]
0x11bef4  blr x8
```

The candidate `+0x70` receiver is loaded from **`SessionImpl+0x58`**, **not directly from the established `SessionImpl+0x48` alignment-estimator field**, which is read separately four instructions later for a native `+0x28` AddImage call. This establishes a distinct **field provenance**. It does not read or identify the live `+0x58` object's vptr; pointer aliasing cannot be excluded from static disassembly alone. It is therefore **not a confirmed estimator eligibility call**.

## Session finalize/preview candidate: 0x11b950 → 0x11b954

```asm
0x11b918  ldr x0, [x21, #0x48]  // estimator field
0x11b924  blr x8                 // method +0x50
0x11b934  blr x8                 // method +0x28
0x11b940  blr x8                 // method +0x10
0x11b944  ldr x8, [x0]
0x11b948  mov x25, x0
0x11b94c  ldp w2, w1, [sp, #0x4c]
0x11b950  ldr x8, [x8, #0x70]
0x11b954  blr x8
```

This `+0x70` call's receiver **comes from the return value of the intervening virtual call at `0x11b940`**, rather than directly from the session estimator field. The return object's type and vptr are unverified. Do **not** assert it is the estimator based merely on its upstream ancestry.

## Two other index-looking candidates

- `0x322280 → 0x322284`: native `mov w1,w23`; the original same-function loop increments `x23` and compares against 3 at `0x322250`. This looks like three indexed channels or components, but their type is not identified.
- `0x323bf8 → 0x323bfc`: `w1=w2` from the incoming third integer argument, and the method return is consumed by subsequent size/count logic. The receiver is the incoming `x0`; its vptr is unverified.

Both are genuine original `+0x70` indirect calls in the ELF, **not proven image-eligibility method invocations**.

## Next parity boundary

The cleanest new evidence would capture a candidate's **actual receiver vptr** at its original `BLR` boundary and compare to the source-backed `0x3fdca0`; alternatively trace its construction and session ownership conclusively in original binary data. At this checkpoint neither of the session candidates is a proven call to original `0x11ef24`.

The existing Rust `native_largest_component_eligibility` helper must remain isolated from pose optimization and panorama-output filtering until the native callsite/session phase is proven.

## Limits

Static original assembly windows and source-backed register assignments only. This is **not** a device execution of eligibility from a live session, not a proof of graph filtering policy at Save/Render, and not verification of Android Bionic RNG, camera calibration/correction, seam provenance or stitched pixel output. GitHub Actions ran exclusively in public `Persie0/Playground`; no private-repository Actions.
