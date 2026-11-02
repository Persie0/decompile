# Checkpoint 273 — original AddImage accepts pair and executes two directed owner-link calls

## Scope

The original GCam 8.8.225 ARM64 high-level matcher `0x120600` returned **W0=1** at AddImage callsite `0x11db8c` on the two-image native 25-match path ([checkpoint272 public run](https://github.com/Persie0/Playground/actions/runs/41453113690)). The original ELF [instruction disassembly](https://github.com/Persie0/Playground/actions/runs/41454130400) shows:

```text
0x11db8c tbz w0, #0, #0x11dbb8  // reject skips directed pair calls
0x11db90 ldr x8, [x20, #0x98]
0x11db94 ldr x28, [x8, x19, lsl #3]
0x11db98 ldr x29, [x8, x25, lsl #3]
0x11db9c mov x0, x28
0x11dba0 mov x1, x29
0x11dba4 bl #0x122dbc
0x11dba8 mov x0, x29
0x11dbac mov x1, x28
0x11dbb0 bl #0x122dbc
0x11dbb4 mov w28, #1
0x11dbb8 ldrb w8, [x20, #0x214]
```

This experiment continues the original ARM64 execution past high-level return to **both native directed calls to `0x122dbc`**, captures their actual original owner arguments, the 128-byte owner windows before and after and the resulting **native pair-success flag W28=1**. It stops at `0x11dbb8` before additional optional statistics or graph processing.

The two calls are plausibly reciprocal image-record connectivity updates, but their internal semantics are not assumed to be complete graph insertion merely from disassembly. Unchanged original native code must actually execute both calls and return for this checkpoint to pass.

The entire preceding 25 native match / 25 original projected ray / 550 native RANSAC trial / SVD-refit / high-level success path remains unchanged, with **test-controlled** `rand()=[0,24]` repeated 550 times. Bionic RNG state and device-level camera results are **not** reconstructed.

## Validation

Pinned original APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`, original ELF SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. Run **only** in public `Persie0/Playground` Actions with private research source checkout token `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`.

```sh
python3 research/photosphere/checkpoint273/native_original_bidirectional_pair_links.py > checkpoint273-original.log 2> checkpoint273-original.stderr
python3 research/photosphere/checkpoint273/validate_original_bidirectional_pair_links.py checkpoint273-original.log
```

No actual physical-device panorama, complete registration graph component, camera calibration, correction, seam provenance, or original Bionic RNG parity is inferred.

_Status: original ELF validation pending._
