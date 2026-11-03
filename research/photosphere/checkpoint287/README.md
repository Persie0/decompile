# Checkpoint 287 — original rosette camera-vector dispatch eliminates two more false graph-query candidates

## Verified original ELF evidence

[Public Playground GCam 8.8.225 ARM64 run #41572269337](https://github.com/Persie0/Playground/actions/runs/41572269337) **passed**, checking original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, original liblightcycle.so SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, and actual ELF `R_AARCH64_RELATIVE` records and instructions.

This narrows checkpoint284's seven integer-looking virtual `+0x70` candidates, without mistaking shared C++ method offsets for class identity.

## Concrete original StandardRosette owner

The original `StandardRosette` vtable pointer was independently recovered as **`0x40dc10`** in checkpoints180/187 and used by original native rosette camera append tests (checkpoint255). This checkpoint verifies the native *relocated* method targets:

| Vtable offset | Real original ARM64 method | Relationship |
| --- | --- | --- |
| `+0x48` | `0x344d54` | Contains candidate **`0x344ee4`** |
| `+0x50` | `0x344f18` | Contains candidate **`0x3450a8`** |
| `+0x60` | `0x3450dc` | Existing per-image camera clone/append method |

Both candidate-containing methods access `StandardRosette+0x28`, the previously established C++ camera-pointer vector. The original assembly loads a camera pointer by image index from that vector before making the virtual call.

**First method:**
```asm
0x344eb8  ldr x8, [x20, #0x28]       // rosette camera vector begin
0x344ec0  ldr x20, [x8, x23, lsl #3] // selected camera pointer
0x344ed4  ldr x8, [x20]             // selected camera vptr
0x344ed8  mov w1, w0                 // computed width
0x344edc  mov x0, x20                // selected camera receiver
0x344ee0  mov w2, w22                // computed height
0x344ee4  ldr x8, [x8, #0x70]       // camera virtual resize
0x344ee8  blr x8
```

**Second method:**
```asm
0x34507c  ldr x8, [x20, #0x28]
0x345084  ldr x20, [x8, x23, lsl #3]
0x345098  ldr x8, [x20]
0x34509c  mov w1, w0
0x3450a0  mov x0, x20
0x3450a4  mov w2, w22
0x3450a8  ldr x8, [x8, #0x70]
0x3450ac  blr x8
```

Both original rosette methods compute an aspect-preserving dimension using original floating-point math and feed **two integer dimensions** to the selected camera's `+0x70` method.

Checkpoint286 actually executed the original native `LinearCamera` constructor, clone and virtual `+0x70` on four controlled sizes, establishing **`LinearCamera vptr 0x40d540 → +0x70 0x3317bc`**, and contrasting it with **`BundleAdjustedEstimator vptr 0x3fdca0 → +0x70 0x11ef24`**.

**Therefore `0x344ee4` and `0x3450a8` are camera-resize calls, not estimator component eligibility, on the verified ordinary LinearCamera/StandardRosette path.** The actual complete rosette scaling methods were disassembled, not executed end-to-end in this checkpoint; the concrete camera vptr and dimension operation were independently exercised in checkpoint286. No claim is made for arbitrary imported camera subtypes that are not known to be original LinearCamera.

## Third candidate — do not over-classify

The original `0xf1ebc` also has a camera-shaped sequence: it obtains a clone through virtual `+0x10` at `0xf1ea8`, supplies width and height from a source descriptor with `ldp w1,w2,[x8,#8]`, calls the clone's `+0x70` at `0xf1ebc–0xf1ec0`, then calls its `+0x68` with an integer width at `0xf1ed0–0xf1ed4`.

This resembles original `LinearCamera` methods, whose `+0x70` changes both dimensions and `+0x68` normalizes width. **However this callsite's actual receiver vptr has not been proven**, so it remains a candidate, not a verified exclusion.

## Impact on the ongoing original eligibility caller search

From checkpoint284's seven integer-looking candidates:
- Normal-camera path **excluded with prior source-backed type lineage + current ELF/native method proof:** `0x11b950`, `0x11bed0` (checkpoint286), `0x344ee4`, `0x3450a8` (checkpoint287)
- **Still unresolved:** `0xf1ebc`, `0x322280`, `0x323bf8`, plus 30 other candidates with less obvious argument provenance

The original component eligibility caller may also be in another library or use a different indirect-call pattern. These static checks do not prove absence elsewhere.

The Rust helper `native_largest_component_eligibility` remains intentionally **unwired** to runtime image filtering. The original session caller, real Android RNG, camera calibration/correction, seam provenance and device panorama pixels remain unverified.

## Reproduction

The source-controlled scanner `disassemble_original_camera_shape_candidates.py` checks original C++ `.rela.dyn` rosette method entries, exact ARM64 camera-pointer vector accesses and vtable calls. It runs only in public `Persie0/Playground` Actions with SHA-pinned private decompile checkout and `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. No private Actions.
