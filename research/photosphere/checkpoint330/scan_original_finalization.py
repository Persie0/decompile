#!/usr/bin/env python3
"""Checkpoint330 original estimator finalization (+0x40) and update (+0x48).

The registration producer calls estimator vptr+0x40 at 0xf1f7c,
vptr+0x48 at 0xf1fc8 and vptr+0x50 at 0xf1f90/f1fb0.
Read exactly the R_AARCH64_RELATIVE relocation targets and FDE
functions. Disassembly only; no original finalization execution.
"""
import argparse
import bisect
import hashlib
import json
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
from elftools.dwarf.callframe import FDE

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
VTABLE = 0x3fdca0
METHODS = (("finalize_success_status", 0x40, 0x11e87c),
           ("camera_update", 0x48, 0x11ec84),
           ("model_getter", 0x50, 0x11eef4))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("elf", type=Path)
    parser.add_argument("--output", type=Path, default=Path("checkpoint330-original-finalization-map.json"))
    args = parser.parse_args()
    raw = args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA
    with args.elf.open("rb") as fp:
        elf = ELFFile(fp)
        frames = sorted((int(x["initial_location"]), int(x["initial_location"])+int(x["address_range"]))
                        for x in elf.get_dwarf_info().EH_CFI_entries() if isinstance(x,FDE))
        rels = {}
        for section in elf.iter_sections():
            if isinstance(section, RelocationSection):
                for r in section.iter_relocations():
                    off=int(r["r_offset"])
                    if VTABLE+0x40<=off<=VTABLE+0x50:
                        rels[off]=(int(r["r_info_type"]),int(r["r_addend"]) if r.is_RELA() else None)
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    starts=[a for a,b in frames]
    def owner(pc):
        i=bisect.bisect_right(starts,pc)-1
        return frames[i] if i>=0 and pc<frames[i][1] else None
    funcs=[]
    for name,slot,expected in METHODS:
        reloc=rels.get(VTABLE+slot)
        assert reloc == (1027,expected),(name,slot,reloc)
        span=owner(expected)
        assert span and span[0]==expected and span[1]-span[0]<=0x2000,(name,span)
        begin,end=span
        instr=list(cs.disasm(raw[begin:end],begin))
        assert len(instr)*4==end-begin
        lines=[{"pc":hex(i.address),"mnemonic":i.mnemonic,"operand":i.op_str} for i in instr]
        print("CHECKPOINT330_FINALIZE_METHOD",name,hex(slot),hex(begin),hex(end),len(instr))
        if name in ("finalize_success_status","camera_update"):
            for item in lines:
                print("METHOD",name,item["pc"],item["mnemonic"],item["operand"])
        funcs.append({"name":name,"vptr_offset":hex(slot),"original_entry":hex(expected),
                      "original_function_fde":[hex(begin),hex(end)],"original_instructions":lines})
    res={"checkpoint":330,"elf_sha256":SHA,"original_finalization_executed":False,
         "original_vtable_relocations_verified":True,"methods":funcs}
    args.output.write_text(json.dumps(res,sort_keys=True,indent=2)+"\n")
    print("CHECKPOINT330_FINALIZE_MAP_PASS",len(funcs))

if __name__ == "__main__":
    main()
