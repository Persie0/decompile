#!/usr/bin/env python3
"""Checkpoint461 static read-only audit: original Ceres second-pointer overlap helper.

No native execution or helper branch inference; pinned original ARM64 ELF.
"""
import argparse,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS={
    "owner_overlap_calls":(0x133d50,0x133d90),
    "parameter_overlap_helper":(0x134004,0x134194),
}
PINS={
    0x133d68:("bl","#0x134004"),
    0x133d84:("bl","#0x134004"),
}
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("elf",type=Path)
    ap.add_argument("--output",type=Path)
    args=ap.parse_args()
    raw=args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    with args.elf.open("rb") as fh:
        elf=ELFFile(fh)
        assert elf["e_machine"]=="EM_AARCH64"
        segments=[x for x in elf.iter_segments() if x["p_type"]=="PT_LOAD"]
        for lo,hi in WINDOWS.values():
            assert any(x["p_offset"]<=lo and hi<=x["p_offset"]+x["p_filesz"] and
                       x["p_offset"]==x["p_vaddr"] for x in segments)
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM);decoded={};rows={}
    for label,(lo,hi) in WINDOWS.items():
        ins=list(cs.disasm(raw[lo:hi],lo))
        assert len(ins)==(hi-lo)//4
        rows[label]=[{"pc":hex(i.address),"mnemonic":i.mnemonic,
                      "op_str":i.op_str,"hex_le":raw[i.address:i.address+4].hex()} for i in ins]
        decoded.update({i.address:(i.mnemonic,i.op_str) for i in ins})
    for pc,pin in PINS.items():assert decoded[pc]==pin,(hex(pc),pin,decoded.get(pc))
    report={"checkpoint":461,"original_elf_sha256":SHA,
            "source_native_overlap_calls_verified":True,
            "source_original_overlap_helper_executed":False,"windows":rows}
    if args.output:args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    for label,content in rows.items():
        print("CHECKPOINT461_ORIGINAL_"+label.upper()+"="+json.dumps(content,separators=(",",":")))
if __name__=="__main__":
    main()
