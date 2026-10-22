#!/usr/bin/env python3
"""Bounded Unicorn probe for the 329d24 base-plane copy in liblightcycle.

The harness supplies the image constructor result at the 0xf0b28 call. It does
not emulate or publish constructor code. The copy loop at 0x329d64..0x329eb8
executes from the hash-pinned ELF unchanged.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_PROT_ALL
from unicorn.arm64_const import *


ROOT = Path(__file__).resolve().parents[3]
ELF = ROOT / "research/native/liblightcycle.so"
EXPECTED_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
BUILDER = 0x329D24
IMAGE_CREATE = 0xF0B28
RETURN = 0x70000000
STACK = 0x71000000
SOURCE_WRAP = 0x72000000
SOURCE_DESC = 0x72001000
SOURCE_DATA = 0x72100000
DEST_OUTER = 0x73000000
DEST_DESC = 0x73001000
DEST_DATA = 0x73100000


def run_case(width: int, height: int, x_offset: int, src_stride: int, dst_stride: int) -> dict:
    image = ELF.open("rb")
    elf = ELFFile(image)
    text = elf.get_section_by_name(".text")
    text_addr = text["sh_addr"]
    text_data = text.data()
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    # .text occupies page-aligned, stable VAs in this pinned shared object.
    text_lo = text_addr & ~0xFFF
    text_hi = (text_addr + len(text_data) + 0xFFF) & ~0xFFF
    uc.mem_map(text_lo, text_hi - text_lo, UC_PROT_ALL)
    uc.mem_write(text_addr, text_data)
    for addr in (RETURN, STACK, SOURCE_WRAP, SOURCE_DATA, DEST_OUTER, DEST_DATA):
        uc.mem_map(addr, 0x10000, UC_PROT_ALL)

    # The production wrapper constructor uses packed 8-bit rows. For the
    # destination-stride sensitivity case, the hook deliberately supplies a
    # wider stride to exercise the native row-step read in the copy loop.
    src = bytearray([0xD3] * (src_stride * height))
    for y in range(height):
        for x in range(width + x_offset):
            src[y * src_stride + x] = (x * 37 + y * 71 + 13) & 0xFF
    uc.mem_write(SOURCE_DATA, bytes(src))
    src_desc = bytearray(0x30)
    src_desc[0:8] = SOURCE_DATA.to_bytes(8, "little")
    src_desc[8:12] = width.to_bytes(4, "little")
    src_desc[12:16] = height.to_bytes(4, "little")
    src_desc[20:24] = src_stride.to_bytes(4, "little")
    src_desc[32:40] = (1).to_bytes(8, "little")
    uc.mem_write(SOURCE_DESC, bytes(src_desc))
    src_wrap = bytearray(16)
    src_wrap[8:16] = SOURCE_DESC.to_bytes(8, "little")
    uc.mem_write(SOURCE_WRAP, bytes(src_wrap))

    destination = bytearray([0xA7] * (dst_stride * height))
    uc.mem_write(DEST_DATA, bytes(destination))
    uc.mem_write(DEST_OUTER + 8, bytes(8))

    calls = []

    def intercept(emu: Uc, address: int, size: int, _user_data: object) -> None:
        if address != IMAGE_CREATE:
            return
        regs = [UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3, UC_ARM64_REG_X4]
        w, h, channels, bits, out = (emu.reg_read(reg) for reg in regs)
        assert (w, h, channels, bits, out) == (width, height, 1, 8, DEST_OUTER + 8)
        desc = bytearray(0x30)
        desc[0:8] = DEST_DATA.to_bytes(8, "little")
        desc[8:12] = width.to_bytes(4, "little")
        desc[12:16] = height.to_bytes(4, "little")
        desc[20:24] = dst_stride.to_bytes(4, "little")
        desc[32:40] = (1).to_bytes(8, "little")
        emu.mem_write(DEST_DESC, bytes(desc))
        emu.mem_write(out, DEST_DESC.to_bytes(8, "little"))
        calls.append({"width": w, "height": h, "channels": channels, "bits": bits})
        emu.reg_write(UC_ARM64_REG_X0, 1)  # native Status::ok bit
        emu.reg_write(UC_ARM64_REG_PC, emu.reg_read(UC_ARM64_REG_X30))

    uc.hook_add(UC_HOOK_CODE, intercept)
    uc.reg_write(UC_ARM64_REG_SP, STACK + 0xF000)
    uc.reg_write(UC_ARM64_REG_X30, RETURN)
    uc.reg_write(UC_ARM64_REG_X0, 0x74000000)  # owning builder; unused on success
    uc.reg_write(UC_ARM64_REG_X1, SOURCE_WRAP)
    uc.reg_write(UC_ARM64_REG_X2, x_offset)
    uc.reg_write(UC_ARM64_REG_X3, DEST_OUTER)
    uc.emu_start(BUILDER, RETURN, count=5_000_000)

    got = bytes(uc.mem_read(DEST_DATA, dst_stride * height))
    want = bytearray([0xA7] * (dst_stride * height))
    for y in range(height):
        want[y * dst_stride : y * dst_stride + width] = src[
            y * src_stride + x_offset : y * src_stride + x_offset + width
        ]
    assert got == bytes(want), (width, height, x_offset, src_stride, dst_stride)
    assert len(calls) == 1
    return {
        "width": width,
        "height": height,
        "x_offset": x_offset,
        "source_stride": src_stride,
        "destination_stride": dst_stride,
        "exact": True,
        "destination_padding_preserved": True,
    }


def main() -> None:
    digest = hashlib.sha256(ELF.read_bytes()).hexdigest()
    assert digest == EXPECTED_SHA256, digest
    cases = []
    for width in (1, 3, 7, 8, 9, 15, 16, 17, 31, 32, 33):
        for offset in (0, 2):
            height = 3
            src_stride = width + offset + 11
            dst_stride = width + 7
            cases.append(run_case(width, height, offset, src_stride, dst_stride))
    print(json.dumps({"function": "0x329d24", "elf_sha256": digest, "cases": len(cases), "results": cases}, indent=2))


if __name__ == "__main__":
    main()
