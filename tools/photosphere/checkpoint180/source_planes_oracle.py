#!/usr/bin/env python3
"""Bounded Unicorn oracle for native packed-RGB -> three byte planes (0x3a7d28).

The only native call replaced is image construction (0xf0b28); its descriptor
layout/stride behavior is reproduced from 0xf0c44. Conversion instructions run
unaltered from the verified private ELF. This script is research tooling only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_PROT_ALL
from unicorn.arm64_const import *

ELF_PATH = next((p for p in Path(__file__).resolve().parents if (p / "research").is_dir() and (p / "tools").is_dir()), Path.cwd()) / "research/native/liblightcycle.so"
FUNC = 0x3A7D28
MAKE_IMAGE = 0xF0B28
RETURN_SENTINEL = 0x600000
STACK = 0x700000
HEAP = 0x800000
PAGE = 0x1000


def load_elf(uc: Uc) -> None:
    with ELF_PATH.open("rb") as f:
        elf = ELFFile(f)
        for seg in elf.iter_segments():
            if seg["p_type"] != "PT_LOAD":
                continue
            va = int(seg["p_vaddr"])
            off = int(seg["p_offset"])
            filesz = int(seg["p_filesz"])
            memsz = int(seg["p_memsz"])
            lo = va & ~(PAGE - 1)
            hi = (va + memsz + PAGE - 1) & ~(PAGE - 1)
            try:
                uc.mem_map(lo, hi - lo, UC_PROT_ALL)
            except Exception:
                pass  # segments can share a page
            f.seek(off)
            uc.mem_write(va, f.read(filesz))
            if memsz > filesz:
                uc.mem_write(va + filesz, b"\0" * (memsz - filesz))


def put64(uc: Uc, addr: int, value: int) -> None:
    uc.mem_write(addr, int(value).to_bytes(8, "little"))


def put32(uc: Uc, addr: int, value: int) -> None:
    uc.mem_write(addr, (int(value) & 0xFFFFFFFF).to_bytes(4, "little"))


def u32(uc: Uc, addr: int) -> int:
    return int.from_bytes(uc.mem_read(addr, 4), "little")


def native_case(width: int, height: int, src_stride: int, pixels: bytes):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    load_elf(uc)
    uc.mem_map(STACK, 0x20000, UC_PROT_ALL)
    uc.mem_map(HEAP, 0x200000, UC_PROT_ALL)
    uc.mem_map(RETURN_SENTINEL, PAGE, UC_PROT_ALL)
    src_obj, src_wrap = HEAP, HEAP + 0x100
    out_wraps = [HEAP + 0x200 + n * 0x100 for n in range(3)]
    next_obj = HEAP + 0x1000
    next_buf = HEAP + 0x10000
    put64(uc, src_obj, HEAP + 0x100000)
    put32(uc, src_obj + 8, width)
    put32(uc, src_obj + 12, height)
    put32(uc, src_obj + 16, 3)
    put32(uc, src_obj + 20, src_stride)
    put64(uc, src_wrap + 8, src_obj)
    uc.mem_write(HEAP + 0x100000, pixels)

    def hook(emu, addr, size, _data):
        nonlocal next_obj, next_buf
        if addr == MAKE_IMAGE:
            w = emu.reg_read(UC_ARM64_REG_X0) & 0xFFFFFFFF
            h = emu.reg_read(UC_ARM64_REG_X1) & 0xFFFFFFFF
            channels = emu.reg_read(UC_ARM64_REG_X2) & 0xFFFFFFFF
            bits = emu.reg_read(UC_ARM64_REG_X3) & 0xFFFFFFFF
            slot = emu.reg_read(UC_ARM64_REG_X4)
            assert (w, h, channels, bits) == (width, height, 1, 8)
            obj, buf = next_obj, next_buf
            stride = w * channels * (bits >> 3)
            next_obj += 0x100
            next_buf += ((stride * h + PAGE - 1) & ~(PAGE - 1))
            put64(emu, obj, buf)
            put32(emu, obj + 8, w)
            put32(emu, obj + 12, h)
            put32(emu, obj + 16, channels)
            put32(emu, obj + 20, stride)
            put64(emu, slot, obj)
            emu.reg_write(UC_ARM64_REG_X0, 1)
            emu.reg_write(UC_ARM64_REG_PC, emu.reg_read(UC_ARM64_REG_X30))

    uc.hook_add(UC_HOOK_CODE, hook)
    sp = STACK + 0x1F000
    uc.reg_write(UC_ARM64_REG_SP, sp)
    uc.reg_write(UC_ARM64_REG_X0, src_wrap)
    for i, w in enumerate(out_wraps, 1):
        uc.mem_write(w, b"\0" * 16)
        uc.reg_write(UC_ARM64_REG_X0 + i, w)
    uc.reg_write(UC_ARM64_REG_X30, RETURN_SENTINEL)
    uc.emu_start(FUNC, RETURN_SENTINEL, count=10_000_000)
    planes = []
    descs = []
    for w in out_wraps:
        obj = int.from_bytes(uc.mem_read(w + 8, 8), "little")
        data = int.from_bytes(uc.mem_read(obj, 8), "little")
        stride = u32(uc, obj + 20)
        descs.append({"width": u32(uc, obj + 8), "height": u32(uc, obj + 12), "channels": u32(uc, obj + 16), "stride": stride})
        planes.append(bytes(uc.mem_read(data, stride * height)))
    return planes, descs


COEFF = ((0x1322D4, 0x259162, 0x074BCA),
         (0xFFF5336E, 0xFFEACC96, 0x001FFFFE),
         (0x001FFFFE, 0xFFE5343F, 0xFFFACBC5))
BIAS = (0x200000, 0x20200000, 0x20200000)


def signed32(x: int) -> int:
    x &= 0xFFFFFFFF
    return x - 0x100000000 if x & 0x80000000 else x


def formula(rgb: bytes):
    r, g, b = rgb
    outs = []
    for coeff, bias in zip(COEFF, BIAS):
        acc = sum(signed32(c) * v for c, v in zip(coeff, (r, g, b)))
        # ARM add/sub accumulate in 32-bit W registers; all tested inputs stay
        # within signed 32-bit range after the bias.
        q = (signed32(acc + bias) & 0xFFFFFFFF) >> 22
        outs.append(min(q, 255))
    return tuple(outs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--random", type=int, default=512)
    ap.add_argument("--seed", type=int, default=0x180)
    args = ap.parse_args()
    digest = hashlib.sha256(ELF_PATH.read_bytes()).hexdigest()
    if digest != "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1":
        raise SystemExit(f"ELF hash mismatch: {digest}")

    rng = random.Random(args.seed)
    vectors = [(0, 0, 0), (255, 255, 255), (255, 0, 0), (0, 255, 0), (0, 0, 255),
               (255, 255, 0), (255, 0, 255), (0, 255, 255), (1, 1, 1), (127, 128, 129)]
    vectors.extend(tuple(rng.randrange(256) for _ in range(3)) for _ in range(args.random))
    # Exercise width tails and a nonpacked source row stride. Cases are split
    # into a 1xN image to isolate the scalar/vector tail logic across all colors.
    mismatches = []
    observed = []
    for idx, rgb in enumerate(vectors):
        width, height, stride = 1, 1, 7
        pixels = bytes(rgb) + b"\xA5" * (stride - 3)
        planes, descs = native_case(width, height, stride, pixels)
        got = tuple(p[0] for p in planes)
        want = formula(bytes(rgb))
        observed.append((rgb, got))
        if got != want:
            mismatches.append({"rgb": rgb, "got": got, "formula": want})
    # Multi-row / padded-source test with all pixels varied; output rows should
    # be exactly width bytes according to 0xf0c44's constructor contract.
    width, height, stride = 9, 3, 32
    rows = []
    pixel_list = []
    for y in range(height):
        row = bytearray()
        for x in range(width):
            px = tuple(rng.randrange(256) for _ in range(3))
            pixel_list.append(px)
            row.extend(px)
        row.extend(b"\xD3" * (stride - len(row)))
        rows.extend(row)
    planes, descs = native_case(width, height, stride, bytes(rows))
    for i, rgb in enumerate(pixel_list):
        y, x = divmod(i, width)
        got = tuple(planes[c][y * width + x] for c in range(3))
        want = formula(bytes(rgb))
        if got != want:
            mismatches.append({"pixel": [x, y], "rgb": rgb, "got": got, "formula": want})
    print(json.dumps({"elf_sha256": digest, "function_va": hex(FUNC), "constructor": hex(0xF0C44),
                      "q": 22, "coefficients_hex_u32": [[f"0x{c:08x}" for c in row] for row in COEFF],
                      "bias_hex": [f"0x{x:08x}" for x in BIAS], "point_cases": len(vectors),
                      "padded_case": {"width": width, "height": height, "input_stride": stride,
                                      "output_descriptors": descs},
                      "mismatches": mismatches[:20], "mismatch_count": len(mismatches),
                      "boundary_vectors": observed[:10]}, indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
