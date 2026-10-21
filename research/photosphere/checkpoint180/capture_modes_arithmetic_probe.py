#!/usr/bin/env python3
"""Execute the isolated native count blocks for capture IDs 1 and 2.

Requires Python packages unicorn and capstone. Maps the verified ELF at its
raw ELF virtual addresses, then starts immediately before the native count
arithmetic (not the JNI/session factory). Outputs are bounded probes, not a
full camera/native-session emulation.
"""
from __future__ import annotations

import hashlib
import math
import struct
from pathlib import Path

from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM
from unicorn.arm64_const import (
    UC_ARM64_REG_S3,
    UC_ARM64_REG_S9,
    UC_ARM64_REG_S10,
    UC_ARM64_REG_S11,
    UC_ARM64_REG_W8,
    UC_ARM64_REG_W22,
    UC_ARM64_REG_X20,
)

ELF = next((p for p in Path(__file__).resolve().parents if (p / "research").is_dir() and (p / "tools").is_dir()), Path.cwd()) / "research/native/liblightcycle.so"
EXPECTED_SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TWO_PI_ADDR = 0x61B48  # ADRP 0x61000 + LDR offset 0xb48 in native blocks
CONFIG_ADDR = 0x700000


def f32(value: float) -> float:
    return struct.unpack("<f", struct.pack("<f", value))[0]


def bits32(value: float) -> int:
    return struct.unpack("<I", struct.pack("<f", value))[0]


def from_bits32(value: int) -> float:
    return struct.unpack("<f", struct.pack("<I", value))[0]


def emulator(blob: bytes) -> Uc:
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    uc.mem_map(0, 0x3FD000)
    uc.mem_write(0, blob[:0x3FD000])
    uc.mem_map(0x3FD000, 0x19000)
    uc.mem_write(0x3FD000, blob[0x3FD000:0x416000])
    uc.mem_map(CONFIG_ADDR, 0x1000)
    return uc


def set_s(uc: Uc, reg: int, value: float) -> None:
    uc.reg_write(reg, bits32(value))


def mode2_vertical_count(blob: bytes, fov_degrees: float, overlap: float = 0.65) -> tuple[int, float]:
    """Native ID2 -> config mode1 count block at raw 0x115aa4.

    s9 is the first effective FOV in radians. The actual mode builder uses
    float32 values, then converts the product to double for 2pi division.
    """
    uc = emulator(blob)
    uc.reg_write(UC_ARM64_REG_X20, CONFIG_ADDR)
    uc.mem_write(CONFIG_ADDR + 0x10, struct.pack("<f", f32(overlap)))
    set_s(uc, UC_ARM64_REG_S9, f32(math.radians(fov_degrees)))
    uc.emu_start(0x115AA4, 0x115ACC)  # through FCVTPS w8,d1
    count = uc.reg_read(UC_ARM64_REG_W8)
    # The native following instructions compute float32 angle_step = 2pi/count.
    return count, f32((2.0 * math.pi) / count)


def mode1_horizontal_count(
    blob: bytes,
    horizontal_fov_degrees: float,
    latitude_degrees: float = 0.0,
    overlap: float = 0.65,
) -> tuple[int, float]:
    """Native ID1 -> config mode0 ring count block at raw 0x1148a0.

    The block rounds the first 2pi/(HFOV*(1-overlap)) quotient upward,
    multiplies by cos(latitude), then applies FCVTPS (positive ceil) again.
    """
    uc = emulator(blob)
    set_s(uc, UC_ARM64_REG_S9, f32(math.radians(latitude_degrees)))
    set_s(uc, UC_ARM64_REG_S10, f32(overlap))
    set_s(uc, UC_ARM64_REG_S11, f32(math.radians(horizontal_fov_degrees)))
    set_s(uc, UC_ARM64_REG_S3, f32(math.cos(math.radians(latitude_degrees))))
    uc.emu_start(0x1148A0, 0x1148D0)  # through FCVTPS w22,d0
    count = uc.reg_read(UC_ARM64_REG_W22)
    return count, f32((2.0 * math.pi) / count)


def main() -> None:
    blob = ELF.read_bytes()
    digest = hashlib.sha256(blob).hexdigest()
    if digest != EXPECTED_SHA:
        raise SystemExit(f"ELF hash mismatch: {digest}")
    print(f"ELF sha256={digest}")
    print("ID2 vertical, upright (first effective FOV is VFOV), overlap=.65:")
    for degrees in (55.0, 60.0):
        count, step = mode2_vertical_count(blob, degrees)
        print(f"  VFOV={degrees:g}deg -> count={count}, angle_step={math.degrees(step):.9f}deg")
    print("ID1 horizontal, upright latitude=0, overlap=.65:")
    for degrees in (70.0, 80.0):
        count, step = mode1_horizontal_count(blob, degrees)
        print(f"  HFOV={degrees:g}deg -> count={count}, azimuth_step={math.degrees(step):.9f}deg")

    # Native float32 transition around ideal 19 targets. Adjacent lower FOV
    # crosses upward to 20; adjacent higher FOV stays at 19.
    boundary = f32(2.0 * math.pi / ((1.0 - f32(0.65)) * 19.0))
    print("ID2 boundary around ideal count=19 (adjacent float32 radian inputs):")
    for bits in (bits32(boundary) - 1, bits32(boundary), bits32(boundary) + 1):
        radians = from_bits32(bits)
        count, step = mode2_vertical_count(blob, math.degrees(radians))
        print(
            f"  radians_f32={radians:.10f} ({math.degrees(radians):.9f}deg)"
            f" -> count={count}, angle_step={math.degrees(step):.9f}deg"
        )


if __name__ == "__main__":
    main()
