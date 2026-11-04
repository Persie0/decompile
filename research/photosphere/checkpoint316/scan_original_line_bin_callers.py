#!/usr/bin/env python3
"""Checkpoint316: discover all DIRECT original ARM64 BL references to line-bin helper.

This intentionally establishes only statically encoded callsites, never
claims that indirect BLR callers are absent or that a call executes.
"""
import argparse
import bisect
import hashlib
import json
from pathlib import Path

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TARGET = 0x3145C8

def analyze(path):
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    from elftools.elf.elffile import ELFFile
    from elftools.dwarf.callframe import FDE

    payload = path.read_bytes()
    assert hashlib.sha256(payload).hexdigest() == SHA, "not original source ELF"
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        section = elf.get_section_by_name(".text")
        assert section is not None
        start, size, offset = (int(section[key]) for key in
                               ("sh_addr", "sh_size", "sh_offset"))
        assert start == offset == 0xED630
        data = payload[offset:offset+size]
        frames = sorted((int(entry["initial_location"]),
                         int(entry["initial_location"])+int(entry["address_range"]))
                        for entry in elf.get_dwarf_info().EH_CFI_entries()
                        if isinstance(entry,FDE))
    starts = [a for a,_ in frames]
    md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    instructions=list(md.disasm(data,start))
    assert len(instructions)*4==size, ("unexpected code decode gap",size,len(instructions))
    callers=[]
    for ins in instructions:
        if ins.mnemonic!="bl" or ins.op_str!=f"#0x{TARGET:x}":
            continue
        idx=bisect.bisect_right(starts,ins.address)-1
        owner=frames[idx] if idx>=0 and frames[idx][1]>ins.address else None
        relative=ins.address-start
        lo=max(0,relative-48*4)
        hi=min(size,relative+24*4)
        vicinity=[{"pc":hex(x.address),"instruction":x.mnemonic+" "+x.op_str}
                  for x in md.disasm(data[lo:hi],start+lo)]
        callers.append({
            "original_bl_pc":hex(ins.address),
            "original_bl_opcode_le":payload[ins.address:ins.address+4].hex(),
            "original_target":hex(TARGET),
            "original_fde_owner":[hex(owner[0]),hex(owner[1])] if owner else None,
            "neighborhood":vicinity,
        })
    return {
        "checkpoint":316,
        "original_elf_sha256":SHA,
        "original_helper_entry":hex(TARGET),
        "original_text_start":hex(start),
        "original_text_end":hex(start+size),
        "original_text_instructions":len(instructions),
        "original_unwind_fdes":len(frames),
        "direct_bl_callsite_count":len(callers),
        "scope":"direct BL to helper only; no indirect call proof or runtime execution",
        "direct_callsites":callers,
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint316-original-caller-provenance.json"))
    args=p.parse_args()
    result=analyze(args.elf)
    args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT316_ORIGINAL_DIRECT_CALLERS",result["direct_bl_callsite_count"],
          result["original_text_instructions"],result["original_unwind_fdes"])
    for call in result["direct_callsites"]:
        print("CALLSITE",call["original_bl_pc"],call["original_fde_owner"],
              "opcode",call["original_bl_opcode_le"])
        for row in call["neighborhood"]:
            print(row["pc"],row["instruction"])

if __name__=="__main__":
    main()
