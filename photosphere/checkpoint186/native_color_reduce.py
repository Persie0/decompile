#!/usr/bin/env python3
"""Run the native 0x3a4740 source-pyramid reducer on synthetic i16 planes."""
from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_PROT_ALL
from unicorn.arm64_const import *

ROOT = Path(__file__).resolve().parents[3]
ELF = ROOT / "research/native/liblightcycle.so"
SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
REDUCE = 0x3A4740
IMAGE_CREATE = 0xF0B28
RET = 0x70000000
STACK = 0x71000000
SRC_WRAP = 0x72000000
SRC_DESC = 0x72001000
SRC_DATA = 0x72100000
DST_WRAP = 0x73000000
DST_DESC = 0x73001000
DST_DATA = 0x73100000
SCRATCH_WRAP = 0x74000000
SCRATCH_DESC = 0x74001000
SCRATCH_DATA = 0x74100000


def desc(data: int, width: int, height: int, stride: int) -> bytes:
    raw = bytearray(0x30)
    raw[0:8] = data.to_bytes(8, "little")
    raw[8:12] = width.to_bytes(4, "little")
    raw[12:16] = height.to_bytes(4, "little")
    raw[20:24] = stride.to_bytes(4, "little")
    raw[32:40] = (1).to_bytes(8, "little")
    return bytes(raw)


def reduce_axis(values: list[list[int]], axis: int) -> list[list[int]]:
    """Independent separable 5-tap equation with native endpoint phases."""
    height, width = len(values), len(values[0])
    n = width if axis == 1 else height
    out_n = n // 2 + 1

    def at(line: list[int], center: int) -> int:
        if center == 0:
            return (11 * line[0] + 4 * line[1] + line[2] + 8) >> 4
        if n & 1 and center == n - 1:
            return (line[n - 3] + 4 * line[n - 2] + 11 * line[n - 1] + 8) >> 4
        if not (n & 1) and center == n:
            return (line[n - 2] + 15 * line[n - 1] + 8) >> 4
        if not (n & 1) and center == n - 2:
            return (line[n - 4] + 4 * line[n - 3] + 6 * line[n - 2] + 5 * line[n - 1] + 8) >> 4
        return (line[center - 2] + 4 * line[center - 1] + 6 * line[center] + 4 * line[center + 1] + line[center + 2] + 8) >> 4

    if axis == 1:
        return [[at(row, 2 * x) for x in range(out_n)] for row in values]
    columns = [[values[y][x] for y in range(height)] for x in range(width)]
    reduced = [[at(column, 2 * y) for y in range(out_n)] for column in columns]
    return [[reduced[x][y] for x in range(width)] for y in range(out_n)]


