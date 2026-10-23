#!/usr/bin/env python3
"""Bounded Unicorn execution of pinned liblightcycle GammaAdjuster LUT code.

Run from any working directory:
    python3 decompile189/research/photosphere/checkpoint197/gamma_lut_unicorn_probe.py

The script writes gamma-lut-unicorn-fixtures.json beside itself. It executes
original ELF instructions at 0x39a77c. Allocation, deallocation, memcpy, and
the imported pow veneer are bounded/intercepted; pow itself is host Python
math.pow, not the Android device's Bionic implementation.
"""

from __future__ import annotations

import hashlib
import json
import math
import platform
import struct
import sys
from pathlib import Path


EXPECTED_ELF_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
EXPECTED_ELF_SIZE = 4_286_776
ENTRY = 0x39A77C
RETURN_SENTINEL = 0x72000000
STACK_BASE = 0x70000000
HEAP_BASE = 0x71000000
INPUT_BASE = 0x73000000

FIXTURES = [
    ("identity", 1.0),
    ("square_root", 0.5),
    ("upper_clamp", 1.75),
    ("lower_clamp", 1.0 / 1.75),
    ("nontrivial_double", 1.23456789012345),
]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def f64_register(uc, register: int) -> float:
    return struct.unpack("<d", struct.pack("<Q", uc.reg_read(register)))[0]


def write_f64_register(uc, register: int, value: float) -> None:
    bits = struct.unpack("<Q", struct.pack("<d", value))[0]
    uc.reg_write(register, bits)


def rust_f32(value: float) -> float:
    return struct.unpack("<f", struct.pack("<f", value))[0]


def reference_table(gamma: float) -> bytes:
    return bytes(
        int(math.pow(index / 255.0, gamma) * 255.0)
        for index in range(256)
    )


def run_probe(elf: bytes) -> tuple[list[dict], str]:
    # Keep analysis dependencies local to this workspace when present.
    workspace = Path(__file__).resolve().parents[4]
    analysis_deps = workspace / "analysis-deps"
    if analysis_deps.exists():
        sys.path.insert(0, str(analysis_deps))

    from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_PROT_ALL
    from unicorn.arm64_const import (
        UC_ARM64_REG_D0,
        UC_ARM64_REG_D1,
        UC_ARM64_REG_PC,
        UC_ARM64_REG_SP,
        UC_ARM64_REG_X0,
        UC_ARM64_REG_X1,
        UC_ARM64_REG_X2,
        UC_ARM64_REG_X8,
        UC_ARM64_REG_X30,
    )
    import unicorn

    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)

    # PT_LOAD[0] is file/vaddr zero and contains code plus rodata. The writable
    # PT_LOAD is mapped separately; its dynamic relocations are applied only to
    # the ImageAdjuster vtable needed by the exercised method chain.
    uc.mem_map(0, 0x3FD000, UC_PROT_ALL)
    uc.mem_write(0, elf[:0x3FD000])
    uc.mem_map(0x3FD000, 0x27000, UC_PROT_ALL)
    uc.mem_write(0x3FD000, elf[0x3FD000:0x415670])

    uc.mem_map(STACK_BASE, 0x20000, UC_PROT_ALL)
    uc.reg_write(UC_ARM64_REG_SP, STACK_BASE + 0x1F000)
    uc.mem_map(HEAP_BASE, 0x10000, UC_PROT_ALL)
    uc.mem_map(RETURN_SENTINEL, 0x1000, UC_PROT_ALL)
    uc.mem_write(RETURN_SENTINEL, struct.pack("<I", 0xD65F03C0))  # ret
    uc.mem_map(INPUT_BASE, 0x3000, UC_PROT_ALL)

    # 39a77c returns a 256-byte LUT and, through 39a0b4, calls the
    # ImageAdjuster apply method. Give that method a valid image descriptor
    # with zero rows so it safely performs no pixel writes.
    image_wrapper = INPUT_BASE
    image_descriptor = INPUT_BASE + 0x1000
    gamma_object = INPUT_BASE + 0x1100
    uc.mem_write(image_wrapper + 8, struct.pack("<Q", image_descriptor))
    uc.mem_write(image_descriptor, struct.pack("<QIIQ", 0, 0, 0, 0))

    # Apply the four R_AARCH64_RELATIVE entries needed at vptr 0x40ebb0.
    for address, value in zip(
        (0x40EBB0, 0x40EBB8, 0x40EBC0, 0x40EBC8),
        (0x39A31C, 0x39A340, 0x39A370, 0x39A3A0),
        strict=True,
    ):
        uc.mem_write(address, struct.pack("<Q", value))

    heap_next = [HEAP_BASE]
    hook_events = {"allocator": 0, "free": 0, "memcpy": 0, "pow": 0}

    def return_from_hook() -> None:
        uc.reg_write(UC_ARM64_REG_PC, uc.reg_read(UC_ARM64_REG_X30))

    def code_hook(machine, address: int, _size: int, _user_data) -> None:
        if address == 0x3F19F4:  # bounded malloc-like allocator
            size = (machine.reg_read(UC_ARM64_REG_X0) + 15) & ~15
            allocation = heap_next[0]
            heap_next[0] += max(size, 16)
            if heap_next[0] > HEAP_BASE + 0x10000:
                raise RuntimeError("bounded probe heap exhausted")
            machine.mem_write(allocation, bytes(size))
            machine.reg_write(UC_ARM64_REG_X0, allocation)
            hook_events["allocator"] += 1
            return_from_hook()
        elif address in (0x3F1A98, 0x3FBBF0):  # deallocation helpers
            hook_events["free"] += 1
            return_from_hook()
        elif address == 0x3FBB60:  # memcpy(dest=x0, src=x1, size=x2)
            destination = machine.reg_read(UC_ARM64_REG_X0)
            source = machine.reg_read(UC_ARM64_REG_X1)
            size = machine.reg_read(UC_ARM64_REG_X2)
            machine.mem_write(destination, bytes(machine.mem_read(source, size)))
            hook_events["memcpy"] += 1
            return_from_hook()
        elif address == 0x3FBD30:  # pow(double base=d0, exponent=d1)
            base = f64_register(machine, UC_ARM64_REG_D0)
            exponent = f64_register(machine, UC_ARM64_REG_D1)
            try:
                result = math.pow(base, exponent)
            except ValueError:
                result = float("nan")
            write_f64_register(machine, UC_ARM64_REG_D0, result)
            hook_events["pow"] += 1
            return_from_hook()

    uc.hook_add(UC_HOOK_CODE, code_hook)
    results: list[dict] = []

    for name, gamma in FIXTURES:
        uc.mem_write(gamma_object, struct.pack("<Qd", 0x40EC68, gamma))
        uc.reg_write(UC_ARM64_REG_X0, gamma_object)
        uc.reg_write(UC_ARM64_REG_X1, image_wrapper)
        uc.reg_write(UC_ARM64_REG_X30, RETURN_SENTINEL)
        uc.emu_start(ENTRY, RETURN_SENTINEL, count=300_000)

        table_pointer = uc.reg_read(UC_ARM64_REG_X0)
        native_table = bytes(uc.mem_read(table_pointer, 256))
        formula_table = reference_table(gamma)
        app_f32_table = reference_table(rust_f32(gamma))
        results.append(
            {
                "name": name,
                "gamma_f64": gamma,
                "gamma_f64_hex": gamma.hex(),
                "gamma_as_f32": rust_f32(gamma),
                "table_hex": native_table.hex(),
                "table_sha256": sha256(native_table),
                "formula_table_sha256": sha256(formula_table),
                "native_vs_formula_mismatch_count": sum(
                    left != right for left, right in zip(native_table, formula_table, strict=True)
                ),
                "native_vs_app_f32_mismatch_count": sum(
                    left != right for left, right in zip(native_table, app_f32_table, strict=True)
                ),
                "native_vs_app_f32_mismatch_entries": [
                    {"index": index, "native": left, "app_f32": right}
                    for index, (left, right) in enumerate(
                        zip(native_table, app_f32_table, strict=True)
                    )
                    if left != right
                ],
                "selected_entries": {
                    str(index): native_table[index]
                    for index in (0, 1, 2, 16, 64, 127, 128, 159, 254, 255)
                },
            }
        )

    return results, unicorn.__version__


