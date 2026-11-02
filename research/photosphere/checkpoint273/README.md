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

## Validated original ARM64 result

[Public Playground pinned ELF original run #41454632340](https://github.com/Persie0/Playground/actions/runs/41454632340) **passed** both original AddImage input cases, 25-match high-level success, all 550 genuine ARM64 RANSAC trials, full-inlier refit and **both reciprocal original owner-link calls**.

Actual original callback execution:

- High-level matcher W0 **1**, original `0x11db8c` TBZ takes accepted fallthrough
- First directed `BL 0x122dbc` at **`0x11dba4`** with arguments (owner A, owner B)
- Second directed `BL 0x122dbc` at **`0x11dbb0`** with reversed (owner B, owner A)
- Original `0x11dbb4` sets **W28=1**; probe stops at `0x11dbb8`
- Each original owner had an all-zero 24-byte pointer triple at offset `+0x10` before; after the two native calls each had a **nonempty begin/end/capacity pointer triple spanning 8 bytes**, with begin=end-8 and end=capacity. The two owner records' inspected 128-byte windows **both changed**.

These changes strongly support native reciprocal single-element neighbor collections. **This checkpoint did not read the 8-byte neighbor elements themselves** and does not yet establish which IDs or pointers those elements encode. The compact evidence `native-original-directed-pair-link-compact.json` records the exact original on-run pointer triples and provenance. Heap addresses are test-harness-specific, **not portable constants**.

Future checkpoint274 should dereference both original eight-byte neighbor elements and verify whether they encode the opposite image's owner pointer or another stable identifier, before mapping native graph connectivity against the Rust edge representation.

**Limits:** native executed only through accepted-pair flag at `0x11dbb8`, not remaining AddImage/registration optimization, camera calibration, seams, Bionic actual random state or device panorama pixels.
