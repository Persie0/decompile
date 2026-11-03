# Checkpoint 289 — original LinearCamera source proves a third +0x70 false-positive on a verified caller path

## New original ARM64 evidence

The original Google Camera 8.8.225 APK and liblightcycle.so were SHA256-pinned and disassembled in [public Playground run #41579018086](https://github.com/Persie0/Playground/actions/runs/41579018086). The job archived `checkpoint289-original-x22-receiver-context` with a much wider native disassembly than checkpoint285. The production GCam session was **not** executed end-to-end.

The unresolved checkpoint288 candidate `0xf1ebc` is inside an original function beginning at `0xf1d48`. Its source receiver **is exactly the third incoming argument**:

```asm
0xf1d48  sub sp, sp, #0xe0
...
0xf1d7c  mov x22, x2
...
0xf1e9c  ldr x8, [x22]          ; original arg3's vptr
0xf1ea0  mov x0, x22
0xf1ea4  ldr x8, [x8, #0x10]
0xf1ea8  blr x8                 ; clone of arg3
0xf1eb0  mov x23, x0
0xf1eb4  ldr x9, [x0]           ; clone vptr
0xf1eb8  ldp w1, w2, [x8, #8]
0xf1ebc  ldr x8, [x9, #0x70]
0xf1ec0  blr x8                 ; method on clone
0xf1ec4  ldr x8, [x23]
0xf1ec8  mov x0, x23
0xf1ecc  ldr w1, [x21]
0xf1ed0  ldr x8, [x8, #0x68]
0xf1ed4  blr x8
```

Critically, the original caller at **`0xf10c4`** constructs a native **LinearCamera** at its own stack address `sp+0x78` and passes that exact address as `x2`:

```asm
0xf1064  add x0, sp, #0x78
0xf1068  ldr w2, [x20, #0x1a8]
0xf106c  ldr s0, [x20, #0x1a0]
0xf1070  bl #0x331344         ; original LinearCamera constructor
...
0xf10b4  add x2, sp, #0x78    ; third argument to callee
0xf10c4  bl #0xf1d48
```

This is direct **caller-to-callee argument provenance**, not an ABI guess based on `w1`, an assumed receiver class, or the shared `+0x70` vtable offset. The checkpoint289 verifier asserts the important original bytes and that no intervening instruction in the callee overwrites `x22` before the clone call; C++ AArch64 preserves `x22` across normal calls.

## Independent original native vtable cross-check

Checkpoint286 actually constructed and cloned the native original LinearCamera and executed its actual loaded `+0x70` entry:

| Native object | vptr | clone +0x10 | +0x70 |
| --- | --- | --- | --- |
| LinearCamera | `0x40d540` | `0x3315f8` | **`0x3317bc` (dimension resize)** |
| BundleAdjustedEstimator | `0x3fdca0` | distinct method | **`0x11ef24` (graph component eligibility)** |

Thus on the **verified original direct caller's normal LinearCamera path**, `0xf1ebc` dispatches resize, not `0x11ef24`. This does not prove *all* potential callers of `0xf1d48`, alternate object subclasses, or every runtime dispatch. The actual full caller method and native camera clone are established separately; no whole-session execution is claimed.

All seven checkpoint284 **integer-looking** `+0x70` candidates have now been explained on independently verified normal paths:
- Checkpoint286–287 cameras: `0x11b950`, `0x11bed0`, `0x344ee4`, `0x3450a8`.
- Checkpoint288 multiband blender: `0x322280`, `0x323bf8`.
- **This checkpoint's direct LinearCamera route:** `0xf1ebc`.

This **does not** find or rule out the original production caller of estimator eligibility `0x11ef24`. The remaining 32 less-obvious vtable patterns and other libraries/call syntaxes require separate receiver-level tracing. It is not yet justified to wire the isolated Rust `native_largest_component_eligibility` into panorama filtering.

## Reproduction

```bash
# Archived checkpoint286/native vtable fixture join only
python3 research/photosphere/checkpoint289/verify_original_linear_camera_caller.py

# Fresh SHA256-pinned original ELF byte and R_AARCH64_RELATIVE verification
python3 -m pip install capstone pyelftools
python3 research/photosphere/checkpoint289/verify_original_linear_camera_caller.py \
  --original-so original.so --output checkpoint289-original-verified.json
```

Only **public `Persie0/Playground` Actions** are permitted for original binary validation. Use `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN` when checking out private research; never run private repository Actions.

Unresolved parity boundaries include real Android RNG, actual estimation-session eligibility invocation, camera calibration/correction, seam provenance and physical-device pixel output.
