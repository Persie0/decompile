# Checkpoint 290 — remaining original ARM64 +0x70 loads and six further non-eligibility paths

## Scope and original-binary proof

[Public Playground checkpoint290 original ELF validation](https://github.com/Persie0/Playground/actions/runs/41580982352) checks the same SHA-pinned original GCam 8.8.225 APK and `liblightcycle.so` as checkpoints 284–289, with original `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`.

Checkpoint284 reported 39 machine-code `+0x70` slot-load patterns. Seven index-looking sites were source-proven unrelated to estimator eligibility on verified camera/blender paths by checkpoints 286–289. `scan_original_remaining_virtual_calls.py` disassembles the remaining **32 original patterns** in full `0x100`-before/`0x80`-after context, recording receiver and argument writes without pretending a common vptr. **A `+0x70` load is not necessarily a C++ virtual-method call.** An immediately following BLR is also insufficient without tracing which register provides the receiver and method.

## Six additional exclusions

The separate `verify_original_rosette_and_nonvirtual_loads.py` checks original instruction bytes and original `R_AARCH64_RELATIVE` entries. It makes six more **receiver/path-scoped or syntactic** exclusions:

| Original load PC | Actual original source path | Why it cannot be assumed to be estimator eligibility |
| --- | --- | --- |
| `0x11b8f4` | Finalizer loads estimator `SessionImpl+0x48`, invokes estimator `+0x50` (`0x11eef4`) to get its `StandardRosette` child, retains the result as `x25`, and calls child `+0x70` with `x1=sp+8` | Child vptr `0x40dc10` is distinct from estimator vptr `0x3fdca0`, with different relocated `+0x70` method |
| `0x11ba24` | Finalizer invokes estimator `+0x50` again at `0x11ba18`, returns `StandardRosette` in `x0`, dispatches child `+0x70` with `x1=sp+8` | Again not an estimator receiver on the known native finalizer path |
| `0x23b15c` | `adrp x8,#0x413000; ldr x8,[x8,#0x70]; add x8,#0x10; str x8,[x0]` | PC-relative global lookup becomes an object field store, not a virtual-method call |
| `0x3fbdb4` | `adrp x16,#0x415000; ldr x17,[x16,#0x70]; add x16,#0x70; br x17` | GOT/PLT-style linker trampoline; no object vptr / C++ method +0x70 |
| `0x349aa4` | `ldr x8,[x0,#0x70]; mov w0,#1; ...; blr x8` | Direct object callback-field load at +0x70, not `ldr [vptr,#0x70]` |
| `0x349adc` | Same direct object callback-field structure in a neighboring cleanup function | Not a C++ estimator virtual +0x70 |

For the two finalizer paths, checkpoint187's independently established rosette constructor and checkpoint281's estimator vptr identify the object ownership; this checkpoint additionally resolves the **actual original ELF** `StandardRosette+0x70` relocation and asserts it is different from `0x11ef24`. No claim is made about arbitrary alternative receiver subclasses or newly invented device executions.

**Remaining 26 checkpoint284 load-pattern candidates are unproven**, not 26 known estimator callers. Several still look like stack-pointer output APIs, tail-call dispatch thunks or provider callbacks and need individual object-lineage analysis.

## Reproduction

```bash
python3 -m pip install capstone pyelftools
python3 research/photosphere/checkpoint290/scan_original_remaining_virtual_calls.py original.so \
  --output checkpoint290-original-receiver-windows.json
python3 research/photosphere/checkpoint290/verify_original_rosette_and_nonvirtual_loads.py original.so \
  --output checkpoint290-six-exclusions.json
```

These scripts **require the SHA-pinned original ELF**; they do not substitute approximate application code or static fixture replays. The original binary stays out of artifacts; the public workflow retains only machine-readable disassembly evidence and verifier conclusions.

## Parity boundary

The native `BundleAdjustedEstimator` real vptr remains `0x3fdca0` and its component-eligibility method `+0x70 → 0x11ef24`. No genuine **production session caller** has been verified, and checkpoint278's Rust eligibility helper must stay separate from image filtering.

The PhotosphereCleanroom checkpoint290 app PR models a different, already verified native **LinearCamera** clone → dimension resize → width-normalize sequence (`0xf1d48`), as an explicitly typed private helper. This is safe to port without pretending an estimator filtering caller or correction provenance exists. Android Bionic RNG, camera calibration/correction, seam provenance and real device panorama output still require independent tests.

Only public `Persie0/Playground` GitHub Actions were used with private checkout via `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. No private-repository Actions or unreviewed production filtering change.

Final public Playground run #41580982352 **passed** original ELF instruction and relocation assertions, the 32-window scan, the scoped Rust camera helper regression, and the full PhotosphereCleanroom library suite (**430 passed, 0 failed, 1 ignored**). This does not include Android/device testing.
