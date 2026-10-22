# Post-merge normalization and final-byte conversion (checkpoint 192)

## Result

The configured `YUVMonolithicMultibandBlender` vtable places `0x32169c` at slot `+0x58`. This helper finalizes three component states at receiver offsets `+0x50`, `+0xd8`, and `+0x160`. For each component it selects the alternate collapse entry `0x32cb18` only when the component byte at `+0x0a` is set and the call's low-bit mode argument is set; otherwise it selects `0x32b348`. Both collapse entries converge on `0x32b438`, which expands the residual pyramid and writes final byte output. This is a separate method from the per-source high-loop `Blend` entry and the source-boundary/image merge methods, not a per-source weighting or progress operation. A concrete `0x321c80` caller invokes slot `+0x58` and passes a low bit queried from an output-policy object; however, the outer caller that orders `0x321c80` after the high source loop is not reconstructed. See [caller join](normalization-caller-join.md).

The common byte-plane conversion reads signed i16 samples from two pyramid locations, mixes them with Q15 constants `0x7333` and `0x0ccd` (sum `0x8000`), rounds/narrows using 32-bit ARM arithmetic, adds the signed i8 base sample, and clamps the result to `[0,255]` before storing one byte. In formula form, using explicit 32-bit wrapping at each `w` operation:

```text
s       = wrap_i32(a * 0x7333 + b * 0x0ccd)
q       = asr_i32(wrap_i32(wrap_i32(s << 1) + 0x8000), 16)
delta   = asr_i32(wrap_i32(q + 127), 7)
out_u8  = clamp(base_i8 + delta, 0, 255)
```

`a`, `b`, and `base_i8` here name the exact signed values loaded by the loop; mapping the two i16 addresses to a higher-level pyramid semantic requires the descriptor/stride context. The static instruction sequence confirms signed loads, the constants, the two shifts and biases, signed base addition, upper/lower saturation, and `strb`. There is also a separate two-sample branch which averages two signed i16 values before the same byte addition/clamp. It is guarded by both source/destination image descriptor format fields equal to 2; this does not establish which production plane allocation takes that branch.

The native code finalizes three components independently. This helper contains no RGB↔YUV matrix; the existing renderer pipeline's preceding RGB-to-Y/Cb/Cr conversion and the final output consumer define the broader color contract. I cannot safely equate these three internal component offsets with the upstream Y/Cb/Cr buffers from static disassembly alone. No final whole-panorama color conversion or full `Blend` + merge + finalize call was executed in this checkpoint.

## Native numerical evidence and limits

The pinned-ELF collapse corpus from checkpoint 189 executes the original `0x32b348` and `0x32cb18` paths, including the final `0x32b438` byte reconstruction, on builder-owned synthetic single-channel pyramids. The 5×4, two-level normal and alternate cases both return at the harness sentinel, each hit the native final reconstruction once, produce 20 bytes, and agree exactly (SHA-256 `c0ee3489dad324a552b6912c9c077721386dfb37b120e51dcaa844f97c213b0a`). The 9×7, three-level cases likewise each hit reconstruction once, produce 63 bytes, and agree exactly (SHA-256 `08749c5ec4b95a797742520102a84bbde30cc4eaacd77b6705c61a656fe1c6c4`). At 17×16 / four levels, the native alternate edge path changes 127 of 272 output bytes relative to normal, consistent with edge processing propagating through later upsample-adds. These are original-native numerical outputs for the collapse/final-byte conversion; they are not end-to-end multiband blender outputs and do not validate multi-source accumulator behavior.

The separate source-boundary checkpoint identifies the incoming signed-i16 merge as saturating additive accumulation. Together, that evidence supports the port boundary: first finish all native source contributions in the accumulator's signed domain, then collapse/normalize each plane once into its output byte owner. Do not normalize each source contribution independently. The full production merge-to-three-plane output remains unproven numerically.

## Safe isolated Rust-port recommendation

Implement finalization behind a private per-plane function accepting an immutable signed-i16 pyramid and signed-byte base view plus an explicit output byte view. Preserve checked geometry/stride validation outside the arithmetic loop; implement the native `i32` wrapping and arithmetic shifts explicitly; add the signed base value; clamp once to `[0,255]`. Keep the alternate edge-collapse mode as an explicit input flag and keep the three internal component views separate. Join it to the currently recovered signed-i16 additive boundary merge only after a separate integration fixture establishes how the real Y, Cb, and Cr allocations map to these three offsets. Existing collapse corpus fixtures are suitable regression evidence for the isolated conversion; they cannot stand in for that integration test.

## Evidence and reproduction

`normalization-assertions.py` verifies the pinned ELF SHA-256, the multiband vtable `+0x58` relocation to `0x32169c`, all three component offsets and dispatch branches, convergence from both collapse entries to `0x32b438`, and the common conversion instructions/constants. Run it with Python, Capstone, and pyelftools installed:

```sh
python3 decompile189/research/photosphere/checkpoint192/normalization/normalization-assertions.py
```

The original native numerical fixture and full collapse notes remain in `checkpoint189/native-collapse-cases.json` and `checkpoint189/native-collapse.md`. This report does not duplicate those full images.
