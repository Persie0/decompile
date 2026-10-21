#!/usr/bin/env python3
"""Read-only ELF probe for the target's gyro calibration JNI boundary.

This is an investigative helper only. It prints symbol names and disassembly
from a supplied local library; it does not alter or load the library.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs
from elftools.elf.elffile import ELFFile


TERMS = re.compile(r"gyro|calibrat|bias|lightcycle", re.IGNORECASE)
JNI = re.compile(r"Java_.*(?:Gyro|gyro|Calibration|calibration)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("elf", type=Path)
    args = ap.parse_args()
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    md.detail = True

    with args.elf.open("rb") as f:
        elf = ELFFile(f)
        print(f"file={args.elf} machine={elf.header['e_machine']} class={elf.elfclass} bits")
        for section in elf.iter_sections():
            if section.name == ".note.gnu.build-id":
                print(f"build_id={section.data().hex()}")
            if section.name not in (".dynsym", ".symtab"):
                continue
            for sym in section.iter_symbols():
                name = sym.name
                if name and (TERMS.search(name) or JNI.search(name)):
                    print(
                        f"symbol section={section.name} name={name} "
                        f"value=0x{sym['st_value']:x} size={sym['st_size']} type={sym['st_info']['type']}"
                    )
                    if sym['st_value'] and sym['st_size']:
                        code = elf.get_section_by_name(".text")
                        if code is None:
                            continue
                        for insn in md.disasm(
                            code.data()[sym['st_value'] - code['sh_addr'] : sym['st_value'] - code['sh_addr'] + sym['st_size']],
                            sym['st_value'],
                        ):
                            print(f"  {insn.address:016x}: {insn.mnemonic:8} {insn.op_str}")

        print("\nrelated printable strings:")
        for section in elf.iter_sections():
            if section['sh_type'] != 'SHT_PROGBITS':
                continue
            data = section.data()
            for match in re.finditer(rb"[\x20-\x7e]{5,}", data):
                raw = match.group()
                if TERMS.search(raw.decode("ascii", "ignore")):
                    va = section['sh_addr'] + match.start()
                    print(f"  {section.name}+0x{match.start():x} va=0x{va:x}: {raw.decode('ascii', 'replace')}")


if __name__ == "__main__":
    main()
