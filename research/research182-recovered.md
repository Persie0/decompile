# 182 native-color recovery note

The workspace reset removed the prior 182 working tree and its executable probe artifacts. The fresh 183 recovery therefore treats the prior turn's color facts as leads, not as fresh verification. The ELF was restored from its chunked fixture and rechecked against SHA-256 `878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1`; fresh Unicorn execution and the reusable probe are recorded in `183/native-color-port.md` and `native_color_probe.py`.

The earlier transcript reported inverse-RGB output SHA-256 `b5539ff1f844a202b18ea1683fe49470b3f2d2398f1c1db3a16f559e9277e586` and FNV-64 `d7b9d7c34d0670af` for 131,072 pixels. It did not preserve the exact pixel/input packing and order. That checksum pair is not reproduced by the newly defined and fully documented Cb-major, Cr-minor corpus, so it remains an unreproduced transcript claim rather than a verified fixture. The fresh corpus hash is stored and guarded in `research/native_color_probe.py` and asserted from Rust through the FNV-64 golden.

The earlier RGB8-to-Y/Cb/Cr conversion in restored `native_color.rs` was preserved. The new inverse conversion and the residual/full-width/half-width subtractors remain private module helpers and have no production-builder call sites.
