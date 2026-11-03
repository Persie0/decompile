# Checkpoint 281 — original estimator C++ vtable and indirect-call search

## Verified original ARM64 result

[Public Playground GCam 8.8.225 pinned original ELF run #41561490457](https://github.com/Persie0/Playground/actions/runs/41561490457) **passed**. APK SHA256 `9ca2264cbf5680c8b5b740e53849c1586c53436a7e860616584c0349dba37c47` and `liblightcycle.so` SHA256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` were verified.

The original estimator constructor itself sets the concrete C++ object vptr:

```asm
0x11c8d0  adrp x8, #0x3fd000
0x11c8d4  add  x8, x8, #0xca0
0x11c8e0  str  x8, [x0]
```

Therefore the original estimator's **object vptr is `0x3fdca0`**, not the checkpoint279 raw-file `.rela.dyn` offset `0x62a8`. The true `R_AARCH64_RELATIVE` relocations uncovered in checkpoint280 populate exact native virtual-method slots in `.data.rel.ro`.

## Original 15-entry estimator virtual-method table

| Index | Vptr offset | Original ARM64 function |
| ---: | --- | --- |
| 0 | `+0x00` | `0x11d2d0` |
| 1 | `+0x08` | `0x11d530` |
| 2 | `+0x10` | `0x11d548` |
| 3 | `+0x18` | `0x11d550` |
| 4 | `+0x20` | `0x11d558` |
| 5 | `+0x28` | `0x11d570` |
| 6 | **`+0x30`** | **`0x11e3e4` — removal/cache invalidation** |
| 7 | `+0x38` | `0x11e86c` |
| 8 | `+0x40` | `0x11e87c` |
| 9 | `+0x48` | `0x11ec84` |
| 10 | `+0x50` | `0x11eef4` |
| 11 | `+0x58` | `0x11eef4` |
| 12 | `+0x60` | `0x11eefc` |
| 13 | `+0x68` | `0x11ef04` |
| 14 | **`+0x70`** | **`0x11ef24` — largest-component eligibility** |

This is the original constructor-assigned object table, not a guess based on a relocation word. The exact original relocated slot values are captured in `native-original-estimator-vtable-compact.json` and the pinned public workflow artifact.

Immediately following the 15 method slots, at `0x3fdd18`, the observed relocation layout changes to RTTI/type-related entries for other tables. Do not treat the subsequent addresses as further methods of this exact vptr without separately proving their class layout.

## Scope of indirect-call search

The original executable segments were scanned for `ldr/ldur xN,[xM,#0x30/#0x70]` followed within nine instructions by `blr xN`. **Zero matches** were found under this narrow condition. This is **not proof the virtual methods are unused**. Calls through another register, `br` tail calls, combined `ldp`, other native libraries, loaded vtable pointers, indirect JNI or other call syntax would evade that scanner. Moreover, it is not evidence that GCam filters images at registration time.

## Next work

Resolve the actual indirect caller or JNI entrypoint and its session stage. A useful smaller first step is to call the original `0x11ef24` **through the actual relocated vptr `+0x70`** using the controlled native graph fixtures from checkpoint278. This would verify ABI dispatch consistency without pretending a real AddImage caller was observed.

The Rust helper `native_largest_component_eligibility` remains deliberately isolated and should not be wired into pose optimization or panorama output merely because the original function exists.

## Limits

Original Android Bionic random state, real device calibration/correction, seam provenance, final stitched pixel parity and the session-stage component-query caller remain unverified. Only public `Persie0/Playground` Actions were used; no private repository Actions.
