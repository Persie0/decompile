# NoMask provider and high-loop reachability review (checkpoint 189)

## Finding

The native evidence still does not resolve whether `NoMaskGenerator` mode can reach the high-child loop. The provider selector and loop-enable flag are read through separate formal inputs in different routines. Static evidence does not establish whether the inputs alias or share upstream data, and does not show that an upstream caller prevents both from being enabled.

Factory `0x31c618` reads its receiver's `+0x34` at `0x31c6c8` and selects provider mode 0/1/2. Mode 1 constructs `NoMaskGenerator` through `0x331d28`; its virtual slot `+0x20` is `0x332f64`, which returns null (`mov x0, xzr; ret`). In contrast, the high-loop wrapper `0x31d32c` receives a boolean in `w3`, masks it with `and w3, w3, #1` at `0x31d348`, and passes it to `0x31e8ac`. The renderer path feeding that flag loads byte `+0x28` from its input object at `0x31d740`.

If mode 1 and a true loop flag occur together, the high loop's provider `+0x20` call at `0x31ec54–0x31ec60` returns null and the next instructions dispatch through that pointer at `0x31ec64` on the loop path. The later `+0x28` provider callback at `0x31ecc4–0x31ecc8` is reached only after that null-sensitive path. This conditional hazard is statically supported; production reachability is not. No dynamic/runtime evidence tying mode 1 to the high-loop input was available, and camera-count progress does not provide evidence about this gate.

## Consequence

Treat NoMask/high-loop compatibility as unresolved. Do not claim that `+0x28` is a guard for provider mode `+0x34`, or that NoMask mode is unreachable. A decisive closure needs either a caller/config-construction dataflow linking both values or a bounded native execution probe that exercises the real factory and loop path with the same objects.

## Reproduction

Run `python3 research/photosphere/checkpoint189/native-high-loop-blender-probe.py`. It verifies the ELF SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`, the `+0x34` provider branch, the `+0x28` flag load and low-bit mask, the NoMask null return, and the loop's virtual dispatch sequence. It intentionally reports the cross-config reachability question as unresolved.
