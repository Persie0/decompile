#!/usr/bin/env python3
"""Bounded Unicorn fixture for the pinned 0x11fc18 byte resize routine.

This enters the native function with source/destination descriptors already
constructed. It stubs only its explicitly identified frexpf PLT call (the
exponent output used by the native 255 saturation check); any other external
branch or invalid memory access fails closed.
"""
from __future__ import annotations

import hashlib
import math
import random
import struct
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import UC_ARCH_ARM64, UC_HOOK_CODE, UC_MODE_ARM, Uc
from unicorn.arm64_const import (
    UC_ARM64_REG_PC, UC_ARM64_REG_S0, UC_ARM64_REG_SP, UC_ARM64_REG_X0,
    UC_ARM64_REG_X1, UC_ARM64_REG_X30,
)

ELF = next((p for p in Path(__file__).resolve().parents if (p / "research").is_dir() and (p / "tools").is_dir()), Path.cwd()) / "research/native/liblightcycle.so"
EXPECTED_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
SRC, DST = 0x500000, 0x510000
SRC_DESC, DST_DESC = 0x520000, 0x520100
SRC_WRAP, DST_WRAP = 0x521000, 0x521100
STACK, RETURN = 0x700000, 0x710000
FREXPF_PLT = 0x3FBC90


def reference(src: list[list[int]], dst_w: int, dst_h: int) -> list[bytes]:
    """Float32 half-pixel bilinear model with clamp-to-edge/nearest rounding."""
    sh, sw = len(src), len(src[0])

    def f32(value: float) -> float:
        return struct.unpack("<f", struct.pack("<f", value))[0]

    def axis(pos: int, source: int, dest: int) -> tuple[int, int, float]:
        scale = f32(source / dest)
        p = f32(f32(f32(pos + 0.5) * scale) - 0.5)
        p = min(max(p, 0.0), source - 1.0)
        lo = int(p)
        return lo, min(lo + 1, source - 1), p - lo

    result = []
    for y in range(dst_h):
        y0, y1, fy = axis(y, sh, dst_h)
        row = bytearray()
        for x in range(dst_w):
            x0, x1, fx = axis(x, sw, dst_w)
            p00, p10 = src[y0][x0], src[y0][x1]
            p01, p11 = src[y1][x0], src[y1][x1]
            left = f32(f32(fy * float(p01 - p00)) + float(p00))
            right = f32(f32(fy * float(p11 - p10)) + float(p10))
            delta = f32(right - left)
            value = f32(f32(fx * delta) + left)
            row.append(min(255, max(0, int(f32(value + 0.5)))))
        result.append(bytes(row))
    return result


