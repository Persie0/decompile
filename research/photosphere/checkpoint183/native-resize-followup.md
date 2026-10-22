# Native Q30 resize follow-up (checkpoint183)

This checkpoint rebuilds a small part of the earlier resize evidence by executing the restored original ELF. The ELF at `research/native/liblightcycle.so` has SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. The rerunnable probe is `native-resize-followup.py`; its JSON output is `native-resize-followup.json`. The script refuses a different ELF, checks the two expected relative relocations for the gamma lookup tables, and guards all three output hashes below.

## Executed native code and boundary

The probe calls the original state initializer at `0x39e5c8`, then calls the original per-input-row routine at `0x39e718` once for each source row. It also now calls wrapper `0x39e91c` directly for the RGB3 fixture and checks that its output matches this direct initializer/core path. The initializer takes eight register arguments in `x0` through `x7`; channel count is argument nine in its own 8-byte stack slot at `[sp]`. The wrapper has ten arguments: its ninth argument (destination stride) is at entry `[sp]`, and its tenth argument (channel count) is at `[sp+8]`. The wrapper prologue loads these at its new `[sp+0x40]` and `[sp+0x48]`, respectively, then places the channel count in the initializer's first stack slot. The row routine receives state in `x0`, source-row pointer in `x1`, and returns through `x30`.

The native function body and both LUTs execute from the ELF. The initializer disassembly shows state word 10 (offset `0x28`) is computed as signed division of `(destination_width × destination_height) << 30` by `(source_width × source_height)`. For positive supported dimensions this is the integer Q30 destination-area/source-area normalization scale; the row core reads it at offset `0x28` while converting accumulated samples. The 9×3→8×2 value is `0x25ed097b`. The x/y increments are stored at offsets `0x20` and `0x24` as `0x40000000 / destination_width` and `/ destination_height`. The probe resolves the GOT entries at `0x4148f0` and `0x4148f8` to the ELF's relative addends `0x8ef74` and `0x8eb74`. It intercepts only allocator boundaries `0x3f1a90` (`malloc`), `0x3f1aa0` (`free`) and `0x3fbba0` (`memset`), with a small deterministic allocator and byte-fill implementation. In these runs, initialization called `malloc` once and `memset` once; it did not call `free` before the row work finished.

An initial wrapper attempt did not produce a valid run because the two stacked 32-bit values were packed four bytes apart. AAPCS64 assigns each stack argument its own 8-byte slot, so the channel count belongs at entry `[sp+8]`, not `[sp+4]`. After correcting the call frame, wrapper `0x39e91c` produced the same 48 RGB output bytes as the direct initializer and row-core path; the probe now guards this equality and records the wrapper state and intercept counts in the JSON fixture.

## Byte fixtures

All output bytes are row-major. The equal-size case has one byte per pixel, source and destination strides 2, and confirms that equal dimensions still pass through the native gamma-aware path:

| Case | Input order | Native output | Output SHA-256 |
|---|---|---|---|
| Gray 2×2 → 2×2 | `01 02 03 04` | `00 03 03 05` | `1e1c7d274fb94108402560406a5afa7920be805253ba84796715494306b1d1bb` |
| Gray 9×3 → 8×2 | `source[i]=(i×17+3) mod 256`, row-major, one byte per pixel; strides 9→8 | `50 5e 6d 7e 8f 6b 5d 6e 61 72 84 97 a9 8c 84 94` | `29d18b9cd76bce38cfabe0b9c96f878dcc93c9e8e1501d966151010b681aa46c` |
| RGB 9×3 → 8×2 | `source[i]=(i×17+3) mod 256`, row-major interleaved R,G,B; strides 27→24 | `62 6e 7b 37 46 56 6c 7c 8d a3 b4 c5 92 a0 ae 42 4e 5d 50 60 70 86 96 a7 aa bb cc a9 96 a4 a6 3a 49 5e 6f 7f 96 a6 b7 a2 b1 c1 c0 50 5d 5a 51 62` | `127afe0475ff470f1389e2efecd27cd4dbf969ef4d31a080df45aad4b4835b8d` |

The complete input and output hex strings, all 20 initialized state words, intercepted call counts, and dimensions are recorded in the JSON fixture. For the 9×3→8×2 inputs the initializer state has Q30 x/y increments `0x08000000` and `0x20000000` and destination-area/source-area normalization scale `0x25ed097b`.

The RGB3 output exactly equals three independent executions of the same native core with each interleaved input plane extracted, channel count set to one, and the three outputs re-interleaved. The direct-core output, wrapper output, and joined planes all hash to `127afe0475ff470f1389e2efecd27cd4dbf969ef4d31a080df45aad4b4835b8d`. This verifies channel separation and the wrapper call for this case; it does not establish equivalence for all dimensions or layouts.

## Limits and prior evidence

These are fresh executions against the restored binary, with the input order now explicit. The broader earlier `0x39e91c` corpus summary (216 cases, 2036 active bytes) and its 3-channel corpus (40 cases, 828 bytes) were only retained in the conversation record; their raw vectors were lost during workspace reset. The current probe does not recreate those corpus totals and does not validate source/destination padding, non-contiguous strides, all Q30 edge phases, or allocation failure. It also does not port or wire the native implementation into the production builder. Treat this as verified coverage of the listed native runs, not a full 1:1 resize port.

Run with the workspace Python environment:

```sh
python3 research/photosphere/checkpoint183/native-resize-followup.py
```
