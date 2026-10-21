"""Execute the audited native flow-coordinator stop loop with controlled stubs.

Research-only AArch64 Unicorn harness. It loads the SHA-256-pinned ELF and
starts at raw VA 0xffdd0, immediately after the coordinator's native setup.
Original coordinator instructions, vtable dispatch, 3-vector norm method and
0.001f threshold method execute unchanged. Model projection/Jacobian/update,
sample-and-compact, matrix solve and generic vector temporary are hooked to
isolate the stop-control-flow contract. The solve hook writes chosen 3-vector
updates so tests can cover threshold sequences deterministically.

This is not a model/image parity test and must not be used to infer the visual
solver's real update sequence.
"""
from __future__ import annotations

import hashlib
import os
import struct
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_NZCV, UC_ARM64_REG_X0, UC_ARM64_REG_X1,
    UC_ARM64_REG_X2, UC_ARM64_REG_X3, UC_ARM64_REG_X19, UC_ARM64_REG_X20,
    UC_ARM64_REG_X21, UC_ARM64_REG_X22, UC_ARM64_REG_X23, UC_ARM64_REG_X24,
    UC_ARM64_REG_X25, UC_ARM64_REG_X26, UC_ARM64_REG_X27, UC_ARM64_REG_X28,
    UC_ARM64_REG_X29, UC_ARM64_REG_X30, UC_ARM64_REG_S0, UC_ARM64_REG_S8,
)

ELF_PATH = Path(os.environ.get("LIGHTCYCLE_ELF", str(Path(__file__).parents[1] / "native" / "liblightcycle.so")))
ELF_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
LOAD_BASE = 0x10000000
LOAD_SIZE = 0x00500000
DATA_BASE = 0x60000000
DATA_SIZE = 0x10000
STACK_BASE = 0x70000000
STACK_SIZE = 0x10000
RETURN_SENTINEL = 0x80000000
COORD_LOOP = 0xFFDD0
MODEL_PROJECT = 0xFD76C
SAMPLE_COMPACT = 0xFFAB0
MODEL_ROWS = 0xFDCC0
SOLVE = 0xFFF14
MODEL_UPDATE = 0xFD9AC
VECTOR_TEMP = 0xFDF50
MODEL_NORM = 0xFDBF0
MODEL_THRESHOLD = 0xFDCB0


def put_u32(uc: Uc, addr: int, value: int) -> None:
    uc.mem_write(addr, struct.pack("<I", value & 0xFFFFFFFF))


def put_u64(uc: Uc, addr: int, value: int) -> None:
    uc.mem_write(addr, struct.pack("<Q", value & 0xFFFFFFFFFFFFFFFF))


def put_f32(uc: Uc, addr: int, value: float) -> None:
    uc.mem_write(addr, struct.pack("<f", value))


def get_u64(uc: Uc, addr: int) -> int:
    return struct.unpack("<Q", uc.mem_read(addr, 8))[0]


