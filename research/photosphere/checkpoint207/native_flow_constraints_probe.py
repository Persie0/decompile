#!/usr/bin/env python3
"""Run original flow compaction and CameraRotationModel Jacobian callbacks.

Only the image sampler and matrix storage allocation are intercepted. Original
0xffab0 copies source points/gradient records and subtracts intensities; original
0xfdcc0 computes every Jacobian/RHS float. This does not run a full optimizer.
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

REPO = Path(__file__).resolve().parents[3]
ELF = REPO / "research/native/liblightcycle.so"
SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
STOP, STACK, DATA = 0x70000000, 0x71000000, 0x72000000


def f32(value):
    return struct.unpack("<f", struct.pack("<f", value))[0]


def bits(value):
    return struct.pack("<f", value).hex()


def run_case(name, points, gradients, reference, target, valid, projected):
    n = len(points)
    assert n == len(gradients) == len(reference) == len(target) == len(valid) == len(projected)
    u = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    with ELF.open("rb") as stream:
        elf = ELFFile(stream)
        segments = [s for s in elf.iter_segments() if s["p_type"] == "PT_LOAD"]
        start = min(s["p_vaddr"] for s in segments) & ~4095
        end = (max(s["p_vaddr"] + s["p_memsz"] for s in segments) + 4095) & ~4095
        u.mem_map(start, end - start)
        for segment in segments:
            u.mem_write(segment["p_vaddr"], segment.data())
    for address, size in [(STOP, 4096), (STACK, 65536), (DATA, 0x20000)]:
        u.mem_map(address, size)
    solver, source, compact, residual = [DATA + x for x in (0, 0x1000, 0x2000, 0x3000)]
    projection, matrix, rhs = [DATA + x for x in (0x4000, 0x5000, 0x6000)]
    cursor = DATA + 0x8000

    def alloc(raw):
        nonlocal cursor
        address = cursor
        cursor += (max(len(raw), 16) + 15) & ~15
        u.mem_write(address, raw)
        return address

    def floats(values):
        return struct.pack("<" + "f" * len(values), *values)

    def vector(address, raw, element_bytes):
        backing = alloc(raw)
        u.mem_write(address, struct.pack("<QQQ", backing, backing + len(raw), backing + len(raw)))
        return backing

    source_points = alloc(floats([v for p in points for v in p]))
    u.mem_write(source, struct.pack("<QQQ", source_points, 3, n))
    vector(source + 0x18, floats([v for p in gradients for v in p]), 8)
    vector(source + 0x30, floats(reference), 4)
    vector(solver + 0xA8, floats(target), 4)
    vector(solver + 0x48, struct.pack("<" + "i" * n, *valid), 4)
    vector(projection, floats([v for p in projected for v in p]), 8)
    compact_points = alloc(bytes([0xA5]) * (12 * n))
    u.mem_write(compact, struct.pack("<QQQ", compact_points, 3, n))
    compact_gradients = vector(compact + 0x18, bytes([0xA5]) * (8 * n), 8)
    compact_residual = vector(residual, bytes([0xA5]) * (4 * n), 4)
    matrix_data = alloc(bytes([0xA5]) * (12 * n))
    rhs_data = alloc(bytes([0xA5]) * (4 * n))
    count = sum(v != 0 for v in valid)
    u.mem_write(matrix, struct.pack("<QQQ", matrix_data, count, 3))
    u.mem_write(rhs, struct.pack("<QQQ", rhs_data, count, 1))
    source_before = bytes(u.mem_read(source_points, 12 * n))
    calls = []

    def hook(machine, address, size, user):
        if address == STOP:
            machine.emu_stop()
        elif address == 0xFF7DC:
            # Supply only sample values, validity, and count. Compaction and
            # subsequent callback math execute original instructions.
            machine.mem_write(machine.reg_read(UC_ARM64_REG_X6), struct.pack("<i", count))
            machine.reg_write(UC_ARM64_REG_PC, machine.reg_read(UC_ARM64_REG_X30))
            calls.append("controlled_image_samples")
        elif address == 0xF5F00:
            destination = machine.reg_read(UC_ARM64_REG_X0)
            rows = machine.reg_read(UC_ARM64_REG_X2)
            cols = machine.reg_read(UC_ARM64_REG_X3)
            assert rows * cols <= n * 3
            machine.mem_write(destination + 8, struct.pack("<QQ", rows, cols))
            machine.reg_write(UC_ARM64_REG_PC, machine.reg_read(UC_ARM64_REG_X30))
            calls.append("preallocated_matrix_resize")

    u.hook_add(UC_HOOK_CODE, hook)

    def call(entry, arguments):
        for register, value in zip(
            [UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3,
             UC_ARM64_REG_X4, UC_ARM64_REG_X5, UC_ARM64_REG_X6], arguments
        ):
            u.reg_write(register, value)
        u.reg_write(UC_ARM64_REG_SP, STACK + 0xF000)
        u.reg_write(UC_ARM64_REG_X30, STOP)
        try:
            u.emu_start(entry, STOP + 4, count=100000)
        except Exception as error:
            raise RuntimeError(f"{name} PC={u.reg_read(UC_ARM64_REG_PC):#x}") from error
        assert u.reg_read(UC_ARM64_REG_PC) == STOP

    call(0xFFAB0, [solver, 0, projection, 0, source, compact, residual])
    success = bool(u.reg_read(UC_ARM64_REG_X0) & 1)
    assert success == (count > 0)
    indices = [i for i, value in enumerate(valid) if value]

    def read_floats(address, length):
        return list(struct.unpack("<" + "f" * length, u.mem_read(address, 4 * length)))

    got_points = read_floats(compact_points, count * 3)
    got_gradients = read_floats(compact_gradients, count * 2)
    got_residual = read_floats(compact_residual, count)
    assert got_points == [f32(v) for i in indices for v in points[i]]
    assert got_gradients == [f32(v) for i in indices for v in gradients[i]]
    assert got_residual == [f32(f32(target[i]) - f32(reference[i])) for i in indices]
    assert source_before == bytes(u.mem_read(source_points, 12 * n))
    output_rows = []
    if count:
        call(0xFDCC0, [0, compact, residual, matrix, rhs])
        values = read_floats(matrix_data, count * 3)
        rhs_values = read_floats(rhs_data, count)
        for j, i in enumerate(indices):
            x, y = map(f32, points[i][:2])
            gx, gy = map(f32, gradients[i])
            temporal = got_residual[j]
            a0 = f32(f32(f32(gy * f32(-1.0 - f32(y * y))) + f32(y * f32(x * gx))) - f32(y * temporal))
            a1 = f32(f32(f32(gx * f32(f32(x * x) + 1.0)) - f32(y * f32(x * gy))) - f32(x * temporal))
            a2 = f32(f32(y * gx) + f32(x * gy))
            actual = [values[j], values[j + count], values[j + 2 * count]]
            assert actual == [a0, a1, a2], (name, i, actual, [a0, a1, a2])
            assert rhs_values[j] == f32(-temporal)
            output_rows.append({"input_index": i, "input_f32_le": list(map(bits, [x, y, gx, gy, temporal])),
                                "row_f32_le": list(map(bits, actual)), "rhs_f32_le": bits(rhs_values[j])})
    return {"name": name, "points": points, "source_gradients": gradients,
            "source_intensities": reference, "target_intensities": target,
            "projected_target_pixels": projected, "valid": valid,
            "compacted_source_indices": indices, "rows": output_rows,
            "source_points_unchanged": True, "return_success": success,
            "controlled_callbacks": calls}


def main():
    assert hashlib.sha256(ELF.read_bytes()).hexdigest() == SHA
    points = [[-0.35, 0.22, -1.0], [0.2, -0.4, -1.0], [0.125, 0.375, -1.0], [-0.43, -0.29, -1.0]]
    gradients = [[13.25, -22.5], [-71.125, 18.25], [0.5, 92.75], [51.25, -0.25]]
    reference = [100.0, 21.75, 220.5, 93.125]
    target = [101.25, 20.125, 219.75, 100.625]
    projected = [[3.25, 5.75], [9.125, 7.375], [15.5, 11.25], [19.75, 13.5]]
    cases = []
    for name, mask in [("all-valid", [1, 1, 1, 1]), ("sparse", [0, 1, 0, 1]),
                       ("one-valid", [0, 0, 1, 0]), ("all-invalid", [0, 0, 0, 0])]:
        cases.append(run_case(name, points, gradients, reference, target, mask, projected))
    cases.append(run_case("changed-target-projection", points, gradients, reference, target,
                          [1, 1, 1, 1], [[30.0, 40.0], [35.5, 2.5], [8.75, 21.125], [1.01, 4.0]]))
    assert cases[0]["rows"] == cases[-1]["rows"]
    cases.append(run_case("checkpoint39-row", [[0.25, -0.4, -1.0]], [[3.0, -2.0]],
                          [0.0], [1.5], [1], [[7.25, 9.5]]))
    cases.append(run_case("signed-zero", [[0.0, -0.0, -1.0], [-0.0, 0.0, -1.0]],
                          [[0.0, -0.0], [-0.0, 0.0]], [0.0, -0.0], [-0.0, 0.0],
                          [1, 1], [[2.0, 2.0], [3.0, 3.0]]))
    result = {"elf_sha256": SHA, "original_entries": ["0xffab0", "0xfdcc0"],
              "scope": "original compaction/Jacobian, image-sampling and storage-resize callbacks controlled",
              "cases": cases}
    output = Path(__file__).with_name("native-flow-constraints.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"cases": len(cases), "native_rows": sum(len(c["rows"]) for c in cases),
                      "same_rows_after_target_projection_change": True, "output": str(output)}))


if __name__ == "__main__":
    main()
