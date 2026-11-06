#!/usr/bin/env python3
"""Checkpoint336 original Google Camera triangle-score and numeric helper survey.

Static source disassembly only. Exact checksum-pinned ARM64 ELF; reports
the FDE and original instructions for 0x318084 triplet score and helper
0xf4b7c, plus direct callees and literal constants. No runtime parity
claim from static disassembly.
"""
import argparse
import bisect
import hashlib
import json
import struct
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TARGETS = {
    "triangle_score": 0x318084,
    "matrix_metric": 0xF4B7C,
    "graph_preparation": 0x317B28,
    "source_triangle_scan": 0x3173C8,
}
def main():
    arg = argparse.ArgumentParser()
    arg.add_argument("elf", type=Path)
    arg.add_argument("--output", type=Path, default=Path("checkpoint336-metric-asm.json"))
    a = arg.parse_args()
    data = a.elf.read_bytes()
    assert hashlib.sha256(data).hexdigest() == SHA
    with a.elf.open("rb") as fp:
        e = ELFFile(fp)
        entries = e.get_dwarf_info().EH_CFI_entries()
        fdes = sorted((int(entry["initial_location"]), int(entry["initial_location"])+int(entry["address_range"])) for entry in entries if isinstance(entry, FDE))
    starts = [s for s, t in fdes]
    def owner(pc):
        i = bisect.bisect_right(starts, pc) - 1
        return fdes[i] if i >= 0 and pc < fdes[i][1] else None

    cs = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    report = {}
    for name, pc in TARGETS.items():
        begin, end = owner(pc) or (None, None)
        assert begin is not None and 0 < end - begin <= 0x6000, (name, begin, end)
        assert begin == pc or name == "source_triangle_scan", (name, begin, end)
        instructions = list(cs.disasm(data[begin:end], begin))
        assert len(instructions)*4 == end-begin
        calls = []
        for inst in instructions:
            if inst.mnemonic == "bl":
                target = int(inst.op_str[1:], 16)
                calls.append({"pc":hex(inst.address),"target":hex(target),"target_fde":list(map(hex, owner(target))) if owner(target) else None})
        report[name]={"fde":[hex(begin),hex(end)],"instruction_count":len(instructions),"calls":calls}
        print("CHECKPOINT336_FDE",name,hex(begin),hex(end),len(instructions),"calls",len(calls))
        for c in calls:
            print("CHECKPOINT336_CALL",name,c)
        if name in ("triangle_score","matrix_metric"):
            rows = [{"pc":hex(i.address),"mnemonic":i.mnemonic,"op_str":i.op_str,"word":data[i.address:i.address+4].hex()} for i in instructions]
            report[name]["instructions"] = rows
            for row in rows:
                print("CHECKPOINT336_SOURCE",name,row["pc"],row["mnemonic"],row["op_str"],row["word"])
    with a.elf.open("rb") as fp:
        elf=ELFFile(fp)
        plt=elf.get_section_by_name(".plt")
        rela=elf.get_section_by_name(".rela.plt")
        if plt is not None and rela is not None:
            symtab=elf.get_section(rela["sh_link"])
            print("CHECKPOINT336_PLT_INFO",hex(int(plt["sh_addr"])),hex(int(plt["sh_size"])),rela.num_relocations())
            for pc in (0x3fbbd0,0x3fbbe0):
                stride=16
                index=(pc-int(plt["sh_addr"])-32)//stride
                if (pc-int(plt["sh_addr"])-32)%stride==0 and 0<=index<rela.num_relocations():
                    rel=rela.get_relocation(index)
                    sym=symtab.get_symbol(rel["r_info_sym"])
                    print("CHECKPOINT336_PLT_SYMBOL",hex(pc),sym.name)
    for pc in [0x618d0,0x61a78,0x61000]:
        if pc+8 <= len(data):
            print("CHECKPOINT336_RODATA",hex(pc),data[pc:pc+8].hex(),
                  "f64",struct.unpack("<d",data[pc:pc+8])[0])
    a.output.write_text(json.dumps({"checkpoint":336,"original_elf_sha256":SHA,"source_disassembly_only":True,"functions":report},indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT336_NUMERIC_SURVEY_PASS",len(report))
if __name__=="__main__":main()
