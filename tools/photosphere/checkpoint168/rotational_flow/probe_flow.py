#!/usr/bin/env python3
"""Focused AArch64 ELF probe for LightCycle's global optical-flow path.

The default addresses are raw ELF virtual addresses recorded in the private
mapping notes. Use --ghidra-addresses to translate the rebased 0x100000 Ghidra
addresses back to raw ELF VAs. This is a read-only disassembly aid; it does not
execute or modify the native library.
"""
from __future__ import annotations
import argparse
import struct
import sys
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection

DEFAULT_RANGES = [
    ("global_flow_solver", 0x0FFC30, 0x600),
    ("sample_and_compact", 0x0FFAB0, 0x220),
    ("CameraRotationModel.project", 0x0FD76C, 0x120),
    ("CameraRotationModel.solve_rows", 0x0FDCC0, 0x120),
    ("CameraRotationModel.update_rotation", 0x0FD9AC, 0x120),
    ("CameraRotationModel.other_28", 0x0FDBF0, 0x100),
    ("CameraRotationModel.other_30", 0x0FDCB0, 0x100),
]
VTABLE_VA = 0x03FD398
GHIDRA_BIAS = 0x100000


def parse_range(value: str) -> tuple[str, int, int]:
    try:
        name, address, size = value.split(":", 2)
        return name, int(address, 0), int(size, 0)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("range must be NAME:VA:SIZE") from exc


def va_to_offset(elf: ELFFile, va: int) -> int:
    for segment in elf.iter_segments():
        if segment["p_type"] != "PT_LOAD":
            continue
        start = int(segment["p_vaddr"])
        end = start + int(segment["p_filesz"])
        if start <= va < end:
            return int(segment["p_offset"]) + va - start
    raise ValueError(f"VA 0x{va:x} is not in a file-backed PT_LOAD segment")


def relocations_at(elf: ELFFile, va: int) -> list[str]:
    found: list[str] = []
    for section in elf.iter_sections():
        if not isinstance(section, RelocationSection):
            continue
        symbols = elf.get_section(section["sh_link"])
        for rel in section.iter_relocations():
            if int(rel["r_offset"]) != va:
                continue
            sym = symbols.get_symbol(rel["r_info_sym"])
            found.append(
                f"reloc={section.name} type={rel['r_info_type']} "
                f"symbol={sym.name or '<anonymous>'} "
                f"addend=0x{rel.entry.get('r_addend', 0):x}"
            )
    return found


def disassemble(elf: ELFFile, data: bytes, name: str, va: int, size: int, md: Cs) -> None:
    offset = va_to_offset(elf, va)
    available = min(size, len(data) - offset)
    print(f"\n## {name} VA=0x{va:x} size=0x{available:x}")
    for ins in md.disasm(data[offset:offset + available], va):
        operands = f" {ins.op_str}" if ins.op_str else ""
        print(f"{ins.address:08x}: {ins.mnemonic}{operands}")


def dump_vtable(elf: ELFFile, data: bytes, va: int) -> None:
    print(f"\n## CameraRotationModel vtable VA=0x{va:x}")
    offset = va_to_offset(elf, va)
    for slot in range(8):
        slot_va = va + slot * 8
        value = struct.unpack_from("<Q", data, offset + slot * 8)[0]
        annotations = relocations_at(elf, slot_va)
        note = "; ".join(annotations) if annotations else ""
        print(f"+0x{slot * 8:02x}: 0x{value:016x}" + (f"  {note}" if note else ""))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("elf", type=Path)
    parser.add_argument("--ghidra-addresses", action="store_true",
                        help="translate configured/provided VAs down by the known 0x100000 Ghidra bias")
    parser.add_argument("--range", action="append", type=parse_range, default=None,
                        metavar="NAME:VA:SIZE", help="additional disassembly range; repeatable")
    parser.add_argument("--no-vtable", action="store_true")
    args = parser.parse_args()
    if not args.elf.is_file():
        parser.error(f"ELF not found: {args.elf}")
    bias = GHIDRA_BIAS if args.ghidra_addresses else 0
    ranges = [(name, va - bias, size) for name, va, size in DEFAULT_RANGES]
    ranges.extend((name, va - bias, size) for name, va, size in (args.range or []))
    vtable_va = VTABLE_VA - bias
    with args.elf.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64":
            parser.error(f"expected EM_AARCH64, got {elf['e_machine']}")
        data = args.elf.read_bytes()
        md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
        print(f"ELF: {args.elf}\nMachine: {elf['e_machine']}\nType: {elf['e_type']}")
        print(f"Address mode: {'Ghidra-0x100000' if bias else 'raw ELF VA'}")
        if not args.no_vtable:
            dump_vtable(elf, data, vtable_va)
        for name, va, size in ranges:
            try:
                disassemble(elf, data, name, va, size, md)
            except ValueError as exc:
                print(f"\n## {name}: {exc}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
