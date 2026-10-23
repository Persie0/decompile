#!/usr/bin/env python3
"""Execute the hash-guarded original color-conversion instruction spans."""
import hashlib
import json
import struct
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import UC_ARCH_ARM64, UC_MODE_ARM, UC_PROT_ALL, Uc
from unicorn.arm64_const import *

ELF_PATH = Path(__file__).parent / "native/liblightcycle.so"
ELF_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
INVERSE_RGB_SHA256 = "4bb01a923def3f2b5dc11b12dafabb34d79a6699380816dbd90cf8ea39c96ca6"
INVERSE_RGB_FNV64 = "ceb0bf50aec6345e"
NATIVE_BASE = 0x01000000
STACK_BASE = 0x02000000


def fnv64(data: bytes) -> str:
    value = 0xCBF29CE484222325
    for byte in data:
        value = ((value ^ byte) * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF
    return f"{value:016x}"


def native_machine():
    image = ELF_PATH.read_bytes()
    if hashlib.sha256(image).hexdigest() != ELF_SHA256:
        raise RuntimeError("original ELF SHA-256 does not match the fixture guard")
    stream = ELF_PATH.open("rb")
    elf = ELFFile(stream)
    segments = [
        {
            "type": segment["p_type"],
            "vaddr": segment["p_vaddr"],
            "memsz": segment["p_memsz"],
            "offset": segment["p_offset"],
            "filesz": segment["p_filesz"],
        }
        for segment in elf.iter_segments()
    ]
    stream.close()

    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for segment in segments:
        if segment["type"] != "PT_LOAD" or not segment["memsz"]:
            continue
        start = segment["vaddr"] & ~0xFFF
        end = (segment["vaddr"] + segment["memsz"] + 0xFFF) & ~0xFFF
        uc.mem_map(start, end - start, UC_PROT_ALL)
        uc.mem_write(
            segment["vaddr"],
            image[segment["offset"] : segment["offset"] + segment["filesz"]],
        )
    uc.mem_map(NATIVE_BASE, 0x100000, UC_PROT_ALL)
    uc.mem_map(STACK_BASE, 0x10000, UC_PROT_ALL)
    return uc, image, segments


def set_reg(uc, register, value):
    uc.reg_write(register, value & 0xFFFFFFFFFFFFFFFF)


def ptr(value):
    return struct.pack("<Q", value)


def residual(a, b, pixel):
    uc, _, _ = native_machine()
    sp = STACK_BASE + 0x4000
    set_reg(uc, UC_ARM64_REG_SP, sp)
    set_reg(uc, UC_ARM64_REG_X8, 0)
    set_reg(uc, UC_ARM64_REG_X19, 1)
    set_reg(uc, UC_ARM64_REG_X9, 0x7333)
    set_reg(uc, UC_ARM64_REG_X10, 0x0CCD)
    set_reg(uc, UC_ARM64_REG_X11, 127)
    set_reg(uc, UC_ARM64_REG_X12, -127)
    uc.mem_write(NATIVE_BASE, struct.pack("<hh", a, b))
    uc.mem_write(
        NATIVE_BASE + 0x200,
        ptr(NATIVE_BASE) + bytes(0x14 - 8) + struct.pack("<i", 1),
    )
    uc.mem_write(sp + 0x158, ptr(NATIVE_BASE + 0x200))
    uc.mem_write(NATIVE_BASE + 0x300, ptr(NATIVE_BASE + 0x400))
    uc.mem_write(NATIVE_BASE + 0x400, ptr(NATIVE_BASE + 0x500))
    uc.mem_write(NATIVE_BASE + 0x500, bytes([pixel]))
    set_reg(uc, UC_ARM64_REG_X20, NATIVE_BASE + 0x2F8)
    uc.emu_start(0x325F38, 0x325F9C, count=1000)
    return uc.mem_read(NATIVE_BASE + 0x500, 1)[0]


def blend16(a, b, destination):
    uc, _, _ = native_machine()
    uc.mem_write(NATIVE_BASE, struct.pack("<hh", a, b))
    uc.mem_write(NATIVE_BASE + 0x200, struct.pack("<H", destination))
    for register, value in (
        (UC_ARM64_REG_X11, NATIVE_BASE),
        (UC_ARM64_REG_X10, 2),
        (UC_ARM64_REG_X13, 1),
        (UC_ARM64_REG_X14, 0x0CCD),
        (UC_ARM64_REG_X15, 0x7333),
        (UC_ARM64_REG_X12, NATIVE_BASE + 0x200),
    ):
        set_reg(uc, register, value)
    uc.emu_start(0x326ABC, 0x326AE8, count=1000)
    return struct.unpack("<H", uc.mem_read(NATIVE_BASE + 0x200, 2))[0]


def half_blend16(a, b, destination):
    uc, _, _ = native_machine()
    uc.mem_write(NATIVE_BASE, struct.pack("<hh", a, b))
    uc.mem_write(NATIVE_BASE + 0x200, struct.pack("<H", destination))
    for register, value in (
        (UC_ARM64_REG_X10, NATIVE_BASE),
        (UC_ARM64_REG_X8, 2),
        (UC_ARM64_REG_X11, 1),
        (UC_ARM64_REG_X9, NATIVE_BASE + 0x200),
    ):
        set_reg(uc, register, value)
    uc.emu_start(0x326B48, 0x326B70, count=1000)
    return struct.unpack("<H", uc.mem_read(NATIVE_BASE + 0x200, 2))[0]


def inverse_rgb(y, cb, cr):
    base = (y << 22) + 0x00200000
    cb -= 128
    cr -= 128
    clamp = lambda value: max(0, min(255, value >> 22))
    return bytes(
        (
            clamp(base + cr * 5880414),
            clamp(base - cb * 1443427 - cr * 2995319),
            clamp(base + cb * 7432307),
        )
    )


def inverse_corpus(uc, image, segments):
    count = 131072
    cbs, crs, ys = [], [], []
    for cb in range(256):
        for cr in range(256):
            y = (cb + cr) & 0xFF
            cbs.append(cb)
            crs.append(cr)
            ys.extend((y, 255 - y))
    uc.mem_write(NATIVE_BASE, bytes(ys))
    uc.mem_write(NATIVE_BASE + 0x40000, bytes(cbs))
    uc.mem_write(NATIVE_BASE + 0x50000, bytes(crs))
    uc.mem_write(NATIVE_BASE + 0x60000, bytes(count * 3))

    for register, value in (
        (UC_ARM64_REG_X0, 255),
        (UC_ARM64_REG_X1, NATIVE_BASE + 0x50000),
        (UC_ARM64_REG_X2, NATIVE_BASE + 0x60000),
        (UC_ARM64_REG_X3, NATIVE_BASE),
        (UC_ARM64_REG_X4, 0),
        (UC_ARM64_REG_X9, count - 1),
        (UC_ARM64_REG_X10, 0),
        (UC_ARM64_REG_X11, 0),
        (UC_ARM64_REG_X12, 0),
        (UC_ARM64_REG_X13, 1),
        (UC_ARM64_REG_X14, NATIVE_BASE + 0x40000),
        (UC_ARM64_REG_X15, 0),
        (UC_ARM64_REG_X16, -1443427),
        (UC_ARM64_REG_X17, 7432307),
    ):
        set_reg(uc, register, value)

    const_segment = next(
        segment
        for segment in segments
        if segment["type"] == "PT_LOAD"
        and segment["vaddr"] <= 0x61830 < segment["vaddr"] + segment["filesz"]
    )
    const_offset = const_segment["offset"] + 0x61830 - const_segment["vaddr"]
    uc.reg_write(UC_ARM64_REG_Q0, 0)
    uc.reg_write(UC_ARM64_REG_Q1, 0x000000FF000000FF)
    uc.reg_write(UC_ARM64_REG_Q2, int.from_bytes(image[const_offset : const_offset + 16], "little"))

    # 0x329250 is the scalar inner loop; its stop PC is before row-loop control.
    uc.emu_start(0x329250, 0x3292D0, count=10_000_000)
    output = bytes(uc.mem_read(NATIVE_BASE + 0x60000, count * 3))
    for index in range(count):
        expected = inverse_rgb(ys[index], cbs[index // 2], crs[index // 2])
        if output[index * 3 : index * 3 + 3] != expected:
            raise AssertionError(f"native/formula mismatch at pixel {index}")
    return output


def main():
    uc, image, segments = native_machine()
    residual_vectors = [
        (1000, -500, 128),
        (-32768, 32767, 0),
        (30000, 30000, 255),
        (-1000, 1000, 127),
        (-1, -1, 255),
        (32767, -32768, 12),
    ]
    blend_vectors = [
        (1000, -500, 10000),
        (-32768, 32767, 0),
        (30000, 30000, 65535),
        (-1000, 1000, 32768),
        (-1, -1, 1),
        (32767, -32768, 65535),
    ]
    output = inverse_corpus(uc, image, segments)
    inverse_sha256 = hashlib.sha256(output).hexdigest()
    inverse_fnv64 = fnv64(output)
    if inverse_sha256 != INVERSE_RGB_SHA256 or inverse_fnv64 != INVERSE_RGB_FNV64:
        raise AssertionError("native inverse RGB bytes do not match the recorded corpus hashes")
    print(
        json.dumps(
            {
                "elf_sha256": ELF_SHA256,
                "inverse_rgb": {
                    "order": "cb outer, cr inner; for each pair Y=sum&255 then 255-Y; RGB output bytes",
                    "pixels": 131072,
                    "sha256": inverse_sha256,
                    "fnv64": inverse_fnv64,
                },
                "residual": [
                    [*vector, residual(*vector)] for vector in residual_vectors
                ],
                "blend_u16": [
                    [*vector, blend16(*vector)] for vector in blend_vectors
                ],
                "half_blend_u16": [
                    [*vector, half_blend16(*vector)] for vector in blend_vectors
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
