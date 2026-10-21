#!/usr/bin/env python3
"""Read-only ARM64 probes for LightCycle's live preview/tracker path.

Addresses accepted by --range are raw ELF virtual addresses from the local
mapping notes; --ghidra-addresses removes the established 0x100000 display
bias. This script only reads the ELF and prints focused evidence.
"""
from __future__ import annotations

import argparse
import struct
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
from capstone.arm64 import ARM64_OP_IMM
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection

BIAS = 0x100000
DEFAULT_RANGES = [
    ("JNI.ProcessFrame", 0x0EEEF4, 0x300),
    ("FrameProcessor.process-preview", 0x0F24B4, 0x280),
    ("NV21-compatible converter", 0x3A779C, 0x200),
    # Extend with the concrete SetFilteredRotation receiver and tracker update
    # after its dispatch target/vtable is identified in the ELF.
]
STRING_TERMS = (
    "GetOrientationEstimate", "sensor rosette", "image rosette",
    "sensor constraint", "AlignmentTracker", "Lost", "tracking",
    "ProcessFrame", "SetFilteredRotation", "preview_rosette",
)


def va_to_offset(elf: ELFFile, va: int) -> int:
    for segment in elf.iter_segments():
        if segment["p_type"] != "PT_LOAD":
            continue
        start = int(segment["p_vaddr"])
        end = start + int(segment["p_filesz"])
        if start <= va < end:
            return int(segment["p_offset"]) + va - start
    raise ValueError(f"VA 0x{va:x} is not in a file-backed PT_LOAD segment")


def relocations(elf: ELFFile, va: int) -> list[str]:
    result = []
    for sec in elf.iter_sections():
        if not isinstance(sec, RelocationSection):
            continue
        symbols = elf.get_section(sec["sh_link"])
        for rel in sec.iter_relocations():
            if int(rel["r_offset"]) == va:
                sym = symbols.get_symbol(rel["r_info_sym"])
                result.append(
                    f"{sec.name} type={rel['r_info_type']} {sym.name or '<relative>'}"
                    f"+0x{int(rel.entry.get('r_addend', 0)):x}"
                )
    return result


def show_symbols(elf: ELFFile) -> None:
    print("\n## Relevant dynamic/export symbols")
    seen = set()
    for sec in elf.iter_sections():
        if sec.name not in (".dynsym", ".symtab"):
            continue
        for sym in sec.iter_symbols():
            name = sym.name
            if name and any(term.lower() in name.lower() for term in
                            ("processframe", "filteredrotation", "lightcycle", "rotation")):
                item = (name, int(sym["st_value"]), int(sym["st_size"]))
                if item not in seen:
                    seen.add(item)
                    print(f"0x{item[1]:08x} size=0x{item[2]:x} {item[0]}")


def show_strings(elf: ELFFile, data: bytes) -> None:
    print("\n## Relevant ELF strings")
    terms = tuple(t.lower().encode() for t in STRING_TERMS)
    for sec in elf.iter_sections():
        if sec["sh_type"] != "SHT_PROGBITS" or not (int(sec["sh_flags"]) & 0x2):
            continue
        raw = sec.data()
        base = int(sec["sh_addr"])
        start = 0
        while True:
            end = raw.find(b"\0", start)
            if end < 0:
                break
            value = raw[start:end]
            if value and len(value) < 300 and any(t in value.lower() for t in terms):
                try:
                    decoded = value.decode("utf-8", "replace")
                except Exception:
                    decoded = repr(value)
                print(f"0x{base + start:08x}: {decoded}")
            start = end + 1


def disassemble(elf: ELFFile, data: bytes, md: Cs, name: str, va: int, size: int) -> None:
    offset = va_to_offset(elf, va)
    code = data[offset:offset + min(size, len(data) - offset)]
    print(f"\n## {name} raw VA=0x{va:x} size=0x{len(code):x}")
    for ins in md.disasm(code, va):
        operands = f" {ins.op_str}" if ins.op_str else ""
        suffix = ""
        if ins.mnemonic in ("bl", "b") and ins.operands and ins.operands[0].type == ARM64_OP_IMM:
            target = int(ins.operands[0].imm)
            suffix = f" ; target=0x{target:x}"
            rel = relocations(elf, target)
            if rel:
                suffix += " [" + ", ".join(rel) + "]"
        print(f"{ins.address:08x}: {ins.mnemonic}{operands}{suffix}")


def show_vtable(elf: ELFFile, data: bytes, va: int, count: int) -> None:
    offset = va_to_offset(elf, va)
    print(f"\n## candidate vtable raw VA=0x{va:x}")
    for slot in range(count):
        pos = va + slot * 8
        value = struct.unpack_from("<Q", data, offset + slot * 8)[0]
        rel = relocations(elf, pos)
        print(f"+0x{slot * 8:02x}: 0x{value:016x}" + (" " + "; ".join(rel) if rel else ""))


def parse_range(value: str) -> tuple[str, int, int]:
    try:
        name, address, size = value.split(":", 2)
        return name, int(address, 0), int(size, 0)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("range must be NAME:VA:SIZE") from exc


def scan_member_offsets(elf: ELFFile, offsets: list[int], md: Cs) -> None:
    section = elf.get_section_by_name(".text")
    if section is None:
        print("\n## no .text section for member scan")
        return
    wanted = {f"#0x{value:x}" for value in offsets}
    print("\n## .text references to selected immediate member offsets")
    for ins in md.disasm(section.data(), int(section["sh_addr"])):
        if any(token in ins.op_str for token in wanted) and "sp," not in ins.op_str:
            print(f"{ins.address:08x}: {ins.mnemonic} {ins.op_str}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("elf", type=Path)
    ap.add_argument("--ghidra-addresses", action="store_true")
    ap.add_argument("--range", action="append", type=parse_range, default=[])
    ap.add_argument("--vtable", action="append", type=lambda s: int(s, 0), default=[])
    ap.add_argument("--vtable-slots", type=int, default=16)
    ap.add_argument("--member-offset", action="append", type=lambda s: int(s, 0), default=[])
    ap.add_argument("--no-strings", action="store_true")
    args = ap.parse_args()
    if not args.elf.is_file():
        ap.error(f"ELF not found: {args.elf}")
    with args.elf.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64":
            ap.error(f"expected AArch64 ELF, got {elf['e_machine']}")
        data = args.elf.read_bytes()
        md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
        md.detail = True
        print(f"ELF={args.elf} machine={elf['e_machine']} type={elf['e_type']}")
        print(f"SHA256 is intentionally left to sha256sum; file bytes are read-only.")
        show_symbols(elf)
        if not args.no_strings:
            show_strings(elf, data)
        bias = BIAS if args.ghidra_addresses else 0
        ranges = DEFAULT_RANGES + args.range
        for name, va, size in ranges:
            try:
                disassemble(elf, data, md, name, va - bias, size)
            except ValueError as exc:
                print(f"\n## {name}: {exc}")
        for va in args.vtable:
            try:
                show_vtable(elf, data, va - bias, args.vtable_slots)
            except ValueError as exc:
                print(f"\n## vtable 0x{va:x}: {exc}")
        if args.member_offset:
            scan_member_offsets(elf, args.member_offset, md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