def resize(src: list[list[int]], dst_w: int, dst_h: int,
           src_stride: int | None = None, dst_stride: int | None = None) -> list[bytes]:
    """Run 0x11fc18 with byte descriptors; return full destination rows."""
    sh, sw = len(src), len(src[0])
    if not sw or not sh or any(len(row) != sw for row in src):
        raise ValueError("source must be a nonempty rectangle")
    if dst_w <= 0 or dst_h <= 0 or sw > dst_w or sh > dst_h:
        raise ValueError("0x11fc18 requires positive destination dimensions no smaller than source")
    src_stride = src_stride if src_stride is not None else sw
    dst_stride = dst_stride if dst_stride is not None else dst_w
    if src_stride < sw or dst_stride < dst_w:
        raise ValueError("stride smaller than active width")

    with ELF.open("rb") as f:
        elf = ELFFile(f)
        load = next(s for s in elf.iter_segments()
                    if s["p_type"] == "PT_LOAD" and s["p_vaddr"] == 0)
        code = load.data()
    u = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    u.mem_map(0x110000, 0x20000)
    u.mem_write(0x110000, code[0x110000:0x130000])
    u.mem_map(0x3F0000, 0x10000)
    u.mem_write(0x3F0000, code[0x3F0000:0x400000])
    for addr in (SRC, DST, 0x520000, STACK, RETURN):
        u.mem_map(addr, 0x10000)
    packed = bytearray(src_stride * sh)
    for y, row in enumerate(src):
        packed[y * src_stride:y * src_stride + sw] = bytes(row)
    u.mem_write(SRC, bytes(packed))
    u.mem_write(DST, b"\xA5" * (dst_stride * dst_h))
    # Native image descriptor fields: data*, width, height, element size, row stride.
    u.mem_write(SRC_DESC, struct.pack("<Qiiii", SRC, sw, sh, 1, src_stride))
    u.mem_write(DST_DESC, struct.pack("<Qiiii", DST, dst_w, dst_h, 1, dst_stride))
    u.mem_write(SRC_WRAP + 8, struct.pack("<Q", SRC_DESC))
    u.mem_write(DST_WRAP + 8, struct.pack("<Q", DST_DESC))
    u.reg_write(UC_ARM64_REG_X0, SRC_WRAP)
    u.reg_write(UC_ARM64_REG_X1, DST_WRAP)
    u.reg_write(UC_ARM64_REG_SP, STACK + 0xF000)
    u.reg_write(UC_ARM64_REG_X30, RETURN)
    stubs = 0

    def hook(uc: Uc, address: int, _size: int, _user: object) -> None:
        nonlocal stubs
        if address == FREXPF_PLT:
            # The ELF relocation at GOT 0x414fe0 resolves this thunk to libc frexpf.
            # Input is float32 in s0; only the exponent out-parameter is consumed.
            value = struct.unpack("<f", struct.pack("<I", uc.reg_read(UC_ARM64_REG_S0)))[0]
            exponent = math.frexp(value)[1] if value else 0
            uc.mem_write(uc.reg_read(UC_ARM64_REG_X0), struct.pack("<i", exponent))
            uc.reg_write(UC_ARM64_REG_X30, uc.reg_read(UC_ARM64_REG_X30))
            # emulate return from the PLT thunk while preserving s0 (caller uses s8)
            uc.reg_write(UC_ARM64_REG_PC, uc.reg_read(UC_ARM64_REG_X30))
            stubs += 1
        elif address == RETURN:
            uc.emu_stop()
        elif address < 0x110000 or address >= 0x130000:
            raise RuntimeError(f"unrecognized native/import control transfer at 0x{address:x}")

    u.hook_add(UC_HOOK_CODE, hook)
    try:
        u.emu_start(0x11FC18, RETURN, count=1_000_000)
    except Exception as exc:
        raise RuntimeError(f"emulation failed at pc=0x{u.reg_read(UC_ARM64_REG_PC):x} lr=0x{u.reg_read(UC_ARM64_REG_X30):x}: {exc}") from exc
    if u.reg_read(UC_ARM64_REG_PC) != RETURN:
        raise RuntimeError(f"resize did not return (pc=0x{u.reg_read(UC_ARM64_REG_PC):x})")
    rows = [bytes(u.mem_read(DST + y * dst_stride, dst_stride)) for y in range(dst_h)]
    if bytes(u.mem_read(SRC, len(packed))) != bytes(packed):
        raise AssertionError("resize modified source bytes or row padding")
    if rows and stubs == 0:
        # No interpolation is expected only for a fully degenerate equal-size call.
        pass
    return rows


def main() -> None:
    digest = hashlib.sha256(ELF.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(f"wrong fixture SHA-256: {digest}")
    rng = random.Random(181)
    cases = 0
    shapes = ((1, 1, 2, 2), (2, 2, 3, 3), (3, 3, 5, 5),
                           (4, 5, 7, 9), (5, 4, 8, 7), (7, 9, 13, 17),
                           (9, 8, 17, 13), (13, 17, 25, 33))
    for sh, sw, dh, dw in shapes:
        src_stride, dst_stride = sw + 3, dw + 5
        src = [[rng.choice((0, 1, 127, 128, 254, 255, rng.randrange(256)))
                for _ in range(sw)] for _ in range(sh)]
        got = resize(src, dw, dh, src_stride, dst_stride)
        want = reference(src, dw, dh)
        for y, row in enumerate(got):
            if any(abs(a - b) > 1 for a, b in zip(row[:dw], want[y])):
                raise AssertionError(("pixel mismatch", sw, sh, dw, dh, y,
                                      row[:dw].hex(), want[y].hex()))
            if row[dw:] != b"\xA5" * (dst_stride - dw):
                raise AssertionError(("destination padding overwritten", sw, sh, y, row))
        cases += 1
    # Vertical and horizontal extrema, constant chroma-center planes, and tiny 2x2.
    for value in (0, 128, 255):
        src = [[value] * 5 for _ in range(3)]
        got = resize(src, 7, 5, 8, 10)
        if any(row[:7] != bytes([value]) * 7 for row in got):
            raise AssertionError(("constant plane changed", value, got))
        cases += 1
    for _ in range(40):
        sh, sw = rng.randint(1, 7), rng.randint(1, 7)
        dh, dw = sh + rng.randint(0, 5), sw + rng.randint(0, 5)
        src = [[rng.randrange(256) for _ in range(sw)] for _ in range(sh)]
        ss, ds = sw + rng.randint(0, 4), dw + rng.randint(0, 4)
        got = resize(src, dw, dh, ss, ds)
        want = reference(src, dw, dh)
        for y in range(dh):
            if (any(abs(a - b) > 1 for a, b in zip(got[y][:dw], want[y]))
                    or got[y][dw:] != b"\xA5" * (ds - dw)):
                raise AssertionError(("random differential", sw, sh, dw, dh, y,
                                      got[y].hex(), want[y].hex()))
        cases += 1
    print(f"0x11fc18 bounded native resize: {cases} shape/constant cases passed; sha256={digest}")


if __name__ == "__main__":
    main()
