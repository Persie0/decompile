#!/usr/bin/env python3
"""Execute the original ordinary pinhole flow intensity sampler 0xff7dc.

Only abstract camera focal/principal getters are controlled. The original code
executes coordinate conversion, strict bounds, pixel reads and all float math.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import struct
import sys

sys.path.insert(0, "/tmp/gcam207-python")
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import *
from native_flow_constraints_probe import ELF, SHA, STOP, STACK, DATA, f32, bits


def run(width, height, stride, pixels, coords):
    u = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    with ELF.open("rb") as stream:
        segments = [s for s in ELFFile(stream).iter_segments() if s["p_type"] == "PT_LOAD"]
        start = min(s["p_vaddr"] for s in segments) & ~4095
        end = (max(s["p_vaddr"] + s["p_memsz"] for s in segments) + 4095) & ~4095
        u.mem_map(start, end - start)
        for segment in segments:
            u.mem_write(segment["p_vaddr"], segment.data())
    for address, size in [(STOP, 4096), (STACK, 65536), (DATA, 0x20000)]:
        u.mem_map(address, size)
    solver, wrap, desc, image = [DATA + x for x in (0, 0x1000, 0x2000, 0x3000)]
    projection, points = DATA + 0x4000, DATA + 0x5000
    camera, table = DATA + 0x6000, DATA + 0x7000
    samples, sample_data = DATA + 0x8000, DATA + 0x9000
    validity, valid_data, count = DATA + 0xA000, DATA + 0xB000, DATA + 0xC000
    u.mem_write(wrap + 8, struct.pack("<Q", desc))
    header = bytearray(48)
    struct.pack_into("<QII", header, 0, image, width, height)
    struct.pack_into("<i", header, 20, stride)
    u.mem_write(desc, bytes(header))
    raw = bytearray([0xE7] * (stride * height))
    for y in range(height):
        raw[y * stride:y * stride + width] = bytes(pixels[y * width:(y + 1) * width])
    u.mem_write(image, bytes(raw))
    u.mem_write(points, struct.pack("<" + "f" * (2 * len(coords)), *(v for xy in coords for v in xy)))
    u.mem_write(projection, struct.pack("<QQQ", points, points + 8 * len(coords), points + 8 * len(coords)))
    for dto, backing in [(samples, sample_data), (validity, valid_data)]:
        u.mem_write(dto, struct.pack("<QQQ", backing, backing + 4 * len(coords), backing + 4 * len(coords)))
        u.mem_write(backing, bytes([0xA5]) * (4 * len(coords)))
    u.mem_write(camera, struct.pack("<Q", table))
    focal, principal = STOP + 0x100, STOP + 0x104
    u.mem_write(table + 0x28, struct.pack("<Q", focal))
    u.mem_write(table + 0x30, struct.pack("<Q", principal))

    def hook(machine, address, size, user):
        if address == STOP:
            machine.emu_stop()
        elif address in (focal, principal):
            value = 1.0 if address == focal else 0.0
            integer = struct.unpack("<I", struct.pack("<f", value))[0]
            machine.reg_write(UC_ARM64_REG_S0, integer)
            machine.reg_write(UC_ARM64_REG_S1, integer)
            machine.reg_write(UC_ARM64_REG_PC, machine.reg_read(UC_ARM64_REG_X30))

    u.hook_add(UC_HOOK_CODE, hook)
    for register, value in zip([UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2,
                                UC_ARM64_REG_X3, UC_ARM64_REG_X4, UC_ARM64_REG_X5,
                                UC_ARM64_REG_X6], [solver, wrap, projection, camera, samples, validity, count]):
        u.reg_write(register, value)
    u.reg_write(UC_ARM64_REG_SP, STACK + 0xF000)
    u.reg_write(UC_ARM64_REG_X30, STOP)
    try:
        u.emu_start(0xFF7DC, STOP + 4, count=100000)
    except Exception as error:
        raise RuntimeError(f"sampler fault PC={u.reg_read(UC_ARM64_REG_PC):#x}") from error
    assert u.reg_read(UC_ARM64_REG_PC) == STOP
    mask = list(struct.unpack("<" + "i" * len(coords), u.mem_read(valid_data, 4 * len(coords))))
    values = struct.unpack("<" + "f" * len(coords), u.mem_read(sample_data, 4 * len(coords)))
    assert int.from_bytes(u.mem_read(count, 4), "little") == sum(mask)
    cases = []
    for (x, y), valid, value in zip(coords, mask, values):
        x, y = f32(x), f32(y)
        expected_valid = 1.0 < x < width - 1 and 1.0 < y < height - 1
        assert bool(valid) == expected_valid, (x, y, valid)
        if expected_valid:
            ix, iy = int(x), int(y)
            dx, dy = f32(x - ix), f32(y - iy)
            ax, ay = f32(1.0 - dx), f32(1.0 - dy)
            p00, p10 = pixels[iy * width + ix:iy * width + ix + 2]
            p01, p11 = pixels[(iy + 1) * width + ix:(iy + 1) * width + ix + 2]
            expected = f32(f32(f32(ax * dy) * p01) + f32(f32(f32(dx * dy) * p11) +
                f32(f32(f32(ax * ay) * p00) + f32(f32(dx * ay) * p10))))
            assert bits(value) == bits(expected), (x, y, value, expected)
        cases.append({"pixel_f32_le": [bits(x), bits(y)], "valid": bool(valid),
                      "sample_f32_le": bits(value) if valid else None})
    return {"width": width, "height": height, "native_stride": stride, "pixels": pixels, "cases": cases}


def main():
    assert hashlib.sha256(ELF.read_bytes()).hexdigest() == SHA
    above_one = struct.unpack("<f", struct.pack("<I", 0x3F800001))[0]
    below_four = struct.unpack("<f", struct.pack("<I", 0x407FFFFF))[0]
    below_five = struct.unpack("<f", struct.pack("<I", 0x409FFFFF))[0]
    points = [[1.0, 2.0], [above_one, 2.0], [2.0, 1.0], [2.0, above_one],
              [4.0, 2.0], [below_four, 2.0], [2.25, 2.75], [3.5, 3.25],
              [5.0, 2.0], [below_five, 2.0], [2.0, 4.0], [2.0, below_four],
              [-0.5, 2.0], [0.0, 0.0], [float("nan"), 2.0], [float("inf"), 2.0],
              [2.0, float("-inf")]]
    plane = [(x * 37 + y * 59 + 13) % 256 for y in range(5) for x in range(6)]
    result = {"elf_sha256": SHA, "original_entry": "0xff7dc", "controlled_camera": "fx=fy=1,cx=cy=0,ordinary pinhole branch",
              "fixtures": [run(6, 5, 9, plane, points), run(6, 5, 6, plane, points)]}
    output = Path(__file__).with_name("native-flow-sampling.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"fixtures": len(result["fixtures"]), "coordinates": len(points) * len(result["fixtures"]), "output": str(output)}))


if __name__ == "__main__":
    main()
