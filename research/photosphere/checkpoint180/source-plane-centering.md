# Checkpoint 180: source-plane signed handoff and sentinel probes

## Finding

The byte-to-signed transition in the multiband accumulation path is a direct two's-complement reinterpretation, not a subtract-128 conversion. In `FUN_00423f2c` (VA `0x323f2c`), its level-zero byte path reaches `0x324620`: an active source byte is loaded with `ldrb` at `0x324640`, converted with `sxtb` at `0x324644`, contrast-scaled, added to the existing destination, clamped to `[-127,127]`, and stored back as a byte. If the destination byte is the level-zero sentinel `0x80`, the path first clears it to zero. A zero source byte is skipped. I found no `u8 - 128` operation between the converter/downsize source path and this byte-merge sequence.

The higher-level path at `0x324260` is signed 16-bit accumulation: `ldrsh` reads the source and destination, zero source samples are skipped, the sum is clamped to `[-32767,32767]`, then stored with `strh`. It does not special-case a destination value of `0x8000` as a sentinel; a nonzero source added to `-32768` is simply saturated to at least `-32767`.

`FUN_00422ffc` at `0x322ffc` supplies the descriptor initialization contract. It fills every level-zero byte plane with `0x80`; for pyramid levels 1 and above it fills 16-bit planes with `0x8000`. The fill respects the image row stride. The type/element-width branch is selected from the image descriptor, so the distinction is byte level zero versus signed-16 higher levels.

## Source path and center removal

The source converter `0x3a7d28` produces full-resolution byte Y/Cb/Cr planes. In its caller at `0x32114c`, Cb and Cr are separately resized into half-size byte images by `0x11fb6c`; when the source is larger than the destination, that enters the general resize implementation at `0x11fc18`. The path uses unsigned byte loads/stores (`ldrb`/`strb`) and floating interpolation; it does not subtract 128. The resized planes are subsequently inserted into per-channel source structures used by the renderer.

There is a clear `-128` operation in a separate channel-to-RGB output conversion at `0x329064`: it reads renderer channel descriptors at object offsets `+0x50`, `+0xd8`, and `+0x160`; channels at `+0xd8` and `+0x160` are sampled at half coordinates, then their loaded unsigned bytes are centered by `sub ..., #0x80` at `0x329270` and `0x329274` before the matrix arithmetic and packed-RGB stores. This proves where that YCbCr-to-RGB output path removes the chroma bias. It does not prove that this is the sole or first chroma-centering site in every renderer mode.

The native observations therefore leave an integration question: the 3a7d28 converter emits offset-binary Cb/Cr, the 11fc18 resize preserves unsigned byte values, and the 323f2c level-zero merge sign-extends its source bytes without an explicit subtract-128. A missing producer/descriptor edge or a distinct source representation may account for this. Do not silently add subtract-128 to the RGB converter or to the byte merge based only on these snippets; the full source-level handoff still needs a fixture tying converter outputs to the exact data pointer consumed at `0x324644`.

## Bounded native probes

`tools/photosphere/checkpoint180/centering_native_probe.py` verifies the pinned ELF SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1` and starts Unicorn at the native inner-loop sites. It uses a unit-gain setup for the byte contrast expression so that the native load, `sxtb`, sentinel logic, add, clamp, and store execute as-is while isolating byte interpretation. It also directly executes the signed-16 add/saturate sample body at `0x324260`.

Byte results with an active mask and sentinel destination `0x80` are:

| Source byte | `sxtb` value | Stored destination byte |
|---:|---:|---:|
| `0` | skipped | `0x00` (sentinel cleared before zero-source skip) |
| `1` | `1` | `0x01` |
| `127` | `127` | `0x7f` |
| `128` | `-128` | `0x81` (lower saturation to `-127`) |
| `129` | `-127` | `0x81` |
| `255` | `-1` | `0xff` |

An inactive mask preserves a preexisting destination of 77; a zero source with a non-sentinel destination also preserves 77. With destination 10 and source byte 129, the result is 139 (`10 + (-127)`, stored as signed byte). The higher-level native sample probe confirms: source 0 leaves `-32768` unchanged; source 1 with destination `-32768` yields `-32767`; source `0x1234` with destination `-32768` yields `-28108`; source `-32768` with destination 1000 yields `-31768`; source 32767 with destination 1000 saturates to 32767. The tool's output is reproducible with:

```sh
python3 tools/photosphere/checkpoint180/centering_native_probe.py
```

This is an inner-body differential with controlled registers, not an end-to-end constructor/caller emulation. It establishes the byte and signed-16 arithmetic contracts at the merge instructions, but cannot identify which upstream object owns the exact source plane without a complete renderer fixture.


## Superseding checkpoint181 evidence

[Checkpoint181](../../../docs/photosphere/google-camera-photosphere-checkpoint-181-final-native-joins-and-validation.md) corrects the chroma dispatcher branch:11fc18 is identity/upscale; actual chroma downsize enters39e91c with one channel and the proven gamma1.6/inverse0.625 LUTs. It also traces converter Y/resized Cb/resized Cr wrappers into3297ec and the shared3a4740 reduction stage. A146-case base-residual oracle now explains the signed byte consumed by the merge: raw byte minus a Q7 Gaussian predictor, clamped to±127; no guessed subtract128 is needed at that merge. Full higher-level/whole-builder geometry remains unverified. This new evidence supersedes the earlier unjoined producer/feature-only/downsize wording above where applicable.
