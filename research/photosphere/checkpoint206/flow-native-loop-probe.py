#!/usr/bin/env python3
"""Run the original GlobalFlowSolver loop in Unicorn with controlled callbacks.

Only the native loop/control-flow is executed. Source projection, valid-flow
masking, Jacobian/update solve, vector setup and model methods are stubbed.
Run: python3 decompile189/research/photosphere/checkpoint206/flow-native-loop-probe.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import struct
import sys

sys.path.insert(0, "/tmp/gcam206-python")
from elftools.elf.elffile import ELFFile  # noqa: E402
from unicorn import UC_ARCH_ARM64, UC_HOOK_CODE, UC_MODE_ARM, Uc  # noqa: E402
from unicorn.arm64_const import (  # noqa: E402
    UC_ARM64_REG_PC,
    UC_ARM64_REG_S0,
    UC_ARM64_REG_SP,
    UC_ARM64_REG_X0,
    UC_ARM64_REG_X1,
    UC_ARM64_REG_X2,
    UC_ARM64_REG_X3,
    UC_ARM64_REG_X4,
    UC_ARM64_REG_X5,
    UC_ARM64_REG_X6,
    UC_ARM64_REG_X19,
    UC_ARM64_REG_X20,
    UC_ARM64_REG_X21,
    UC_ARM64_REG_X22,
    UC_ARM64_REG_X23,
    UC_ARM64_REG_X24,
    UC_ARM64_REG_X25,
    UC_ARM64_REG_X26,
    UC_ARM64_REG_X27,
    UC_ARM64_REG_X28,
    UC_ARM64_REG_X29,
    UC_ARM64_REG_X30,
)

ROOT = Path(__file__).resolve().parents[4]
ELF_PATH = ROOT / "decompile189/research/native/liblightcycle.so"
ELF_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
LOOP_ENTRY = 0xFFDD0
RETURN_SENTINEL = 0x700100
MODEL = 0x900000
SOLVER = 0x901000
STACK = 0x800000
VPROJ, VJAC, VUPDATE, VNORM, VTHRESH = 0x700200, 0x700204, 0x700208, 0x70020C, 0x700210


def map_elf(uc: Uc, path: Path) -> None:
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        for segment in elf.iter_segments():
            if segment["p_type"] != "PT_LOAD" or not segment["p_filesz"]:
                continue
            start = segment["p_vaddr"] & ~0xFFF
            end = (segment["p_vaddr"] + segment["p_memsz"] + 0xFFF) & ~0xFFF
            try:
                uc.mem_map(start, end - start)
            except Exception:
                pass
            stream.seek(segment["p_offset"])
            uc.mem_write(segment["p_vaddr"], stream.read(segment["p_filesz"]))


def run_case(name: str, norm: float) -> dict[str, object]:
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    uc.mem_map(0x700000, 0x10000)
    uc.mem_map(STACK, 0x10000)
    uc.mem_map(0x900000, 0x20000)
    map_elf(uc, ELF_PATH)

    # The native routine's loop uses the GlobalFlowSolver fields +0x0c/+0x10
    # for max iterations and minimum loop counter, respectively.
    uc.mem_write(SOLVER, struct.pack("<Q", MODEL))
    uc.mem_write(SOLVER + 0x0C, struct.pack("<I", 50))
    uc.mem_write(SOLVER + 0x10, struct.pack("<I", 3))
    vtable = 0x900100
    uc.mem_write(MODEL, struct.pack("<Q", vtable))
    for offset, callback in ((0x10, VPROJ), (0x18, VJAC), (0x20, VUPDATE), (0x28, VNORM), (0x30, VTHRESH)):
        uc.mem_write(vtable + offset, struct.pack("<Q", callback))

    # Native prologue is skipped; establish its callee-saved locals and stack
    # slots as if setup had completed and execution entered the real loop.
    sp = STACK + 0x8000
    uc.reg_write(UC_ARM64_REG_SP, sp)
    uc.mem_write(sp, struct.pack("<QQ", 0x902000, 0x903000))
    uc.mem_write(sp + 0x30, struct.pack("<QQ", 0xA29, RETURN_SENTINEL))
    uc.mem_write(sp + 0x40, struct.pack("<QQ", 0xA28, 0xA27))
    uc.mem_write(sp + 0x50, struct.pack("<QQ", 0xA26, 0xA25))
    uc.mem_write(sp + 0x60, struct.pack("<QQ", 0xA24, 0xA23))
    uc.mem_write(sp + 0x70, struct.pack("<QQ", 0xA22, 0xA21))
    uc.mem_write(sp + 0x80, struct.pack("<QQ", SOLVER, 0xA19))
    uc.reg_write(UC_ARM64_REG_X19, 0x902000)
    uc.reg_write(UC_ARM64_REG_X20, SOLVER)
    uc.reg_write(UC_ARM64_REG_X21, SOLVER + 0x108)
    uc.reg_write(UC_ARM64_REG_X22, 0)
    uc.reg_write(UC_ARM64_REG_X23, 0x903000)
    uc.reg_write(UC_ARM64_REG_X24, SOLVER + 0x18)
    uc.reg_write(UC_ARM64_REG_X25, SOLVER + 0x60)
    uc.reg_write(UC_ARM64_REG_X26, SOLVER + 0x30)
    uc.reg_write(UC_ARM64_REG_X27, SOLVER + 0xC0)
    uc.reg_write(UC_ARM64_REG_X28, SOLVER + 0xD8)
    uc.reg_write(UC_ARM64_REG_X29, SOLVER + 0xF0)
    uc.reg_write(UC_ARM64_REG_X30, RETURN_SENTINEL)
    uc.reg_write(UC_ARM64_REG_PC, LOOP_ENTRY)

    counts = {"project": 0, "valid_points": 0, "jacobian": 0, "solve": 0, "update": 0, "norm": 0, "threshold": 0}

    def hook(machine: Uc, address: int, _size: int, _data: object) -> None:
        if address == RETURN_SENTINEL:
            machine.emu_stop()
            return
        if address in (VPROJ, VJAC, VUPDATE, VNORM, VTHRESH):
            if address == VPROJ:
                counts["project"] += 1
            elif address == VJAC:
                counts["jacobian"] += 1
            elif address == VUPDATE:
                counts["update"] += 1
            elif address == VNORM:
                counts["norm"] += 1
                machine.reg_write(UC_ARM64_REG_S0, struct.unpack("<I", struct.pack("<f", norm))[0])
            else:
                counts["threshold"] += 1
                machine.reg_write(UC_ARM64_REG_S0, struct.unpack("<I", struct.pack("<f", 0.001))[0])
            machine.reg_write(UC_ARM64_REG_PC, machine.reg_read(UC_ARM64_REG_X30))
            return
        if address in (0xFFAB0, 0xFFF14, 0xFDF50):
            if address == 0xFFAB0:
                counts["valid_points"] += 1
                machine.reg_write(UC_ARM64_REG_X0, 1)
            elif address == 0xFFF14:
                counts["solve"] += 1
            machine.reg_write(UC_ARM64_REG_PC, machine.reg_read(UC_ARM64_REG_X30))

    uc.hook_add(UC_HOOK_CODE, hook)
    try:
        uc.emu_start(LOOP_ENTRY, RETURN_SENTINEL + 4, count=100000)
    except Exception as error:
        pc = uc.reg_read(UC_ARM64_REG_PC)
        raise RuntimeError(f"emulation fault at {pc:#x} after callbacks {counts}") from error
    result = uc.reg_read(UC_ARM64_REG_X0) & 0xFFFFFFFF
    updates = counts["update"]
    if name == "zero_step_converges_at_five":
        assert result == 1 and updates == 5, (name, result, updates, counts)
    else:
        assert result == 0 and updates == 50, (name, result, updates, counts)
    return {"case": name, "step_norm": norm, "return_bool": result, "updates": updates, "callback_counts": counts}


def main() -> None:
    digest = hashlib.sha256(ELF_PATH.read_bytes()).hexdigest()
    assert digest == ELF_SHA256, digest
    results = [run_case("zero_step_converges_at_five", 0.0), run_case("large_step_exhausts_max", 0.25)]
    print(json.dumps({"elf_sha256": digest, "execution": "original ARM64 GlobalFlowSolver loop in Unicorn; data-producing callbacks stubbed", "results": results}, indent=2))


if __name__ == "__main__":
    main()
