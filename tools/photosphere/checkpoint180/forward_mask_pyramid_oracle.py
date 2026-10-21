"""Direct ARM64 differential for FixedPointPyramidSection mask level sampling.

The probe starts at the level-copy loop in raw FUN_0042d224 (0x32d2bc), after
its vector allocation and image descriptors are prepared. It hooks only native
memset (zero fill), preserving the function's sampling instructions.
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
EXPECTED_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
SRC, DST = 0x500000, 0x510000
SRC_OBJ, SRC_DESC = 0x520000, 0x520100
DST_OBJ, DST_DESC = 0x520200, 0x520300
META = 0x520400
STACK, SENTINEL = 0x700000, 0x700000
ENTRY, STOP, MEMSET = 0x32D2BC, 0x32D370, 0x3FBBA0


def native_level(
    source: list[list[int]],
    output_width: int,
    output_height: int,
    level: int,
    base_x: int,
    base_y: int,
    anchor_x: int,
    anchor_y: int,
    source_stride: int,
    output_stride: int,
) -> list[bytes]:
    height, width = len(source), len(source[0])
    with ELF.open("rb") as f:
        elf = ELFFile(f)
        load = next(s for s in elf.iter_segments() if s["p_type"] == "PT_LOAD" and s["p_vaddr"] == 0)
        code = load.data()
    u = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    u.mem_map(0x300000, 0x100000)
    u.mem_write(0x300000, code[0x300000:0x400000])
    for address in (SRC, DST, 0x520000, STACK):
        u.mem_map(address, 0x10000)
    source_bytes = b"".join(bytes(row) + b"\xa7" * (source_stride - width) for row in source)
    u.mem_write(SRC, source_bytes)
    u.mem_write(DST, b"\x5a" * (output_stride * output_height))
    # Image descriptors are {data*, width, height, pixel_size, row_stride}.
    u.mem_write(SRC_DESC, struct.pack("<Qiiii", SRC, width, height, 1, source_stride))
    u.mem_write(SRC_OBJ + 8, struct.pack("<Q", SRC_DESC))
    u.mem_write(DST_DESC, struct.pack("<Qiiii", DST, output_width, output_height, 1, output_stride))
    u.mem_write(DST_OBJ + 8, struct.pack("<Q", DST_DESC))
    # this+0x40 has the crop origin, followed by 8-byte {x,y} level anchors.
    u.mem_write(META, struct.pack("<ii", base_x, base_y))
    for i in range(level + 1):
        x, y = (base_x, base_y) if i == 0 else (anchor_x, anchor_y)
        u.mem_write(META + 8 * i, struct.pack("<ii", x, y))
    u.mem_write(STACK + 8, struct.pack("<Q", SRC_OBJ))
    for reg, value in {
        UC_ARM64_REG_X8: DST,
        UC_ARM64_REG_X9: DST_DESC,
        UC_ARM64_REG_X19: META + level * 8 + 4,
        UC_ARM64_REG_X20: level,
        UC_ARM64_REG_X21: output_width,
        UC_ARM64_REG_X22: DST_OBJ + 8,
        UC_ARM64_REG_X23: output_height,
        UC_ARM64_REG_X24: output_width,
        UC_ARM64_REG_X25: 0,
        UC_ARM64_REG_X26: META,
        UC_ARM64_REG_X27: width,
        UC_ARM64_REG_X28: height,
        UC_ARM64_REG_X29: META + level * 8,
        UC_ARM64_REG_SP: STACK,
        UC_ARM64_REG_X30: SENTINEL,
    }.items():
        u.reg_write(reg, value)

    def hook(uc: Uc, address: int, _size: int, _user: object) -> None:
        if address == MEMSET:
            # Native memset(dst=x0, value=x1, size=x2); the loop requests zero.
            dst, value, size = (uc.reg_read(r) for r in (UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2))
            if value != 0:
                raise AssertionError(f"unexpected memset value {value}")
            uc.mem_write(dst, b"\0" * size)
            uc.reg_write(UC_ARM64_REG_PC, uc.reg_read(UC_ARM64_REG_X30))
        elif address == STOP:
            uc.emu_stop()

    u.hook_add(UC_HOOK_CODE, hook)
    u.emu_start(ENTRY, STOP, count=10000)
    return [bytes(u.mem_read(DST + y * output_stride, output_stride)) for y in range(output_height)]


def reference_level(
    source: list[list[int]], width: int, height: int, level: int,
    base_x: int, base_y: int, anchor_x: int, anchor_y: int,
) -> list[list[int]]:
    step = 1 << level
    return [
        [
            source_yx(source, (anchor_y + y) * step - base_y, (anchor_x + x) * step - base_x)
            for x in range(width)
        ]
        for y in range(height)
    ]


def source_yx(source: list[list[int]], y: int, x: int) -> int:
    if y < 0 or y >= len(source) or x < 0 or x >= len(source[0]):
        return 0
    return source[y][x]


def main() -> None:
    digest = hashlib.sha256(ELF.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(f"wrong fixture SHA-256: {digest}")
    rng = random.Random(180)
    cases = 0
    for level in range(4):
        for width, height in ((3, 3), (5, 4), (8, 7)):
            out_width, out_height = 5, 4
            source_stride = width + 3
            output_stride = out_width + 2
            source = [[rng.randrange(256) for _ in range(width)] for _ in range(height)]
            source[0][0] = 255
            source[-1][-1] = 1
            base_x, base_y = rng.randrange(3), rng.randrange(3)
            anchor_x, anchor_y = (base_x, base_y) if level == 0 else (rng.randrange(4), rng.randrange(4))
            expected = reference_level(source, out_width, out_height, level, base_x, base_y, anchor_x, anchor_y)
            actual_bytes = native_level(
                source, out_width, out_height, level, base_x, base_y, anchor_x, anchor_y,
                source_stride, output_stride,
            )
            for y, row in enumerate(expected):
                got = list(actual_bytes[y][:out_width])
                if got != row:
                    raise AssertionError((level, width, height, y, got, row))
                if actual_bytes[y][out_width:] != b"\x5a" * (output_stride - out_width):
                    raise AssertionError(("destination padding overwritten", level, width, height, y))
                cases += 1
    print(f"raw 0x32d2bc mask-pyramid sampling: {cases} exact row comparisons passed; fixture sha256={digest}")
    print("oracle: out[y,x] = source[((anchor_y+y)<<level)-base_y, ((anchor_x+x)<<level)-base_x] when in bounds, else 0; copied mask bytes are unchanged")


if __name__ == "__main__":
    main()
