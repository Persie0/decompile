#!/usr/bin/env python3
"""Checkpoint321: original native logger output path and global threshold provenance.

Disassembles original GCam 8.8.225 liblightcycle.so hash-pinned ELF:
 - output helper 0x3b8144, preparation helper 0x3b67cc
 - logger threshold page 0x42d000, offset 0x854
 - all ADRP references into threshold page and adjacent effective addresses
 - original sections / segment file bytes for the threshold global.
Static source evidence only: an ADRP/ADD reference is not proof of a write.
"""
import argparse, bisect, hashlib, json
from pathlib import Path

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
HELPERS=(0x3b8144,0x3b67cc,0x3b87f4)
TARGET=0x42d854
PAGE=TARGET&~0xfff

def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint321-output-threshold-scan.json"))
    args=p.parse_args()
    blob=args.elf.read_bytes()
    assert hashlib.sha256(blob).hexdigest()==SHA
    from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
    from elftools.elf.elffile import ELFFile
    from elftools.dwarf.callframe import FDE
    with args.elf.open("rb") as f:
        elf=ELFFile(f)
        t=elf.get_section_by_name(".text")
        text_start,text_size=int(t["sh_addr"]),int(t["sh_size"])
        text_bytes=t.data()
        frames=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"])) for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
        symbol_sections=[{"name":sec.name,"vaddr":hex(int(sec["sh_addr"])),"size":int(sec["sh_size"]),"type":str(sec["sh_type"])}
            for sec in elf.iter_sections() if int(sec["sh_addr"])<=TARGET<int(sec["sh_addr"])+int(sec["sh_size"])]
        segments=[]
        for seg in elf.iter_segments():
            if seg["p_type"]!="PT_LOAD":continue
            start,end=int(seg["p_vaddr"]),int(seg["p_vaddr"])+int(seg["p_memsz"])
            if start<=TARGET<end:
                off=TARGET-start
                data_bytes=blob[int(seg["p_offset"])+off:int(seg["p_offset"])+off+4] if off+4<=int(seg["p_filesz"]) else None
                segments.append({"vaddr":hex(start),"file_size":int(seg["p_filesz"]),"mem_size":int(seg["p_memsz"]),
                    "threshold_file_backed":data_bytes is not None,
                    "initial_file_backed_bytes":data_bytes.hex() if data_bytes is not None else None})
        plt=elf.get_section_by_name(".plt")
        rel=elf.get_section_by_name(".rela.plt")
        symtab=elf.get_section(int(rel["sh_link"]))
        imports={int(plt["sh_addr"])+0x20+i*0x10:symtab.get_symbol(re["r_info_sym"]).name
                 for i,re in enumerate(rel.iter_relocations())}
    starts=[x[0] for x in frames]
    def owner(pc):
        i=bisect.bisect_right(starts,pc)-1
        return frames[i] if i>=0 and frames[i][1]>pc else None
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    source_inst=list(cs.disasm(text_bytes,text_start))
    assert len(source_inst)*4==text_size,("original .text not all source ARM64",len(source_inst),text_size)
    by_addr={i.address:i for i in source_inst}
    helpers=[]
    for pc in HELPERS:
        bounds=owner(pc)
        assert bounds and bounds[0]==pc,(hex(pc),bounds)
        a,b=bounds
        assert b-a<=0x9000,(hex(pc),a,b)
        instructions=[by_addr[x] for x in range(a,b,4)]
        calls=[]
        for inst in instructions:
            if inst.mnemonic in ("bl","blr"):
                dest=int(inst.op_str[1:],16) if inst.op_str.startswith("#0x") else None
                calls.append({"pc":hex(inst.address),"mnemonic":inst.mnemonic,
                    "target":hex(dest) if dest else None,
                    "import_name":imports.get(dest),
                    "target_owner":[hex(z) for z in owner(dest)] if dest is not None and owner(dest) else None})
        helpers.append({"entry":hex(pc),"unwind_owner":[hex(a),hex(b)],
             "original_instruction_count":len(instructions),
             "original_call_sites":calls,
             "original_entry_instructions":[{"pc":hex(x.address),"ins":x.mnemonic+" "+x.op_str} for x in instructions[:80]],
             "original_tail_instructions":[{"pc":hex(x.address),"ins":x.mnemonic+" "+x.op_str} for x in instructions[-50:]],
             "original_instruction_listing":[{"pc":hex(x.address),"ins":x.mnemonic+" "+x.op_str} for x in instructions]})
    # Grounded page references: ADRP always resolves page, but destination
    # effective address requires later ADD and sound register provenance.
    adrp=[i for i in source_inst if i.mnemonic=="adrp" and i.op_str.endswith("#0x42d000")]
    references=[]
    for x in adrp:
        window=[by_addr[a] for a in range(x.address,min(text_start+text_size,x.address+0x50),4)]
        references.append({"pc":hex(x.address),"function_owner":[hex(z) for z in owner(x.address)] if owner(x.address) else None,
          "original_source_window":[{"pc":hex(z.address),"ins":z.mnemonic+" "+z.op_str} for z in window]})
    report={"checkpoint":321,"original_elf_sha256":SHA,
       "original_text_instruction_count":len(source_inst),
       "original_unwind_fde_count":len(frames),
       "original_threshold_global_va":hex(TARGET),
       "original_threshold_page_adrp_reference_count":len(references),
       "original_threshold_page_references":references,
       "original_threshold_section_membership":symbol_sections,
       "original_threshold_segment_membership":segments,
       "original_output_helpers":helpers,
       "original_static_source_scanned":True,
       "original_output_helper_executed":False,
       "original_threshold_initial_value_measured_on_device":False}
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT321_ORIGINAL_OUTPUT_THRESHOLD_SCAN",len(source_inst),len(frames),len(references),len(helpers))
    for f in helpers:
        print("HELPER",f["entry"],f["unwind_owner"],f["original_instruction_count"],"CALLS",json.dumps(f["original_call_sites"]))
        for item in f["original_instruction_listing"][:80]:
            print("DISASM",f["entry"],item["pc"],item["ins"])
    print("GLOBAL",json.dumps(symbol_sections),json.dumps(segments))
    for ref in references:
        print("PAGE_REF",ref["pc"],ref["function_owner"],"|","; ".join(z["ins"] for z in ref["original_source_window"][:10]))
if __name__=="__main__":
    main()