def run(width: int, height: int, *, include_pixels: bool = False, source_values: list[list[int]] | None = None) -> dict:
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    with ELF.open("rb") as f:
        elf = ELFFile(f)
        loads = [segment for segment in elf.iter_segments() if segment["p_type"] == "PT_LOAD"]
        start = min(seg["p_vaddr"] for seg in loads) & ~0xFFF
        end = max(seg["p_vaddr"] + seg["p_memsz"] for seg in loads)
        end = (end + 0xFFF) & ~0xFFF
    uc.mem_map(start, end - start, UC_PROT_ALL)
    with ELF.open("rb") as f:
        elf = ELFFile(f)
        for segment in (seg for seg in elf.iter_segments() if seg["p_type"] == "PT_LOAD"):
            uc.mem_write(segment["p_vaddr"], segment.data())
    for addr in (RET, STACK, SRC_WRAP, SRC_DATA, DST_WRAP, DST_DATA, SCRATCH_WRAP, SCRATCH_DATA):
        uc.mem_map(addr, 0x10000, UC_PROT_ALL)

    out_w, out_h = width // 2 + 1, height // 2 + 1
    src_stride, dst_stride = width * 2 + 8, out_w * 2 + 6
    source = bytearray([0xCC] * (src_stride * height))
    logical = []
    rng = random.Random(width * 65537 + height)
    for y in range(height):
        row = []
        for x in range(width):
            value = source_values[y][x] if source_values is not None else rng.randint(-32768, 32767)
            row.append(value)
            source[y * src_stride + x * 2 : y * src_stride + x * 2 + 2] = int(value).to_bytes(2, "little", signed=True)
        logical.append(row)
    uc.mem_write(SRC_DATA, bytes(source))
    uc.mem_write(SRC_DESC, desc(SRC_DATA, width, height, src_stride))
    uc.mem_write(SRC_WRAP + 8, SRC_DESC.to_bytes(8, "little"))
    uc.mem_write(DST_DATA, bytes([0xA7] * (dst_stride * out_h)))
    uc.mem_write(DST_DESC, desc(DST_DATA, out_w, out_h, dst_stride))
    uc.mem_write(DST_WRAP + 8, DST_DESC.to_bytes(8, "little"))

    allocations = []
    events = []
    watched = {REDUCE: 0, 0x3A4B30: 0, 0x3A4B34: 0}
    def hook(emu: Uc, address: int, size: int, user_data: object) -> None:
        if address in watched:
            watched[address] += 1
        if address == 0x3F1A98:
            events.append({"intercept": "wrapper_destructor", "address": hex(address)})
            emu.reg_write(UC_ARM64_REG_PC, emu.reg_read(UC_ARM64_REG_X30))
            return
        if address != IMAGE_CREATE:
            return
        w = emu.reg_read(UC_ARM64_REG_X0)
        h = emu.reg_read(UC_ARM64_REG_X1)
        channels = emu.reg_read(UC_ARM64_REG_X2)
        bits = emu.reg_read(UC_ARM64_REG_X3)
        target = emu.reg_read(UC_ARM64_REG_X4)
        assert (w, h, channels) == (out_w, (height | 1), 1), (w, h, channels, bits)
        uc.mem_write(SCRATCH_DESC, desc(SCRATCH_DATA, w, h, w * 2))
        uc.mem_write(target, SCRATCH_DESC.to_bytes(8, "little"))
        uc.mem_write(SCRATCH_DATA, bytes(w * h * 2))
        allocations.append({"width": w, "height": h, "channels": channels, "bits_arg": bits})
        events.append({"intercept": "image_constructor_allocator_only", "address": hex(address),
                       "width": w, "height": h, "channels": channels, "bits": bits})
        emu.reg_write(UC_ARM64_REG_X0, 1)
        emu.reg_write(UC_ARM64_REG_PC, emu.reg_read(UC_ARM64_REG_X30))

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.reg_write(UC_ARM64_REG_SP, STACK + 0xF000)
    uc.reg_write(UC_ARM64_REG_X30, RET)
    uc.reg_write(UC_ARM64_REG_X0, SRC_WRAP)
    uc.reg_write(UC_ARM64_REG_X1, DST_WRAP)
    uc.emu_start(REDUCE, RET, count=20_000_000)
    return_pc = uc.reg_read(UC_ARM64_REG_PC)
    assert return_pc == RET, (hex(REDUCE), hex(return_pc), "native emulation did not reach RET sentinel")
    event_kinds = [event["intercept"] for event in events]
    assert event_kinds == ["image_constructor_allocator_only", "wrapper_destructor", "wrapper_destructor"], events
    assert watched[REDUCE] > 0, watched

    data = bytes(uc.mem_read(DST_DATA, dst_stride * out_h))
    rows = []
    for y in range(out_h):
        row = []
        for x in range(out_w):
            i = y * dst_stride + x * 2
            row.append(int.from_bytes(data[i:i+2], "little", signed=True))
        rows.append(row)
        assert data[y * dst_stride + out_w * 2 : (y + 1) * dst_stride] == bytes([0xA7] * (dst_stride - out_w * 2))
    expected = reduce_axis(reduce_axis(logical, 1), 0)
    assert rows == expected, (width, height, rows, expected)
    packed = b"".join(int(v).to_bytes(2, "little", signed=True) for row in rows for v in row)
    result = {"source": [width, height], "destination": [out_w, out_h], "source_stride": src_stride, "destination_stride": dst_stride, "internal_allocations": allocations, "emulation_completed": True, "return_pc": hex(return_pc), "watched_native_instruction_hits": {hex(a): n for a, n in watched.items() if n}, "constructor_intercept_count": sum(e["intercept"] == "image_constructor_allocator_only" for e in events), "destructor_intercept_count": sum(e["intercept"] == "wrapper_destructor" for e in events), "expected_hook_sequence_asserted": event_kinds, "exact_vs_separable_reference": True, "destination_padding_preserved": True, "destination_sha256": hashlib.sha256(packed).hexdigest()}
    if include_pixels:
        result["source_pixels"] = logical
        result["destination_pixels"] = rows
    return result


def main() -> None:
    digest = hashlib.sha256(ELF.read_bytes()).hexdigest()
    assert digest == SHA256
    dims = [3, 4, 5, 6, 7, 8, 9, 15, 16, 17, 32, 33, 34]
    results = [run(w, h) for w in dims for h in dims]
    print(json.dumps({"function": "0x3a4740", "elf_sha256": digest, "case_count": len(results), "reference": "two separable passes; 5-tap [1,4,6,4,1] with recovered first/right-edge phases and +8 >> 4 each pass", "results": results}, indent=2))


def fixture_main() -> None:
    """Emit compact direct-native fixtures with vector/tail and signed extremes."""
    digest = hashlib.sha256(ELF.read_bytes()).hexdigest()
    assert digest == SHA256
    dims = [(3, 3), (4, 4), (5, 4), (17, 3), (18, 4), (33, 5), (34, 6)]
    results = [run(w, h, include_pixels=True) for w, h in dims]
    extreme = [[(-32768 if (x + y) % 4 == 0 else 32767 if (x + y) % 4 == 1 else -1 if (x + y) % 4 == 2 else 0) for x in range(17)] for y in range(5)]
    results.append(run(17, 5, include_pixels=True, source_values=extreme))
    print(json.dumps({"function": "0x3a4740", "elf_sha256": digest, "case_count": len(results), "results": results}, indent=2))


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--fixtures"]:
        fixture_main()
    else:
        main()
