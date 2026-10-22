# High-loop processor resolves to blender dispatch (checkpoint 189)

## Result

The high loop in `0x31e8ac` is a real mask-aware blend path for the multiband factory case. The stitcher stores its processor at state `+0x10`; the factory gives that field a `YUVMonolithicMultibandBlender` when configured with at least one blend level. The class RTTI and relocations identify its virtual `+0x18` and `+0x20` entries as `0x31fdcc` and `0x320058`. The matching native assertion strings are `Init() must be called before WillItBlend().` and `Init() must be called before Blend().`

For each indexed source whose RLE mask is non-empty, the loop calls the blender's `+0x18` predicate first. A false result advances the high-child callback without fetching mask data or calling `Blend`. A true result proceeds to the per-index image lookup, the mask provider's `+0x28` callback, and then the blender's `+0x20` entry. Thus the loop includes an actual blend operation, while the progress callback still counts vector positions and can advance for `WillItBlend` skips. The denominator remains a camera-entry count; it is not a calibrated stage weight or a guarantee of one blend per camera.

The factory has separate config fields for mask-provider mode (`+0x34`) and blend-level selection (`+0x30`). Config `+0x34` selects `GlobalVoronoiMaskGenerator` (0), `NoMaskGenerator` (1), or `FullProjectionMaskGenerator` (2). Config `+0x30 >= 1` selects the multiband blender; `< 1` selects `NonBlendingBlender`. The high-loop flag is taken from a different input-config byte at `+0x28` and masked to bit zero before reaching `0x31e8ac`. The available static data does not join that flag to provider mode 1.

## Evidence

- Factory `0x31c618` branches on config `+0x34` for provider construction. In a separate branch, it reads config `+0x30`; values at least one call `0x31f140`, otherwise `0x31f118`.
- `0x31f140` initializes the multiband processor and finally writes vptr `0x40cff8`. The vtable RTTI record resolves to `N9cityblock8portable12_GLOBAL__N_129YUVMonolithicMultibandBlenderE`; its `+0x18` and `+0x20` relocations resolve to `0x31fdcc` and `0x320058`.
- The alternative constructor `0x31f118` writes vptr `0x40cf80`, whose RTTI name is `N9cityblock8portable12_GLOBAL__N_118NonBlendingBlenderE`. This is a distinct processor choice, not evidence that the mask provider changes.
- Stitcher constructor `0x31cc5c` stores the processor at state `+0x10`, the mapper at `+0x18`, and the mask provider at `+8`.
- In `0x31e8ac`, `0x31ec74–0x31ec84` dispatches state `+0x10` slot `+0x18`; on true, `0x31ecc4–0x31ecc8` calls provider slot `+0x28`, then `0x31ece8–0x31ecec` dispatches state `+0x10` slot `+0x20`. In the multiband case, that last target is `0x320058`.
- `0x31fdcc` references the exact `WillItBlend` initialization assertion; `0x320058` references the exact `Blend` initialization assertion. The latter body performs the image-region/multilevel processing after the checks.
- For the two mask-producing providers, `+0x28` resolves to `0x33262c` (GlobalVoronoi) and `0x334f20` (FullProjection). Those paths decode/crop the indexed RLE mask data consumed by the blender.

## Limits and negative evidence

`NoMaskGenerator::+0x20` returns null, and the high loop dereferences that result to call the returned image's `+0x40` predicate. The wrapper only gates the loop on the low bit of its input config byte `+0x28`; this checkpoint does not prove that the flag is tied to factory provider mode `+0x34 == 1`. NoMask high-loop reachability therefore remains open.

This closes the processor identity and confirms the blend operation for the configured multiband path. It does not establish that every indexed source blends, that the child progress value measures completed blends, or that native progress bounds should be applied as host UI weights. Empty masks, `WillItBlend` false, image-fetch failure and other skip paths retain the outcomes recorded in checkpoints 186–187.

## Reproduction

Run `python3 research/photosphere/checkpoint189/native-high-loop-blender-probe.py`. It verifies the pinned ELF hash, constructor branches, class RTTI/vtables, exact virtual call sites, and the two method assertion strings. It requires `capstone` and `pyelftools`; the current probe environment has Capstone 5.0.9 and pyelftools 0.33.