def run_sequence(norms: list[float], *, instruction_cap: int = 4000) -> dict[str, object]:
    digest = hashlib.sha256(ELF_PATH.read_bytes()).hexdigest()
    if digest != ELF_SHA256:
        raise RuntimeError(f"ELF SHA-256 mismatch: {digest}")

    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    uc.mem_map(LOAD_BASE, LOAD_SIZE)
    uc.mem_map(DATA_BASE, DATA_SIZE)
    uc.mem_map(STACK_BASE, STACK_SIZE)
    with ELF_PATH.open("rb") as stream:
        elf = ELFFile(stream)
        for seg in elf.iter_segments():
            if seg["p_type"] == "PT_LOAD" and seg["p_filesz"]:
                uc.mem_write(LOAD_BASE + seg["p_vaddr"], seg.data())

    model = DATA_BASE + 0x100
    vtable = DATA_BASE + 0x200
    solver = DATA_BASE + 0x400
    delta = DATA_BASE + 0x800
    # The vtable uses the exact audited slot targets, including the two real
    # helper methods under test. Other native methods are intercepted below.
    put_u64(uc, model, vtable)
    for offset, target in ((0x10, MODEL_PROJECT), (0x18, MODEL_ROWS),
                           (0x20, MODEL_UPDATE), (0x28, MODEL_NORM),
                           (0x30, MODEL_THRESHOLD)):
        put_u64(uc, vtable + offset, LOAD_BASE + target)
    put_u64(uc, solver, model)
    put_u32(uc, solver + 0x0C, 50)  # constructor field: maximum large updates
    put_u32(uc, solver + 0x10, 3)   # constructor field: small-step count gate

    # Native norm method expects a 3x1 matrix/vector descriptor {data, rows, cols}.
    put_u64(uc, solver + 0xF0, delta)
    put_u64(uc, solver + 0xF8, 3)
    put_u64(uc, solver + 0x100, 1)
    put_f32(uc, delta, 0.0)
    put_f32(uc, delta + 4, 0.0)
    put_f32(uc, delta + 8, 0.0)

    # Coordinator callee-saved registers are initialized as if its prologue and
    # setup have completed; start directly at the real loop head.
    sp = STACK_BASE + STACK_SIZE - 0x200
    for off in (0x20, 0x30, 0x40, 0x50, 0x60, 0x70, 0x80):
        uc.mem_write(sp + off, bytes(16))
    put_u64(uc, sp + 0x38, RETURN_SENTINEL)
    uc.reg_write(UC_ARM64_REG_SP, sp)
    uc.reg_write(UC_ARM64_REG_X19, DATA_BASE + 0xA00)  # image/temporary argument
    uc.reg_write(UC_ARM64_REG_X20, solver)
    uc.reg_write(UC_ARM64_REG_X21, solver + 0x108)
    uc.reg_write(UC_ARM64_REG_X22, 0)
    uc.reg_write(UC_ARM64_REG_X23, DATA_BASE + 0xB00)
    uc.reg_write(UC_ARM64_REG_X24, solver + 0x18)
    uc.reg_write(UC_ARM64_REG_X25, solver + 0x60)
    uc.reg_write(UC_ARM64_REG_X26, solver + 0x30)
    uc.reg_write(UC_ARM64_REG_X27, solver + 0xC0)
    uc.reg_write(UC_ARM64_REG_X28, solver + 0xD8)
    uc.reg_write(UC_ARM64_REG_X29, solver + 0xF0)
    uc.reg_write(UC_ARM64_REG_X30, RETURN_SENTINEL)
    start = LOAD_BASE + COORD_LOOP
    uc.reg_write(UC_ARM64_REG_PC, start)

    calls: list[str] = []
    solve_index = 0
    comparisons: list[tuple[float, float]] = []
    branches: list[tuple[str, int, int, int]] = []
    hook_addrs = {LOAD_BASE + target for target in
                  (MODEL_PROJECT, SAMPLE_COMPACT, MODEL_ROWS, SOLVE,
                   MODEL_UPDATE, VECTOR_TEMP)}

    def on_code(machine: Uc, address: int, _size: int, _user: object) -> None:
        nonlocal solve_index
        va = address - LOAD_BASE
        if va in (0xFFDC0, 0xFFE9C, 0xFFEA0):
            branches.append((hex(va), machine.reg_read(UC_ARM64_REG_X22) & 0xffffffff, struct.unpack("<I", machine.mem_read(solver + 0x10, 4))[0], machine.reg_read(UC_ARM64_REG_NZCV)))
        if va == 0xFFE98:
            f32 = lambda reg: struct.unpack("<f", struct.pack("<I", machine.reg_read(reg) & 0xffffffff))[0]
            comparisons.append((f32(UC_ARM64_REG_S8), f32(UC_ARM64_REG_S0)))
        if address not in hook_addrs:
            return
        if va == MODEL_PROJECT:
            calls.append("project")
        elif va == SAMPLE_COMPACT:
            calls.append("sample")
            machine.reg_write(UC_ARM64_REG_X0, 1)
        elif va == MODEL_ROWS:
            calls.append("rows")
        elif va == SOLVE:
            calls.append("solve")
            chosen = norms[min(solve_index, len(norms) - 1)] if norms else 0.0
            solve_index += 1
            out_desc = machine.reg_read(UC_ARM64_REG_X3)
            out_data = get_u64(machine, out_desc)
            put_f32(machine, out_data, chosen)
            put_f32(machine, out_data + 4, 0.0)
            put_f32(machine, out_data + 8, 0.0)
        elif va == MODEL_UPDATE:
            calls.append("update")
        elif va == VECTOR_TEMP:
            calls.append("temporary")
        machine.reg_write(UC_ARM64_REG_PC, machine.reg_read(UC_ARM64_REG_X30))

    uc.hook_add(UC_HOOK_CODE, on_code)
    try:
        uc.emu_start(start, RETURN_SENTINEL, count=instruction_cap)
    except Exception as exc:
        return {"error": repr(exc), "calls": calls, "pc": hex(uc.reg_read(UC_ARM64_REG_PC))}

    pc = uc.reg_read(UC_ARM64_REG_PC)
    count = calls.count("solve")
    w0 = uc.reg_read(UC_ARM64_REG_X0) & 0xFFFFFFFF
    return {
        "returned": pc == RETURN_SENTINEL,
        "iterations": count,
        "result": w0 if pc == RETURN_SENTINEL else None,
        "calls": calls,
        "comparisons": comparisons,
        "branches": branches,
        "pc": hex(pc),
        "sha256": digest,
    }


def main() -> None:
    cases = {
        "four_large_then_small": [0.002, 0.002, 0.002, 0.002, 0.0005],
        "all_small": [0.0005],
    }
    for name, sequence in cases.items():
        result = run_sequence(sequence)
        print(f"{name}: returned={result.get('returned')} iterations={result.get('iterations')} result={result.get('result')} last_comparison={result.get('comparisons', [])[-1:]}")
        if "error" in result:
            raise SystemExit(result["error"])
    large_then_small = run_sequence(cases["four_large_then_small"])
    if not large_then_small["returned"] or large_then_small["iterations"] != 5:
        raise AssertionError(f"expected 5 iterations and return: {large_then_small}")
    all_small = run_sequence(cases["all_small"], instruction_cap=2000)
    if not all_small["returned"] or all_small["iterations"] != 5:
        raise AssertionError(f"expected all-small early exit on iteration five: {all_small}")
    maxed = run_sequence([0.002] * 50, instruction_cap=200000)
    print(f"fifty_large: returned={maxed.get('returned')} iterations={maxed.get('iterations')} result={maxed.get('result')} last_comparison={maxed.get('comparisons', [])[-1:]}")
    if not maxed["returned"] or maxed["iterations"] != 50 or maxed["result"] != 0:
        raise AssertionError(f"expected false return at max 50: {maxed}")


if __name__ == "__main__":
    main()
