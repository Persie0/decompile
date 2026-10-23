# Native GCam color scalar recovery

The original `research/native/liblightcycle.so` was restored and hash-verified as SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`. The Rust port is private to `native_color.rs`; its existing RGB8-to-Y/Cb/Cr plane conversion remains unchanged, and none of these scalar helpers are called by the production stitching builder.

`research/native_color_probe.py` maps the verified ELF into Unicorn and executes the original AArch64 instruction spans directly. It checks the ELF hash before execution, checks the inverse-RGB output SHA-256 and FNV-64 afterward, and compares all 131,072 inverse samples with the independently expressed fixed-point formula. It requires Python packages `pyelftools` and `unicorn`.

The scalar instruction ranges and recovered behavior are:

| Native address range | Native behavior | Rust helper |
| --- | --- | --- |
| `0x325f38..0x325f9c` | `weighted = a*0x7333 + b*0x0ccd`; signed rounded Q7 prediction; convert Q7 to byte; subtract from pixel; clamp to `[-127, 127]`; store low byte | `residual_byte` |
| `0x326abc..0x326ae8` | `weighted = b*0x7333 + a*0x0ccd + 0x4000`; logical W-register shift by 15; subtract from unsigned 16-bit destination; store low 16 bits | `blend_u16` |
| `0x326b48..0x326b70` | `(a+b+1)` in W register; logical shift by 1; subtract from unsigned destination; store low 16 bits | `half_blend_u16` |
| `0x329250..0x3292cc` | Inverse Y/Cb/Cr scalar loop; Q22 fixed point, arithmetic shifts, RGB byte output | `ycbcr_to_rgb8` |

The inverse corpus uses Cb as the outer loop and Cr as the inner loop, each in `0..=255`. For each pair it appends two pixels in order: `Y=(Cb+Cr)&255`, then `Y=255-Y`. Chroma is shared by those two adjacent luma pixels as the native loop's `x4 >> 1` indexing requires. Output bytes are RGB. This exact corpus has 131,072 pixels, SHA-256 `4bb01a923def3f2b5dc11b12dafabb34d79a6699380816dbd90cf8ea39c96ca6`, and FNV-64 `ceb0bf50aec6345e`. The scalar residual and 16-bit output vectors are in `native-color-vectors.json` and are also asserted by Rust unit tests.

Probe scope is deliberately limited to these native scalar spans and the stated packed inputs. It does not emulate descriptor validation, outer image row iteration, reverse strides, SIMD bulk paths, or the production stitch graph. The wrapper APIs and their validation are not changed by this port.
