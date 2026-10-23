"""Direct ARM64 differential for the horizontal half of raw 0x3a4740.

This probe starts at the native row-filter loop (raw ELF VA 0x3a4930), after
its wrapper has prepared descriptors, and stops before the vertical pass
(raw 0x3a4a98). It deliberately does not claim the whole renderer path.
"""
from __future__ import annotations

import hashlib
import random
import struct
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import UC_ARCH_ARM64, UC_HOOK_CODE, UC_MODE_ARM, Uc
from unicorn.arm64_const import (
    UC_ARM64_REG_X8,
    UC_ARM64_REG_SP,
    UC_ARM64_REG_X0,
    UC_ARM64_REG_X1,
    UC_ARM64_REG_X2,
    UC_ARM64_REG_X3,
    UC_ARM64_REG_X4,
    UC_ARM64_REG_X9,
    UC_ARM64_REG_X10,
    UC_ARM64_REG_X11,
    UC_ARM64_REG_X12,
    UC_ARM64_REG_X13,
    UC_ARM64_REG_X14,
    UC_ARM64_REG_X15,
    UC_ARM64_REG_X16,
    UC_ARM64_REG_X17,
    UC_ARM64_REG_X19,
    UC_ARM64_REG_X22,
    UC_ARM64_REG_X23,
    UC_ARM64_REG_X25,
    UC_ARM64_REG_X26,
    UC_ARM64_REG_X27,
    UC_ARM64_REG_X30,
)

ELF = next((p for p in Path(__file__).resolve().parents if (p / "research").is_dir() and (p / "tools").is_dir()), Path.cwd()) / "research/native/liblightcycle.so"
EXPECTED_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
SOURCE = 0x500000
DEST = 0x510000
STACK = 0x708000
ENTRY = 0x3A4930
STOP = 0x3A4A98
SENTINEL = 0x700000
TEMP_DESC = 0x520000
OUTPUT_DESC = 0x520100