def main() -> None:
    checkpoint_dir = Path(__file__).resolve().parent
    workspace = checkpoint_dir.parents[3]
    elf_path = workspace / "decompile189/research/native/liblightcycle.so"
    elf = elf_path.read_bytes()
    digest = sha256(elf)
    if digest != EXPECTED_ELF_SHA256 or len(elf) != EXPECTED_ELF_SIZE:
        raise SystemExit(
            f"pinned ELF mismatch: size={len(elf)} sha256={digest} path={elf_path}"
        )

    fixtures, unicorn_version = run_probe(elf)
    output = {
        "probe": "bounded Unicorn execution of original GammaAdjuster LUT method",
        "elf": {
            "path": "decompile189/research/native/liblightcycle.so",
            "size_bytes": len(elf),
            "sha256": digest,
            "function_va": hex(ENTRY),
        },
        "emulator": {
            "unicorn_version": unicorn_version,
            "python_version": platform.python_version(),
            "architecture": "AArch64",
            "instruction_limit_per_fixture": 300000,
        },
        "fixture_contract": {
            "input_object": "synthetic GammaAdjuster vptr 0x40ec68; gamma double at +8",
            "image_argument": "valid zero-row image wrapper; final ImageAdjuster apply executes but writes no pixels",
            "lut_length": 256,
            "formula": "trunc(pow(i / 255.0, gamma) * 255.0), i=0..255",
            "fixtures": len(fixtures),
        },
        "hooks": {
            "0x3f19f4": "bounded bump allocator over a 64 KiB mapped heap",
            "0x3f1a98 and 0x3fbbf0": "deallocation helpers treated as no-ops",
            "0x3fbb60": "memcpy implemented with Unicorn memory reads/writes",
            "0x3fbd30": "pow(double,double) implemented using host Python math.pow",
            "limitations": [
                "The routine's original AArch64 instructions execute, but memory/runtime hooks are substitutes.",
                "Host Python math.pow is not Android Bionic libm; bitwise parity for every input gamma is not established.",
                "The zero-row image fixture validates LUT return bytes and avoids validating image pixel application.",
            ],
        },
        "fixtures_results": fixtures,
    }
    out_path = checkpoint_dir / "gamma-lut-unicorn-fixtures.json"
    out_path.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"output": out_path.name, "fixtures": len(fixtures), "elf_sha256": digest}))


if __name__ == "__main__":
    main()
