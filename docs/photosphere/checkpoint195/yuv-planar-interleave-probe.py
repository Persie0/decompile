#!/usr/bin/env python3
"""Execute the pinned native three-plane crop/interleave kernel in Unicorn."""
from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import UC_ARCH_ARM64, UC_HOOK_CODE, UC_MODE_ARM, Uc
from unicorn.arm64_const import *

ROOT = Path(__file__).resolve().parents[2]
ELF = ROOT / "native" / "liblightcycle.so"
SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY, STOP = 0x321718, 0x700000
CODE_BASE, DATA_BASE, STACK_BASE = 0x300000, 0x500000, 0x600000


def native_code() -> tuple[bytes, str]:
    raw = ELF.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != SHA256:
        raise SystemExit(f"wrong native ELF hash: {digest}")
    with ELF.open("rb") as f:
        elf = ELFFile(f)
        segment = next(
            s for s in elf.iter_segments()
            if s["p_type"] == "PT_LOAD" and s["p_vaddr"] == 0
        )
        segment_data = segment.data()
    code = segment_data[CODE_BASE:CODE_BASE + 0x100000]
    if len(code) > 0x100000:
        raise SystemExit("unexpected code segment length")
    # The mapped instruction range extends slightly past the file-backed RX
    # segment. Keep the Unicorn mapping page-sized and zero-fill that tail.
    code = code.ljust(0x100000, b"\0")
    return code, digest


CASES = [
    {"name": "offset_crop_5x4", "width": 5, "height": 4, "strides": [7, 8, 9], "region": [1, 1, 3, 2], "dst_stride": 11},
    {"name": "full_3x2", "width": 3, "height": 2, "strides": [5, 6, 7], "region": [0, 0, 2, 1], "dst_stride": 12},
    {"name": "single_pixel", "width": 4, "height": 3, "strides": [6, 7, 8], "region": [2, 1, 2, 1], "dst_stride": 5},
    {"name": "odd_region_7x5", "width": 7, "height": 5, "strides": [8, 10, 11], "region": [1, 0, 5, 4], "dst_stride": 17},
    {"name": "empty_width", "width": 4, "height": 3, "strides": [5, 6, 7], "region": [3, 0, 2, 2], "dst_stride": 7},
    {"name": "empty_height", "width": 4, "height": 3, "strides": [5, 6, 7], "region": [1, 3, 2, 2], "dst_stride": 9},
]


def plane_bytes(channel: int, width: int, height: int, stride: int) -> bytes:
    result = bytearray([0xE0 + channel] * (stride * height))
    for y in range(height):
        for x in range(width):
            result[y * stride + x] = (channel * 53 + y * 17 + x * 7 + 1) & 0xFF
    return bytes(result)


def reference(case: dict, sources: list[bytes], output: bytes,
              out_height: int, out_stride: int) -> bytes:
    left, top, right, bottom = case["region"]
    expected = bytearray(output)
    for y in range(top, bottom + 1):
        for x in range(left, right + 1):
            dst = (y - top) * out_stride + (x - left) * 3
            for channel in range(3):
                expected[dst + channel] = sources[channel][y * case["strides"][channel] + x]
    return bytes(expected)


def run_case(code: bytes, case: dict) -> dict:
    width, height = case["width"], case["height"]
    left, top, right, bottom = case["region"]
    crop_width, crop_height = max(0, right - left + 1), max(0, bottom - top + 1)
    out_stride = case["dst_stride"]
    out_height = crop_height
    output_size = out_stride * out_height + 7
    canary = bytes([0xA5]) * output_size
    sources = [
        plane_bytes(c, width, height, case["strides"][c]) for c in range(3)
    ]

    mu = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    mu.mem_map(CODE_BASE, 0x100000)
    mu.mem_write(CODE_BASE, code)
    mu.mem_map(DATA_BASE, 0x20000)
    mu.mem_map(STACK_BASE, 0x10000)
    mu.mem_map(STOP, 0x1000)

    source_addresses = [DATA_BASE + i * 0x1000 for i in range(3)]
    output_address = DATA_BASE + 0x3000
    for address, data in zip(source_addresses, sources):
        mu.mem_write(address, data)
    mu.mem_write(output_address, canary)

    object_addresses = [DATA_BASE + 0x10000 + i * 0x20 for i in range(4)]
    descriptor_addresses = [DATA_BASE + 0x11000 + i * 0x100 for i in range(4)]
    for i in range(3):
        descriptor = struct.pack(
            "<Qiiii", source_addresses[i], width, height, 1, case["strides"][i]
        )
        mu.mem_write(descriptor_addresses[i], descriptor)
        mu.mem_write(object_addresses[i] + 8, struct.pack("<Q", descriptor_addresses[i]))
    destination_descriptor = struct.pack(
        "<Qiiii", output_address, crop_width, crop_height, 3, out_stride
    )
    mu.mem_write(descriptor_addresses[3], destination_descriptor)
    mu.mem_write(object_addresses[3] + 8, struct.pack("<Q", descriptor_addresses[3]))

    region_address = DATA_BASE + 0x12000
    mu.mem_write(region_address, struct.pack("<iiii", left, top, right, bottom))
    pcs = []
    mu.hook_add(UC_HOOK_CODE, lambda uc, address, size, user: pcs.append(address))
    for register, value in (
        (UC_ARM64_REG_X0, DATA_BASE + 0x13000),
        (UC_ARM64_REG_X1, object_addresses[0]),
        (UC_ARM64_REG_X2, object_addresses[1]),
        (UC_ARM64_REG_X3, object_addresses[2]),
        (UC_ARM64_REG_X4, region_address),
        (UC_ARM64_REG_X5, object_addresses[3]),
        (UC_ARM64_REG_SP, STACK_BASE + 0x10000),
        (UC_ARM64_REG_X30, STOP),
    ):
        mu.reg_write(register, value)
    mu.emu_start(ENTRY, STOP, count=10000)

    actual = bytes(mu.mem_read(output_address, output_size))
    expected = reference(case, sources, canary, out_height, out_stride)
    assert actual == expected, (
        f"{case['name']}: native output mismatch\n"
        f"actual={actual.hex()}\nexpected={expected.hex()}"
    )
    assert mu.reg_read(UC_ARM64_REG_PC) == STOP, f"{case['name']}: did not return"
    assert all(ENTRY <= pc < 0x321828 for pc in pcs), f"{case['name']}: unexpected control flow"
    return {
        **case,
        "output_width": crop_width,
        "output_height": crop_height,
        "destination_length": output_size,
        "destination_hex": actual.hex(),
        "reference_match": True,
        "return_pc": hex(mu.reg_read(UC_ARM64_REG_PC)),
        "instructions_executed": len(pcs),
    }


def main() -> None:
    code, digest = native_code()
    results = [run_case(code, case) for case in CASES]
    output = {
        "native_elf_sha256": digest,
        "entry": hex(ENTRY),
        "case_count": len(results),
        "all_returned_and_matched": all(item["reference_match"] for item in results),
        "semantics": "copy the inclusive-coordinate region from three equal-sized byte planes into interleaved triplets in argument order; destination row stride is honored and row padding remains unchanged",
        "cases": results,
    }
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
