#!/usr/bin/env python3
"""Run original LinearCamera project/unproject slots on synthetic float inputs."""
from __future__ import annotations

import hashlib
import json
import math
import struct
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM
from unicorn.arm64_const import *

ROOT = Path(__file__).resolve().parents[3]
ELF_PATH = ROOT / "research/native/liblightcycle.so"
SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
CAMERA, VEC, OUT, RETURN = 0x72000000, 0x72001000, 0x72002000, 0x7FFF0000
PROJECT, UNPROJECT = 0x331B54, 0x331C38


def f32(value: float) -> bytes:
    return struct.pack("<f", value)


def run_native(entry: int, args: tuple[int, int, int], vector: tuple[float, ...],
               width: int, height: int, fov_degrees: float) -> dict:
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    with ELF_PATH.open("rb") as stream:
        elf = ELFFile(stream)
        segments = [s for s in elf.iter_segments() if s["p_type"] == "PT_LOAD"]
        lo = min(s["p_vaddr"] for s in segments) & ~0xFFF
        hi = (max(s["p_vaddr"] + s["p_memsz"] for s in segments) + 0xFFF) & ~0xFFF
        uc.mem_map(lo, hi - lo)
        for segment in segments:
            uc.mem_write(segment["p_vaddr"], segment.data())
    uc.mem_map(0x72000000, 0x10000)
    uc.mem_map(0x71000000, 0x10000)
    uc.mem_map(RETURN, 0x1000)
    uc.reg_write(UC_ARM64_REG_SP, 0x7100F000)
    half = math.radians(fov_degrees) * 0.5
    focal = (width * 0.5) / math.tan(half)
    reciprocal = 1.0 / focal
    # LinearCamera's verified field layout: focal pair, inverse-focal pair,
    # pixel-center pair, dimensions, and a null optional distortion model.
    camera = bytearray(0x38)
    struct.pack_into("<ff", camera, 0x0C, focal, focal)
    struct.pack_into("<ff", camera, 0x14, reciprocal, reciprocal)
    struct.pack_into("<ff", camera, 0x1C, (width - 1) * 0.5, (height - 1) * 0.5)
    struct.pack_into("<II", camera, 0x24, width, height)
    uc.mem_write(CAMERA, bytes(camera))
    uc.mem_write(VEC, b"".join(f32(v) for v in vector))
    uc.mem_write(OUT, b"\0" * 16)
    uc.reg_write(UC_ARM64_REG_X0, CAMERA)
    uc.reg_write(UC_ARM64_REG_X1, VEC)
    uc.reg_write(UC_ARM64_REG_X2, OUT)
    uc.reg_write(UC_ARM64_REG_X30, RETURN)
    uc.emu_start(entry, RETURN, count=1000)
    result = {
        "return": uc.reg_read(UC_ARM64_REG_X0) & 0xFFFFFFFF,
        "output_f32": list(struct.unpack("<3f", uc.mem_read(OUT, 12))),
        "output_bits": [struct.pack("<f", v).hex() for v in struct.unpack("<3f", uc.mem_read(OUT, 12))],
    }
    return result


def main() -> None:
    assert hashlib.sha256(ELF_PATH.read_bytes()).hexdigest() == SHA
    width, height, fov = 320, 240, 70.0
    # Native Project accepts camera-space rays with z<0 and emits pixel
    # coordinates as f32; Unproject returns an unnormalized z=-1 ray.
    focal = width * 0.5 / math.tan(math.radians(fov) * 0.5)
    center_x, center_y = (width - 1) * 0.5, (height - 1) * 0.5
    project_points = [
        (0.0, 0.0, -1.0),
        (-0.25, 0.125, -1.0),
        (0.6, -0.3, -1.0),
        ((width - 1 - center_x) / focal, 0.0, -1.0),
        ((width - center_x) / focal, 0.0, -1.0),
        (0.0, 0.0, 1.0),
    ]
    project = [run_native(PROJECT, (CAMERA, VEC, OUT), p, width, height, fov)
               for p in project_points]
    pixel_points = [(159.5, 119.5, 0.0), (0.0, 0.0, 0.0), (319.0, 239.0, 0.0),
                    (-0.25, 3.75, 0.0), (319.25, 239.0, 0.0)]
    unproject = [run_native(UNPROJECT, (CAMERA, VEC, OUT), p, width, height, fov)
                 for p in pixel_points]
    result = {
        "elf_sha256": SHA,
        "addresses": {"LinearCamera_Project": hex(PROJECT), "LinearCamera_Unproject": hex(UNPROJECT)},
        "synthetic_camera": {"width": width, "height": height, "fov_degrees": fov,
                             "focal_px_f32": struct.unpack("<f", f32(width * 0.5 / math.tan(math.radians(fov) * 0.5)))[0],
                             "center_xy_f32": [(width - 1) * 0.5, (height - 1) * 0.5,
                                               ], "distortion_pointer": None},
        "project_cases_camera_space_xyz": [list(p) for p in project_points],
        "project_results": project,
        "project_expected_acceptance": [1, 1, 1, 1, 0, 0],
        "unproject_cases_pixel_xy": [list(p[:2]) for p in pixel_points],
        "unproject_results": unproject,
        "contract": "Raw LinearCamera slots use float32 math; project computes centered perspective coordinates and rejects out-of-frame/forward-facing rays; unproject maps pixel offsets by reciprocal focal scale and sets z=-1. The Gamma lattice sampler then normalizes unprojected rays and converts projected float coordinates with FCVTZS (truncate toward zero).",
        "limit": "Synthetic object has no lens-correction model; this verifies the raw LinearCamera implementation only. It does not prove that the production Gamma thumbnail accessor dispatches to LinearCamera at runtime.",
    }
    assert [case["return"] for case in project] == result["project_expected_acceptance"]
    assert project[0]["output_f32"][:2] == [center_x, center_y]
    output = Path(__file__).with_name("gamma-sample-linear-camera-results.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"ok": True, "output": str(output),
                      "project_returns": [r["return"] for r in project],
                      "unproject_returns": [r["return"] for r in unproject]}, indent=2))


if __name__ == "__main__":
    main()
