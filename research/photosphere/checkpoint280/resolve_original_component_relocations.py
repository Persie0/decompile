#!/usr/bin/env python3
"""Checkpoint280: distinguish relocation addends from native vtable addresses.

The checkpoint279 raw-file qword hit at 0x62a8 could reside inside .rela.dyn
rather than at the final C++ table slot. Resolve ELF relocation records,
r_offset owner sections and adjacent relocated function-pointer entries.
Only original ELF bytes are read. This does not execute the graph query.
"""
import json
import struct
import sys
from pathlib import Path
from elftools.elf.elffile import ELFFile

ELF=Path(sys.argv[1] if len(sys.argv)>1 else "original.so")
TARGETS={
    0x11ef24:"largest_component_eligibility",
    0x11e3e4:"image_removal_cache_invalidation",
    0x1252d4:"component_builder",
    0x122dbc:"native_add_neighbor",
}
RAW_OFFSETS=(0x62a8,0x61e8)

def main():
    with ELF.open("rb") as handle:
        elf=ELFFile(handle)
        raw=ELF.read_bytes()
        sections=list(elf.iter_sections())
        segments=list(elf.iter_segments())
        def file_section(offset):
            return [s.name for s in sections if s["sh_offset"]<=offset<s["sh_offset"]+s["sh_size"]]
        def virtual_section(va):
            return [s.name for s in sections if s["sh_addr"]<=va<s["sh_addr"]+s["sh_size"]]
        def va_file_offset(va):
            for seg in segments:
                if seg["p_type"]=="PT_LOAD" and seg["p_vaddr"]<=va<seg["p_vaddr"]+seg["p_filesz"]:
                    return int(seg["p_offset"]+(va-seg["p_vaddr"]))
            return None
        relocations=[]
        for sec in sections:
            if sec["sh_type"]!="SHT_RELA":
                continue
            for index,reloc in enumerate(sec.iter_relocations()):
                item={
                    "rela_section":sec.name,
                    "relocation_record_file_offset":int(sec["sh_offset"]+index*sec["sh_entsize"]),
                    "record_index":index,
                    "r_offset":int(reloc["r_offset"]),
                    "r_info_type":int(reloc["r_info_type"]),
                    "r_addend":int(reloc["r_addend"]),
                }
                relocations.append(item)
        qword_hits=[]
        for off in RAW_OFFSETS:
            needle=struct.unpack_from("<Q",raw,off)[0]
            matching=[]
            for r in relocations:
                start=r["relocation_record_file_offset"]
                if start<=off<start+24:
                    matching.append({
                        **r,
                        "position_within_relocation_entry":off-start,
                        "r_offset_virtual_section":virtual_section(r["r_offset"]),
                        "r_offset_raw_file_offset":va_file_offset(r["r_offset"]),
                    })
            item={
                "raw_file_offset":off,
                "raw_qword_unsigned":needle,
                "raw_qword_hex":hex(needle),
                "file_sections":file_section(off),
                "containing_relocation_records":matching,
            }
            qword_hits.append(item)
            print("CHECKPOINT280_RAW_QWORD",
                hex(off),hex(needle),"sections",item["file_sections"],
                "relocations",matching,flush=True)
        target_relocs={}
        for target,label in TARGETS.items():
            owners=[]
            for r in relocations:
                if r["r_addend"]!=target:
                    continue
                va=r["r_offset"]
                related=sorted([
                    {"target_va":rr["r_offset"],
                     "r_addend":rr["r_addend"],
                     "r_info_type":rr["r_info_type"],
                     "distance_from_slot":rr["r_offset"]-va}
                    for rr in relocations if abs(rr["r_offset"]-va)<=0x90
                    and rr["r_info_type"]==r["r_info_type"]
                ],key=lambda x:x["target_va"])
                owners.append({
                    **r,
                    "relocation_target_section":virtual_section(va),
                    "relocation_target_file_offset":va_file_offset(va),
                    "adjacent_relocation_slots":related,
                })
            target_relocs[hex(target)]={"label":label,"records":owners}
            print("CHECKPOINT280_ACTUAL_RELOCATIONS",
                  hex(target),label,"count",len(owners),
                  json.dumps(owners,separators=(",",":")),flush=True)
        assert any(r["r_addend"]==0x11ef24 for r in relocations),(
            "original native eligibility pointer relocation not found")
        report={
            "original_elf_sha256":"878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1",
            "binary_file":ELF.name,
            "qword_hits":qword_hits,
            "actual_relocation_targets":target_relocs,
            "total_original_relocation_records":len(relocations),
            "interpretation_limited_to_original_elf_relocations":True,
            "native_eligibility_caller_still_unverified":True,
        }
        Path("checkpoint280-relocations.json").write_text(json.dumps(report,indent=2)+"\n")
        print("CHECKPOINT280_RELOCATION_RESOLUTION_PASSED",flush=True)
if __name__=="__main__":
    main()
