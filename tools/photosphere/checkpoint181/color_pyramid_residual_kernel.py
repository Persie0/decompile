"""Guarded direct Unicorn oracle for the level-zero residual loop in 0x325e50.

Starts at the scalar interior body after wrapper/descriptor validation. It
tests the exact native signed-16 predictor -> signed-byte residual arithmetic.
"""
from __future__ import annotations

import hashlib
import random
import struct
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import UC_ARCH_ARM64, UC_HOOK_CODE, UC_MODE_ARM, Uc
from unicorn.arm64_const import *

ELF = next((p for p in Path(__file__).resolve().parents if (p / "research").is_dir() and (p / "tools").is_dir()), Path.cwd()) / "research/native/liblightcycle.so"
SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY, STOP = 0x325F38, 0x325F9C
COARSE, DEST = 0x500000, 0x510000
DESC, WRAP, STACK = 0x520000, 0x520100, 0x600000


def ref(a: int, b: int, pixel: int) -> int:
    q15 = a * 0x7333 + b * 0x0CCD
    predicted_q7 = (2 * q15 + (8 << 12)) >> 16
    predicted_byte = (predicted_q7 + 127) >> 7
    return max(-127, min(127, pixel - predicted_byte)) & 0xFF


def main() -> None:
    digest = hashlib.sha256(ELF.read_bytes()).hexdigest()
    if digest != SHA256:
        raise SystemExit(f"wrong fixture SHA-256: {digest}")
    with ELF.open("rb") as f:
        elf = ELFFile(f)
        seg = next(s for s in elf.iter_segments() if s["p_type"] == "PT_LOAD" and s["p_vaddr"] == 0)
        code = seg.data()
    vectors = [
        (0, 0, 0),
        (0, 0, 255),
        (128 * 128, 128 * 128, 128),
        (127 * 128, 129 * 128, 200),
        (-127 * 128, 127 * 128, 1),
        (32767, -32768, 150),
    ]
    rng = random.Random(0x181c0de)
    discriminating = []
    for _ in range(20000):
        a, b = rng.randint(0, 32640), rng.randint(0, 32640)
        pixel = max(0, min(255, (((2 * (a * 0x7333 + b * 0x0ccd) + 0x8000) >> 16) + 127) >> 7))
        wrong = max(-127, min(127, pixel - (((2 * (a * 0x7333 + b * 0x0ccd) + 0x4000) >> 16) + 127) // 128)) & 0xff
        if ref(a, b, pixel) != wrong:
            discriminating.append((a, b, pixel))
            if len(discriminating) == 12:
                break
    assert len(discriminating) == 12, "must exercise the rejected rounding bias"
    vectors += discriminating
    vectors += [(rng.randint(-32768, 32767), rng.randint(-32768, 32767), rng.randrange(256)) for _ in range(128)]
    for a, b, pixel in vectors:
        u = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        u.mem_map(0x300000, 0x100000)
        u.mem_write(0x300000, code[0x300000:0x400000])
        for addr in (COARSE, DEST, 0x520000, 0x600000):
            u.mem_map(addr, 0x10000)
        # 1x2 signed-16 predictor plane; row stride is measured in elements.
        u.mem_write(COARSE, struct.pack("<hh", a, b))
        u.mem_write(DEST, bytes([pixel]))
        u.mem_write(DESC, struct.pack("<Qiiii", COARSE, 1, 2, 2, 1))
        u.mem_write(STACK + 0x158, struct.pack("<Q", DESC))
        # The destination byte plane wrapper is x20 -> descriptor at +8.
        u.mem_write(WRAP + 8, struct.pack("<Q", DESC + 0x40))
        u.mem_write(DESC + 0x40, struct.pack("<Qiiii", DEST, 1, 1, 1, 1))
        u.reg_write(UC_ARM64_REG_X8, 0)
        u.reg_write(UC_ARM64_REG_X9, 0x7333)
        u.reg_write(UC_ARM64_REG_X10, 0x0CCD)
        u.reg_write(UC_ARM64_REG_X11, 127)
        u.reg_write(UC_ARM64_REG_X12, (-127) & 0xFFFFFFFF)
        u.reg_write(UC_ARM64_REG_X19, 1)
        u.reg_write(UC_ARM64_REG_X20, WRAP)
        u.reg_write(UC_ARM64_REG_SP, STACK)
        u.reg_write(UC_ARM64_REG_PC, ENTRY)
        u.hook_add(UC_HOOK_CODE, lambda uc, addr, size, _: uc.emu_stop() if addr == STOP else None)
        u.emu_start(ENTRY, STOP, count=100)
        got = u.mem_read(DEST, 1)[0]
        expected = ref(a, b, pixel)
        if got != expected:
            raise AssertionError((a, b, pixel, got, expected))
    print(f"0x325e50 level-zero residual scalar loop: {len(vectors)} exact signed-byte cases passed; sha256={digest}")
    print("reference: clamp[-127,127](pixel - (((2*(a*0x7333+b*0x0ccd)+0x8000)>>16)+127 >>7)); a,b are Q7-scale i16 predictor rows")


if __name__ == "__main__":
    main()
