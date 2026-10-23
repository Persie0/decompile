"""Guarded Unicorn probe of a mask-stage zero-propagation helper.

The mask coefficient routine at 0x32a6a4 calls 0x32b114 while preparing
masked coefficient levels. This bounded probe executes that helper as-is;
it is not a color-pyramid or whole-mask-builder emulation.
"""
from __future__ import annotations

import hashlib
import struct
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import UC_ARCH_ARM64, UC_MODE_ARM, Uc
from unicorn.arm64_const import *

ELF = next((p for p in Path(__file__).resolve().parents if (p / "research").is_dir() and (p / "tools").is_dir()), Path.cwd()) / "research/native/liblightcycle.so"
SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY, STOP = 0x32B114, 0x700000
SRC, DST = 0x500000, 0x510000
SRC_OBJ, SRC_DESC, DST_OBJ, DST_DESC = 0x520000, 0x520100, 0x520200, 0x520300
STACK = 0x610000


def run() -> None:
    digest = hashlib.sha256(ELF.read_bytes()).hexdigest()
    if digest != SHA256:
        raise SystemExit(f"wrong native fixture SHA-256: {digest}")
    with ELF.open("rb") as f:
        elf = ELFFile(f)
        segment = next(s for s in elf.iter_segments() if s["p_type"] == "PT_LOAD" and s["p_vaddr"] == 0)
        code = segment.data()

    width, height = 9, 2
    stride = 12
    source = bytes((1, 0, 2, 3, 0, 4, 5, 6, 0, 0xA7, 0xA7, 0xA7,
                    0, 7, 8, 0, 9, 10, 0, 11, 12, 0xA7, 0xA7, 0xA7))
    # Values are deliberately distinct at zero/nonzero source positions.
    initial = [0x1111 + i for i in range(stride * height)]
    dest = b"".join(struct.pack("<H", x) for x in initial)

    u = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    u.mem_map(0x300000, 0x100000)
    u.mem_write(0x300000, code[0x300000:0x400000])
    for addr in (SRC, DST, 0x520000, 0x600000):
        u.mem_map(addr, 0x10000)
    u.mem_write(SRC, source)
    u.mem_write(DST, dest)
    # image wrapper +8 -> descriptor; descriptor {data,width,height,pixel_size,stride}
    u.mem_write(SRC_DESC, struct.pack("<Qiiii", SRC, width, height, 1, stride))
    u.mem_write(SRC_OBJ + 8, struct.pack("<Q", SRC_DESC))
    u.mem_write(DST_DESC, struct.pack("<Qiiii", DST, width, height, 2, stride * 2))
    u.mem_write(DST_OBJ + 8, struct.pack("<Q", DST_DESC))
    for reg, value in ((UC_ARM64_REG_X0, SRC_OBJ), (UC_ARM64_REG_X1, DST_OBJ),
                       (UC_ARM64_REG_SP, STACK), (UC_ARM64_REG_X30, STOP)):
        u.reg_write(reg, value)
    u.emu_start(ENTRY, STOP, count=10000)
    result = [struct.unpack("<" + "H" * stride, u.mem_read(DST + y * stride * 2, stride * 2))
              for y in range(height)]
    expected = [tuple(0 if source[y * stride + x] == 0 else initial[y * stride + x]
                      for x in range(stride)) for y in range(height)]
    if result != expected:
        raise AssertionError((result, expected))
    print(f"0x32b114 exact zero-propagation probe passed: {width}x{height}, padded rows; sha256={digest}")
    print("Mask contract: mask byte == 0 clears corresponding signed-16 destination; nonzero mask leaves it unchanged.")


if __name__ == "__main__":
    run()
