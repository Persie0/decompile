"""Differentially run the verified ARM64 edge kernel in Unicorn.

This is a research-only executable contract probe. It loads the exact audited
ELF PT_LOAD bytes at a synthetic base, calls ELF VA 0x32cc34 with a native
image descriptor, and compares all logical and padded row samples with the
independent scalar reference. It does not copy or patch native code.
"""

from __future__ import annotations

import hashlib
import os
import random
import struct
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM
from unicorn.arm64_const import UC_ARM64_REG_PC, UC_ARM64_REG_SP
from unicorn.arm64_const import UC_ARM64_REG_X0, UC_ARM64_REG_X1
from unicorn.arm64_const import UC_ARM64_REG_X2, UC_ARM64_REG_X3
from unicorn.arm64_const import UC_ARM64_REG_X30

from scalar_reference import alternate_collapse_edge_correction, edge_pass


ELF_PATH = Path(os.environ.get("LIGHTCYCLE_ELF", str(Path(__file__).parents[1] / "native" / "liblightcycle.so")))
ELF_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
EDGE_ELF_VA = 0x32CC34
LOAD_BASE = 0x10000000
LOAD_SIZE = 0x00500000
DESC_ADDR = 0x60000000
IMAGE_ADDR = DESC_ADDR + 0x100
PIXEL_ADDR = DESC_ADDR + 0x1000
STACK_BASE = 0x70000000
STACK_SIZE = 0x100000
RETURN_SENTINEL = 0x80000000


def _put_u64(uc: Uc, address: int, value: int) -> None:
    uc.mem_write(address, struct.pack("<Q", value))


def _native_pass(rows: list[list[int]], width: int, stride: int) -> list[list[int]]:
    height = len(rows)
    if height and any(len(row) != width for row in rows):
        raise ValueError("rows must contain exactly width logical samples")
    if stride < width:
        raise ValueError("stride must be at least the logical width")

    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    uc.mem_map(LOAD_BASE, LOAD_SIZE)
    uc.mem_map(DESC_ADDR, 0x4000)
    uc.mem_map(STACK_BASE, STACK_SIZE)

    with ELF_PATH.open("rb") as stream:
        elf = ELFFile(stream)
        for segment in elf.iter_segments():
            if segment["p_type"] == "PT_LOAD" and segment["p_filesz"]:
                uc.mem_write(
                    LOAD_BASE + segment["p_vaddr"], segment.data()
                )

    # Native wrapper +8 -> image descriptor. Descriptor offsets are the
    # fields read by this method: data@0, width@8, height@0xc, stride@0x14.
    _put_u64(uc, DESC_ADDR + 8, IMAGE_ADDR)
    _put_u64(uc, IMAGE_ADDR, PIXEL_ADDR)
    uc.mem_write(IMAGE_ADDR + 8, struct.pack("<I", width))
    uc.mem_write(IMAGE_ADDR + 0xC, struct.pack("<I", height))
    uc.mem_write(IMAGE_ADDR + 0x14, struct.pack("<I", stride * 2))

    raw = bytearray(height * stride * 2)
    for y, row in enumerate(rows):
        for x, value in enumerate(row):
            struct.pack_into("<h", raw, (y * stride + x) * 2, value)
        # Distinct padding sentinel makes accidental stride/width confusion
        # visible and is included in the post-call comparison.
        for x in range(width, stride):
            struct.pack_into("<h", raw, (y * stride + x) * 2, -12345)
    if raw:
        uc.mem_write(PIXEL_ADDR, bytes(raw))

    uc.reg_write(UC_ARM64_REG_X0, 0)
    uc.reg_write(UC_ARM64_REG_X1, 0)
    uc.reg_write(UC_ARM64_REG_X2, DESC_ADDR)
    uc.reg_write(UC_ARM64_REG_X3, 0)
    uc.reg_write(UC_ARM64_REG_SP, STACK_BASE + STACK_SIZE - 0x10)
    uc.reg_write(UC_ARM64_REG_X30, RETURN_SENTINEL)
    start = LOAD_BASE + EDGE_ELF_VA
    uc.reg_write(UC_ARM64_REG_PC, start)
    uc.emu_start(start, RETURN_SENTINEL, timeout=1_000_000, count=100_000)

    out = uc.mem_read(PIXEL_ADDR, len(raw)) if raw else b""
    return [
        [struct.unpack_from("<h", out, (y * stride + x) * 2)[0]
         for x in range(stride)]
        for y in range(height)
    ]


def _scalar_pass_with_padding(
    rows: list[list[int]], width: int, stride: int
) -> list[list[int]]:
    logical = [row[:] for row in rows]
    edge_pass(logical)
    return [row + [-12345] * (stride - width) for row in logical]


def main() -> None:
    digest = hashlib.sha256(ELF_PATH.read_bytes()).hexdigest()
    if digest != ELF_SHA256:
        raise SystemExit(f"ELF SHA-256 mismatch: {digest}")

    rng = random.Random(0x42CC34)
    cases = 0
    for width in range(0, 13):
        for height in range(0, 5):
            for pad in (0, 1, 3):
                stride = width + pad
                rows = [
                    [rng.choice([-32768, -32767, -1, 0, 1, 32766, 32767])
                     if x % 5 == 0 else rng.randint(-32768, 32767)
                     for x in range(width)]
                    for _ in range(height)
                ]
                native = _native_pass(rows, width, stride)
                expected = _scalar_pass_with_padding(rows, width, stride)
                if native != expected:
                    raise AssertionError(
                        f"single pass mismatch width={width} height={height} "
                        f"stride={stride}: native={native} scalar={expected}"
                    )
                cases += 1

                native_second = _native_pass(
                    [row[:width] for row in native], width, stride
                )
                scalar_twice = _scalar_pass_with_padding(
                    [row[:width] for row in expected], width, stride
                )
                if native_second != scalar_twice:
                    raise AssertionError(
                        f"double pass mismatch width={width} height={height} "
                        f"stride={stride}: native={native_second} "
                        f"scalar={scalar_twice}"
                    )
                cases += 1

    # Keep one human-readable known vector in addition to randomized rows.
    base = [[0, 30, 60, 90, 120, 150]]
    scalar_expected = [row[:] for row in base]
    alternate_collapse_edge_correction(scalar_expected)
    native_once = _native_pass(base, 6, 8)
    native_twice = _native_pass([native_once[0][:6]], 6, 8)
    if native_twice[0][:6] != scalar_expected[0]:
        raise AssertionError(f"fixed vector mismatch: {native_twice} {scalar_expected}")
    cases += 1
    print(f"native edge kernel matches scalar contract for {cases} checks; sha256={digest}")


if __name__ == "__main__":
    main()
