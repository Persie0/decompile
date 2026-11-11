#!/usr/bin/env python3
"""Checkpoint438: exact original ELF PLT import and caller ABI at 0x3fbcb0.

Read-only static research on pinned GCam ARM64 liblightcycle.so.
No native execution or inferred host math equivalence.
"""
import argparse
import hashlib
import json
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from elftools.elf.elffile import ELFFile

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PLT_PC=0x3fbcb0
TARGETS=[0x11ccfc,0x11cd40,0x11cd70,0x11cdb0,0x11ce00]

def inspect(path):
    raw=path.read_bytes()
    actual=hashlib.sha256(raw).hexdigest()
    assert actual==SHA, (actual, SHA)
    with path.open("rb") as f:
        elf=ELFFile(f)
        plt=elf.get_section_by_name(".plt")
        rela=elf.get_section_by_name(".rela.plt")
        assert plt is not None and rela is not None
        stride=16
        slot=PLT_PC-int(plt["sh_addr"])-0x20
        assert slot>=0 and slot%stride==0
        idx=slot//stride
        assert 0<=idx<rela.num_relocations()
        rel=rela.get_relocation(idx)
        symtab=elf.get_section(rela["sh_link"])
        symbol=symtab.get_symbol(rel["r_info_sym"])
        assert symbol["st_shndx"]=="SHN_UNDEF"
        cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
        # Raw binary is linked at virtual address zero in pinned ET_DYN.
        assert elf["e_type"]=="ET_DYN"
        sec=elf.get_section_by_name(".text")
        def disassemble(pc, count):
            assert sec["sh_addr"]<=pc<sec["sh_addr"]+sec["sh_size"]
            return [{
                "pc":hex(i.address),"mnemonic":i.mnemonic,
                "args":i.op_str,"word":raw[i.address:i.address+4].hex()
            } for i in cs.disasm(raw[pc:pc+count*4],pc)]
        # Whole helper bounded by known checkpoint346 original FDE end.
        helper=disassemble(0x11ccfc,(0x11d0f0-0x11ccfc)//4)
        calls=[(j,i) for j,i in enumerate(helper) if
               i["mnemonic"]=="bl" and i["args"]==f"#0x{PLT_PC:x}"]
        output={
            "checkpoint":438,
            "original_elf_sha256":SHA,
            "plt_pc":hex(PLT_PC),
            "original_plt_section_base":hex(plt["sh_addr"]),
            "original_plt_relocation_index":idx,
            "original_relocation_offset":hex(rel["r_offset"]),
            "original_relocation_type":rel["r_info_type"],
            "original_import_symbol":symbol.name,
            "original_undefined_dynamic_import":True,
            "source_original_postgraph_caller_sites":[
                {
                    "original_call_pc":x["pc"],
                    "pre_call_instructions":helper[max(0,j-18):j+1],
                    "post_call_instructions":helper[j+1:j+8],
                } for j,x in calls],
            "original_plt_import_native_body_not_executed":True,
            "original_android_bionic_libm_equivalence_not_established":True
        }
        assert calls, "postgraph helper has no direct BL to expected imported math PLT"
        return output

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint438-original-import-abi.json"))
    a=p.parse_args()
    d=inspect(a.elf)
    a.output.write_text(json.dumps(d,indent=2,sort_keys=True)+"\n")
    for call in d["source_original_postgraph_caller_sites"]:
        print("CHECKPOINT438_ORIGINAL_POSTGRAPH_IMPORT_CALL",
              d["original_import_symbol"],call["original_call_pc"])
        for i in call["pre_call_instructions"][-14:]:
            print("SOURCE_ORIGINAL_ABI",i["pc"],i["mnemonic"],i["args"])
    print("CHECKPOINT438_IMPORT_PIN_PASS",d["original_import_symbol"],
          len(d["source_original_postgraph_caller_sites"]))
