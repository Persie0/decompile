# Checkpoint 286 — original native camera virtual dispatch excludes two apparent graph-query callers

## Verified original binary run

[Public Playground original GCam 8.8.225 ARM64 run #41571297296](https://github.com/Persie0/Playground/actions/runs/41571297296) **passed** the native constructor/vtable/clone/resize assertions. APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`; original liblightcycle.so SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

## Original object identities — not merely same virtual offset

The actual original ELF relocated virtual method words are:

| Native object type | Original object vptr | Method slot +0x70 | Target |
| --- | --- | --- | --- |
| `LinearCamera` | **`0x40d540`** | `0x40d5b0` | **`0x3317bc`**, native camera dimensions/resize |
| `BundleAdjustedEstimator` | **`0x3fdca0`** | `0x3fdd10` | **`0x11ef24`**, per-image largest-component eligibility |

The same `+0x70` virtual offset therefore denotes entirely different operations on these two original C++ classes.

## Session source camera: 0x11bed0 is resize

The earlier independently established original camera lineage in [checkpoint217](../checkpoint217/source-camera-lineage.json), [checkpoint187](../checkpoint187/live-rosette-camera-calibration.md) and [checkpoint226](../checkpoint226/live-camera-lineage.md) traces a fresh linear camera built by native `0x331344`, cloned at the builder and factory boundaries, then stored at **`SessionImpl+0x58`**:

```asm
0x11a298 str x24,[x0,#0x58]    // original session constructor camera pointer
0x11bec0 ldr x0,[x20,#0x58]    // camera model
0x11becc ldp w1,w2,[x8,#8]    // actual decoded still-image dimensions
0x11bed0 ldr x8,[x9,#0x70]    // camera method
0x11bed4 blr x8
0x11bed8 ldr x0,[x20,#0x48]   // SEPARATE estimator owner
```

This checkpoint executes the **actual ARM64 native** `LinearCamera` constructor, checks its real vptr `0x40d540`, loads the vtable slot `+0x70` and *calls the loaded native function*, observing correct binary32 camera word/dimensions for source still sizes **4032×3024** and **3024×4032**.

**Thus `0x11bed0` is a camera-image-size call on the verified ordinary fresh `LinearCamera` path, not estimator component eligibility `0x11ef24`.** The original whole `SessionImpl::AlignOneImage` was not run end-to-end in this checkpoint; the conclusion joins the prior original constructor lineage and this original virtual-method execution.

## Finalizer rosette camera: 0x11b950 is also resize

Original checkpoint187 also established that finalization calls the estimator `+0x50` accessor to obtain its `StandardRosette`, looks up its camera at index 0, clones that camera through virtual `+0x10` at **`0x11b940`**, reads source-0 dimensions with `ldp w2,w1,[sp,#0x4c]`, then calls the returned clone's `+0x70` at **`0x11b950–0x11b954`**.

This checkpoint executes an original native `LinearCamera` clone, verifies the clone has **the same `0x40d540` vptr**, applies `+0x70` resize to **1600×1200** and **3000×4000**, and asserts the original source camera was not mutated. Again, the loaded target is **`0x3317bc`**, not `0x11ef24`.

**This eliminates `0x11b950` as an estimator-eligibility call on the native normal LinearCamera rosette path.** It does not prove every arbitrary saved or imported camera subtype has the same vptr, nor that the complete native session finalizer executed in this controlled camera-method probe.

## Native checkpoint outputs

Four original ARM64 virtual resize cases passed, each saving nine f32-or-i32 camera words (stored FOV radians, intrinsics, reciprocal intrinsics, center and dimensions). Exact word results and original source assembly identities are stored in `native-original-camera-vptr-disambiguation-compact.json` and the [public workflow evidence](https://github.com/Persie0/Playground/actions/runs/41571297296).

The experiment uses a **host `tanf` proxy rounded to float32** for imported libm; it does *not* demonstrate Android Bionic `tanf` bit parity or calibrated physical-device geometry.

## Remaining caller candidates and parity limits

The original estimator component-eligibility method `0x11ef24` still has no identified application-side `BLR` caller. Checkpoint284's other integer-looking candidates include `0xf1ebc`, `0x322280`, `0x323bf8`, `0x344ee4` and `0x3450a8`; many may likewise be camera/model or unrelated C++ methods.

**Do not wire the checkpoint278 Rust eligibility helper into pose optimization or rendering from these results.** Real Android RNG, camera calibration/correction, seam provenance and final panorama pixels remain open. All GitHub Actions were confined to public `Persie0/Playground`; no private-repository Actions were used.