def native_row_filter(samples: list[int]) -> list[int]:
    """Independent scalar reconstruction of the 0x3a4930 instruction sequence."""
    n = len(samples)
    if n < 3:
        raise ValueError("native downsample wrapper bypasses this kernel below width 3")
    out = [0] * (n // 2 + 1)

    def q(taps: tuple[int, ...], values: tuple[int, ...]) -> int:
        return (sum(a * b for a, b in zip(taps, values)) + 8) // 16

    out[0] = q((11, 4, 1), tuple(samples[:3]))
    m = n // 2
    for k in range(1, m):
        center = 2 * k
        if n % 2 == 0 and k == m - 1:
            # Even source widths reserve two right-edge phases.
            out[k] = q((1, 4, 11), tuple(samples[center - 2 : center + 1]))
        else:
            out[k] = q((1, 4, 6, 4, 1), tuple(samples[center - 2 : center + 3]))
    if n % 2:
        out[m] = q((1, 4, 11), tuple(samples[n - 3 : n]))
    else:
        # The two even-width rightmost outputs absorb missing taps at the
        # edge: [1,4,6,5] then [1,15], preserving a unit-sum kernel.
        out[m - 1] = q((1, 4, 6, 5), tuple(samples[n - 4 : n]))
        out[m] = q((1, 15), tuple(samples[n - 2 : n]))
    return out


def native_rows(rows: list[list[int]], source_stride: int, dest_stride: int) -> list[bytes]:
    n = len(rows[0])
    out_width = n // 2 + 1
    with ELF.open("rb") as f:
        elf = ELFFile(f)
        load = next(s for s in elf.iter_segments() if s["p_type"] == "PT_LOAD" and s["p_vaddr"] == 0)
        code = load.data()
    u = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    u.mem_map(0x300000, 0x100000)
    u.mem_write(0x300000, code[0x300000:0x400000])
    u.mem_map(SOURCE, 0x10000)
    u.mem_map(DEST, 0x10000)
    u.mem_map(0x700000, 0x10000)
    u.mem_write(SOURCE, b"".join(struct.pack("<" + "h" * n, *row) + b"\x91\x91" * ((source_stride - 2 * n) // 2) for row in rows))
    dest_size = dest_stride * len(rows)
    u.mem_write(DEST, b"\x5a\xa5" * (dest_size // 2))
    regs = {
        UC_ARM64_REG_X0: DEST + 4,
        UC_ARM64_REG_X1: max(0, (n - 7) // 2 + 1),
        UC_ARM64_REG_X2: SOURCE + 12,
        UC_ARM64_REG_X3: 11,
        UC_ARM64_REG_X4: 6,
        UC_ARM64_REG_X9: 0,
        UC_ARM64_REG_X10: n - 1,
        UC_ARM64_REG_X11: n - 4,
        UC_ARM64_REG_X12: out_width - 2,
        UC_ARM64_REG_X13: SOURCE,
        UC_ARM64_REG_X14: out_width - 1,
        UC_ARM64_REG_X15: DEST,
        UC_ARM64_REG_X16: source_stride,
        UC_ARM64_REG_X17: dest_stride,
        UC_ARM64_REG_X22: out_width,
        UC_ARM64_REG_X23: len(rows),
        UC_ARM64_REG_X25: 1,
        UC_ARM64_REG_X26: n,
        UC_ARM64_REG_X27: n & 1,
        UC_ARM64_REG_X30: SENTINEL,
        UC_ARM64_REG_SP: STACK,
    }
    for reg, value in regs.items():
        u.reg_write(reg, value)
    u.hook_add(UC_HOOK_CODE, lambda uc, address, _size, _user: uc.emu_stop() if address == STOP else None)
    u.emu_start(ENTRY, STOP, count=10000)
    actual = []
    for y in range(len(rows)):
        actual.append(bytes(u.mem_read(DEST + y * dest_stride, dest_stride)))
    return actual


def native_vertical_edges(rows: list[list[int]], source_stride: int, dest_stride: int) -> list[bytes]:
    """Execute the top/bottom edge loop in the second pass of raw 0x3a4740."""
    height, width = len(rows), len(rows[0])
    out_height = height // 2 + 1
    with ELF.open("rb") as f:
        elf = ELFFile(f)
        load = next(s for s in elf.iter_segments() if s["p_type"] == "PT_LOAD" and s["p_vaddr"] == 0)
        code = load.data()
    u = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    u.mem_map(0x300000, 0x100000)
    u.mem_write(0x300000, code[0x300000:0x400000])
    for addr in (SOURCE, DEST, TEMP_DESC, 0x700000):
        u.mem_map(addr, 0x10000)
    src = b"".join(
        struct.pack("<" + "h" * width, *row) + b"\x91\x91" * ((source_stride - 2 * width) // 2)
        for row in rows
    )
    u.mem_write(SOURCE, src)
    u.mem_write(DEST, b"\x5a\xa5" * (dest_stride * out_height // 2))
    # Image descriptors are {data*, width, height, pixel_size, row_stride}.
    u.mem_write(TEMP_DESC, struct.pack("<Qiiii", SOURCE, width, height, 1, source_stride))
    u.mem_write(OUTPUT_DESC, struct.pack("<Qiiii", DEST, width, out_height, 1, dest_stride))
    for reg, value in {
        UC_ARM64_REG_X0: height,
        UC_ARM64_REG_X8: out_height,
        UC_ARM64_REG_X14: OUTPUT_DESC,
        UC_ARM64_REG_X19: TEMP_DESC,
        UC_ARM64_REG_X22: width,
        UC_ARM64_REG_X30: SENTINEL,
        UC_ARM64_REG_SP: STACK,
    }.items():
        u.reg_write(reg, value)
    stop = 0x3A4C74
    u.hook_add(UC_HOOK_CODE, lambda uc, address, _size, _user: uc.emu_stop() if address == stop else None)
    u.emu_start(0x3A4BC8, stop, count=10000)
    return [bytes(u.mem_read(DEST + y * dest_stride, dest_stride)) for y in range(out_height)]


def main() -> None:
    digest = hashlib.sha256(ELF.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(f"wrong fixture SHA-256: {digest}")
    rng = random.Random(180)
    cases = 0
    for width in range(3, 15):
        for row_count in (1, 3):
            row_stride = 2 * width + 6
            out_width = width // 2 + 1
            out_stride = 2 * out_width + 4
            rows = [[rng.randint(-32768, 32767) for _ in range(width)] for _ in range(row_count)]
            if width >= 4:
                rows[0][0:4] = [-32768, -32767, 32766, 32767]
            actual = native_rows(rows, row_stride, out_stride)
            for y, row in enumerate(rows):
                expected = native_row_filter(row)
                got = list(struct.unpack("<" + "h" * out_width, actual[y][: 2 * out_width]))
                if got != expected:
                    raise AssertionError((width, row_count, y, row, got, expected))
                if actual[y][2 * out_width :] != b"\x5a\xa5" * ((out_stride - 2 * out_width) // 2):
                    raise AssertionError(("padding overwritten", width, row_count, y))
                cases += 1
    print(f"raw 0x3a4930 horizontal pyramid filter: {cases} exact row comparisons passed; fixture sha256={digest}")
    edge_cases = 0
    for height in range(3, 10):
        for width in (1, 2, 4, 9):
            src_stride = 2 * width + 6
            dst_stride = 2 * width + 4
            rows = [[rng.randint(-32768, 32767) for _ in range(width)] for _ in range(height)]
            rows[0][0] = -32768
            rows[-1][-1] = 32767
            actual = native_vertical_edges(rows, src_stride, dst_stride)
            got_top = list(struct.unpack("<" + "h" * width, actual[0][: 2 * width]))
            got_bottom = list(struct.unpack("<" + "h" * width, actual[-1][: 2 * width]))
            # The vertical edge calls use the same normalized edge phases as the
            # horizontal kernel: top [11,4,1], bottom [1,4,11].
            top = [(11 * rows[0][x] + 4 * rows[1][x] + rows[2][x] + 8) // 16 for x in range(width)]
            bottom = [(rows[-3][x] + 4 * rows[-2][x] + 11 * rows[-1][x] + 8) // 16 for x in range(width)]
            if got_top != top or got_bottom != bottom:
                raise AssertionError(("vertical boundary", width, height, got_top, top, got_bottom, bottom))
            if actual[0][2 * width :] != b"\x5a\xa5" * ((dst_stride - 2 * width) // 2):
                raise AssertionError(("vertical top padding overwritten", width, height))
            if actual[-1][2 * width :] != b"\x5a\xa5" * ((dst_stride - 2 * width) // 2):
                raise AssertionError(("vertical bottom padding overwritten", width, height))
            edge_cases += 1
    print(f"raw 0x3a4bc8 vertical top/bottom phases: {edge_cases} exact edge-pair comparisons passed")
    print("oracle: each pass rounds independently with floor((weighted_sum + 8)/16); horizontal output width=floor(n/2)+1; odd right edge=[1,4,11], even right edge=[1,4,6,5] then [1,15]")


if __name__ == "__main__":
    main()
