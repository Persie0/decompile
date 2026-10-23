#!/usr/bin/env python3
"""Probe the sparse horizontal intermediate emitted by original 0x3a32a0."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_INVALID, UC_PROT_ALL, Uc
from unicorn.arm64_const import *

ROOT = Path(__file__).resolve().parents[3]
ELF_PATH = ROOT / "research/native/liblightcycle.so"
ELF_SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY = 0x3A32A0
IMAGE_CTOR = 0xF0B28
RET = 0x70000000
STACK = 0x71000000
SRC_WRAP = 0x72000000
SRC_DESC = 0x72001000
SRC_DATA = 0x72100000
OUT_WRAP = 0x73000000
ARENA = 0x78000000
ARENA_SIZE = 0x100000


def descriptor(data: int, w: int, h: int, stride: int, bpp: int = 2) -> bytes:
    value = bytearray(0x30)
    value[0:8] = data.to_bytes(8, "little")
    value[8:12] = w.to_bytes(4, "little")
    value[12:16] = h.to_bytes(4, "little")
    value[20:24] = stride.to_bytes(4, "little", signed=True)
    value[32:40] = bpp.to_bytes(8, "little")
    return bytes(value)


def q15(value: int) -> int:
    return wrap_i16((value + 0x4000) >> 15)


def wrap_i16(value: int) -> int:
    return ((value + 0x8000) & 0xFFFF) - 0x8000


def reference_expand(src: list[list[int]]) -> list[list[int]]:
    h, w = len(src), len(src[0])
    horizontal = []
    for row in src:
        out = [q15(0x7333 * row[0] + 0x0CCD * row[1])]
        for x in range(w - 1):
            out.append(wrap_i16((row[x] + row[x + 1] + 1) >> 1))
            if x + 1 < w - 1:
                mid = x + 1
                out.append(q15(0x6666 * row[mid] + 0x0CCD * (row[mid - 1] + row[mid + 1])))
        out.append(q15(0x7333 * row[-1] + 0x0CCD * row[-2]))
        horizontal.append(out)
    # 0x3a32a0 writes horizontal filtering on the even rows only; its caller
    # supplies later vertical passes and cropping for full 2D expansion.
    out = [[0] * (2 * w - 1) for _ in range(2 * h - 1)]
    for y, row in enumerate(horizontal):
        out[2 * y] = row
    return out


def load_elf(uc: Uc) -> None:
    with ELF_PATH.open("rb") as f:
        elf = ELFFile(f)
        segments = [s for s in elf.iter_segments() if s["p_type"] == "PT_LOAD"]
        low = min(s["p_vaddr"] for s in segments) & ~0xFFF
        high = (max(s["p_vaddr"] + s["p_memsz"] for s in segments) + 0xFFF) & ~0xFFF
        uc.mem_map(low, high - low, UC_PROT_ALL)
        for seg in segments:
            if seg["p_filesz"]:
                uc.mem_write(seg["p_vaddr"], seg.data())


def run_case(name: str, src: list[list[int]], padding_bytes: int) -> dict:
    h, w = len(src), len(src[0])
    assert w >= 2 and h >= 2 and all(len(row) == w for row in src)
    src_stride = 2 * w + padding_bytes
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    load_elf(uc)
    for addr, size in ((RET, 0x1000), (STACK, 0x10000), (SRC_WRAP, 0x1000),
                       (SRC_DESC, 0x1000), (SRC_DATA, 0x10000), (OUT_WRAP, 0x1000),
                       (ARENA, ARENA_SIZE)):
        uc.mem_map(addr, size, UC_PROT_ALL)
    raw = bytearray([0xA5] * (src_stride * h))
    for y, row in enumerate(src):
        for x, value in enumerate(row):
            raw[y * src_stride + 2 * x:y * src_stride + 2 * x + 2] = int(value).to_bytes(2, "little", signed=True)
    uc.mem_write(SRC_DATA, bytes(raw))
    uc.mem_write(SRC_DESC, descriptor(SRC_DATA, w, h, src_stride))
    uc.mem_write(SRC_WRAP + 8, SRC_DESC.to_bytes(8, "little"))
    uc.mem_write(OUT_WRAP, bytes(0x40))
    arena_cursor = ARENA
    ctor_calls: list[dict] = []
    entry_hits = 0
    invalid: list[dict] = []

    def hook(emu, addr, size, user):
        nonlocal arena_cursor, entry_hits
        if addr == ENTRY:
            entry_hits += 1
        if addr == 0x3FBBA0:
            ptr = emu.reg_read(UC_ARM64_REG_X0)
            value = emu.reg_read(UC_ARM64_REG_X1) & 0xff
            count = emu.reg_read(UC_ARM64_REG_X2)
            if count:
                emu.mem_write(ptr, bytes([value]) * count)
            emu.reg_write(UC_ARM64_REG_X0, ptr)
            emu.reg_write(UC_ARM64_REG_PC, emu.reg_read(UC_ARM64_REG_X30))
            return
        if addr == IMAGE_CTOR:
            ow, oh, channels, bits, target = [emu.reg_read(r) for r in (
                UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3, UC_ARM64_REG_X4)]
            assert bits == 0x80000010, hex(bits)
            stride = ow * 2
            data = arena_cursor
            arena_cursor += max(stride * oh, 1) + 0x40
            desc = arena_cursor
            arena_cursor += 0x40
            uc.mem_write(desc, descriptor(data, ow, oh, stride))
            uc.mem_write(data, bytes([0xA7]) * (stride * oh))
            uc.mem_write(target, desc.to_bytes(8, "little"))
            ctor_calls.append({"width": ow, "height": oh, "channels": channels, "bits": hex(bits), "stride": stride})
            emu.reg_write(UC_ARM64_REG_X0, 1)
            emu.reg_write(UC_ARM64_REG_PC, emu.reg_read(UC_ARM64_REG_X30))

    def invalid_hook(emu, access, address, size, value, user):
        invalid.append({"access": access, "address": hex(address), "size": size,
                        "pc": hex(emu.reg_read(UC_ARM64_REG_PC)), "lr": hex(emu.reg_read(UC_ARM64_REG_X30))})
        return False

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.hook_add(UC_HOOK_MEM_INVALID, invalid_hook)
    uc.reg_write(UC_ARM64_REG_SP, STACK + 0xF000)
    uc.reg_write(UC_ARM64_REG_X30, RET)
    uc.reg_write(UC_ARM64_REG_X0, SRC_WRAP)
    uc.reg_write(UC_ARM64_REG_X1, OUT_WRAP)
    error = None
    error_regs = None
    try:
        uc.emu_start(ENTRY, RET, count=2_000_000)
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
        error_regs = {n:hex(uc.reg_read(r)) for n,r in (("pc",UC_ARM64_REG_PC),("lr",UC_ARM64_REG_X30),("x0",UC_ARM64_REG_X0),("x1",UC_ARM64_REG_X1),("x2",UC_ARM64_REG_X2),("x3",UC_ARM64_REG_X3),("x4",UC_ARM64_REG_X4))}
    desc_ptr = int.from_bytes(uc.mem_read(OUT_WRAP + 8, 8), "little")
    if error is None and desc_ptr:
        out_ptr = int.from_bytes(uc.mem_read(desc_ptr, 8), "little")
        out_w = int.from_bytes(uc.mem_read(desc_ptr + 8, 4), "little")
        out_h = int.from_bytes(uc.mem_read(desc_ptr + 12, 4), "little")
        out_stride = int.from_bytes(uc.mem_read(desc_ptr + 20, 4), "little", signed=True)
        out_raw = bytes(uc.mem_read(out_ptr, out_stride * out_h))
        actual = [[int.from_bytes(out_raw[y*out_stride + 2*x:y*out_stride + 2*x + 2], "little", signed=True)
                   for x in range(out_w)] for y in range(out_h)]
    else:
        out_w = out_h = out_stride = 0
        actual = []
    expected = reference_expand(src)
    equal = actual == expected
    return {
        "name": name,
        "source_shape": [w, h],
        "source_stride_bytes": src_stride,
        "source_values": src,
        "source_sha256_including_padding": hashlib.sha256(bytes(raw)).hexdigest(),
        "expected_shape": [2*w-1, 2*h-1],
        "actual_shape": [out_w, out_h],
        "actual_stride_bytes": out_stride,
        "native_return_pc": hex(uc.reg_read(UC_ARM64_REG_PC)),
        "expected_return_pc": hex(RET),
        "entry_hits": entry_hits,
        "constructor_calls": ctor_calls,
        "invalid_memory": invalid,
        "exact_reference_match": equal,
        "debug_actual_values": actual,
        "debug_expected_values": expected,
        "expected_output_sha256": hashlib.sha256(b"".join(int(v).to_bytes(2, "little", signed=True) for row in expected for v in row)).hexdigest(),
        "actual_output_sha256": hashlib.sha256(b"".join(int(v).to_bytes(2, "little", signed=True) for row in actual for v in row)).hexdigest(),
        "error": error,
        "error_regs": error_regs,
    }


def cases():
    extremes = [-32768, 32767]
    values = [-32768, -32767, -1, 0, 1, 32766, 32767]
    return [
        ("min-constant-2x2", [[-32768] * 2 for _ in range(2)], 0),
        ("alternating-extremes-3x3", [[extremes[(x+y)&1] for x in range(3)] for y in range(3)], 2),
        ("extremes-padded-7x5", [[extremes[(x+2*y)&1] for x in range(7)] for y in range(5)], 6),
        ("rounding-limits-padded-9x8", [[values[(3*x+5*y) % len(values)] for x in range(9)] for y in range(8)], 4),
        ("vector-tail-padded-17x16", [[values[(x*x+3*y+2*x*y) % len(values)] for x in range(17)] for y in range(16)], 8),
    ]


def main():
    actual_sha = hashlib.sha256(ELF_PATH.read_bytes()).hexdigest()
    assert actual_sha == ELF_SHA, actual_sha
    results = [run_case(name, data, pad) for name, data, pad in cases()]
    for result in results:
        if result["error"] is not None:
            print(json.dumps(result, indent=2)); raise RuntimeError("native expansion failed")
        assert result["native_return_pc"] == hex(RET), result
        assert result["entry_hits"] == 1, result
        assert result["constructor_calls"] == [{"width": result["expected_shape"][0], "height": result["expected_shape"][1], "channels": 1, "bits": "0x80000010", "stride": 2 * result["expected_shape"][0]}], result
        assert not result["invalid_memory"], result
        assert result["exact_reference_match"], result
    output = {
        "elf_sha256": actual_sha,
        "entry": hex(ENTRY),
        "scaffold": "only image constructor at 0xf0b28; original 0x3a32a0 pixel loops execute; output is sparse horizontal intermediate",
        "cases": results,
    }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
