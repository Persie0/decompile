#!/usr/bin/env python3
"""Checkpoint459: original GCam first Ceres parameter-owner entry inventory.

Static SHA-gated ARM64 bytes only; no execution or object layout inferred.
"""
import argparse,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
ELF_SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS={
    "parameter_owner_entry":(0x133bd0,0x133f10),
    "first_registration_caller":(0x134840,0x134a10),
}
PINS={0x134854:("bl","#0x133bd0")}
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("elf",type=Path)
    ap.add_argument("--output",type=Path)
    args=ap.parse_args()
    raw=args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==ELF_SHA
    with args.elf.open("rb") as stream:
        elf=ELFFile(stream)
        assert elf["e_machine"]=="EM_AARCH64"
        segs=[s for s in elf.iter_segments() if s["p_type"]=="PT_LOAD"]
        for a,b in WINDOWS.values():
            assert any(s["p_offset"]<=a and b<=s["p_offset"]+s["p_filesz"]
                       and s["p_offset"]==s["p_vaddr"] for s in segs),hex(a)
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    rows={};opcode={}
    for name,(a,b) in WINDOWS.items():
        ins=list(cs.disasm(raw[a:b],a))
        assert len(ins)==(b-a)//4,(name,len(ins))
        rows[name]=[{"pc":hex(i.address),"mnemonic":i.mnemonic,"operands":i.op_str,
                     "le_hex":raw[i.address:i.address+4].hex()} for i in ins]
        opcode.update({i.address:(i.mnemonic,i.op_str) for i in ins})
    for pc,pin in PINS.items():assert opcode[pc]==pin,(hex(pc),pin,opcode[pc])
    result={"checkpoint":459,"original_elf_sha256":ELF_SHA,
      "first_native_parameter_owner_entry":"0x133bd0",
      "original_source_first_parameter_lookup_unexecuted":True,
      "native_parameter_node_owner_unverified":True,
      "source_opcode_pins_verified":True,"windows":rows}
    if args.output:args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    for name in WINDOWS:
        print("CHECKPOINT459_ORIGINAL_"+name.upper()+"="+json.dumps(rows[name],separators=(",",":")))
if __name__=="__main__":main()
