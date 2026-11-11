# Photo Sphere checkpoint429 — exact original SessionImpl finalizer receiver

## Verified source evidence

Two public Playground source checks were used:

1. [Source-only checkpoint428 context #43049328579](https://github.com/Persie0/Playground/actions/runs/43049328579) read the pinned original ELF scan artifact. It verified that original `0x11b7b4` loads `X0`'s vtable, `0x11b7b8` loads its `+0x40` method, and `0x11b7bc` branches through `X8`.
2. [Original pinned ELF checkpoint429 scan #43049513027](https://github.com/Persie0/Playground/actions/runs/43049513027) passed original Google Camera 8.8.225 ARM64 binary SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` and original full APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47`. The pinned `scan_original_final_flush_receiver.py` disassembled **115 unchanged source ARM64 instructions** of SessionImpl final/flush `0x11b5f4..0x11b7c0`, proving where `X0` is loaded before the indirect call.

Exact original instruction sequence:

| Original PC | Original ARM64 instruction | Evidence |
| --- | --- | --- |
| `0x11b614` | `mov x21, x0` | Save current SessionImpl receiver |
| `0x11b788` | `ldr x0, [x21, #0x48]` | Load actual SessionImpl-owned estimator pointer |
| `0x11b7b4` | `ldr x8, [x0]` | Read that estimator's native vptr |
| `0x11b7b8` | `ldr x8, [x8, #0x40]` | Load its finalization virtual function |
| `0x11b7bc` | `blr x8` | Call original estimator finalization |

The original instruction context contains **no X0 writer between `0x11b788` and `0x11b7bc`**. The original estimator constructor/vtable evidence from checkpoint354 resolves vptr `0x3fdca0`; original `R_AARCH64_RELATIVE` relocation `[0x3fdca0+0x40] → 0x11e87c`. Source checkpoint428 verified that finalizer's `0x11eaf4 BL 0x122fcc`, wrapper `0x123020 BLR X8` and adjuster relocation `[0x3fdf88+0x18] → 0x1287c0` are original target code. Thus the static full native session-flush path to the concrete `BundleAdjusterGlobalFocalLength` is now joined by the actual receiver's original load chain, not merely an offset coincidence.

## What is and is not established

Verified: source static X21 receiver provenance, estimator pointer load at SessionImpl +0x48, virtual +0x40 callsite, native relocated finalizer, downstream wrapper and global-focal adjuster target. Checkpoint425–427 separately verified that incremental fourth AddImage returns with accepted 0↔3 and 2↔3 edges, without executing Ceres there.

Not verified: actual original execution of SessionImpl final/flush entry-to-return, graph filtering and component choice in that production path, original numerical Ceres iterations, global focal/rosette writeback results on a real image set, Android PRNG, same-exposure device capture or pixel-level panorama parity. The native source scan is STATIC and intentionally does not alter or execute the proprietary native code.

All Actions were run exclusively in **public** `Persie0/Playground`; private research checkout is SHA-pinned and read-only with `secrets.PRIVATE_REPO_TOKEN || secrets.GH_TOKEN || secrets.GH_RELEASE_TOKEN`. The original APK/ELF are removed before artifact upload; only source-only numerical instruction context is retained.

## Next bounded research target

Source-trace the actual `0x11e87c` finalizer's graph preparation (including native `0x3172a4`), original `0x11ccfc` helper, and its original `0x122fcc` solver dispatch against the accepted four-image pair records. Stop before real Ceres if the required original camera/provider state is unavailable; do not fake a successful optimization or alter production Rust global poses without source-backed numerical evidence.
