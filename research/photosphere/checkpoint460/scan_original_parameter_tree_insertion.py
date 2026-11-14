#!/usr/bin/env python3
"""Checkpoint460 static source-original first Ceres parameter-tree insertion audit.
Pinned original ELF bytes, no execution or inferred Ceres object creation.
"""
import argparse,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS={
 "first_parameter_tree_insertion":(0x133ddc,0x133fbc),
 "tree_rebalance_helper":(0x110170,0x1103b0),
 "parameter_owner_caller":(0x134854,0x13488c)
}
PINS={
 0x133e48:("mov","w0, #0x30"),
 0x133e4c:("bl","#0x3f19f4"),
 0x133e60:("str","x0, [x24]"),
 0x133e84:("bl","#0x110170"),
 0x133e8c:("add","x8, x8, #1"),
 0x133e90:("str","x8, [x19, #0x40]"),
 0x134854:("bl","#0x133bd0")
}
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path);p.add_argument("--output",type=Path)
 args=p.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 with args.elf.open("rb") as file:
  elf=ELFFile(file)
  assert elf["e_machine"]=="EM_AARCH64"
  segs=[s for s in elf.iter_segments() if s["p_type"]=="PT_LOAD"]
  for start,end in WINDOWS.values():
   assert any(s["p_offset"]<=start and end<=s["p_offset"]+s["p_filesz"] 
              and s["p_offset"]==s["p_vaddr"] for s in segs),hex(start)
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM);ranges={};decoded={}
 for name,(start,end) in WINDOWS.items():
  instructions=list(cs.disasm(raw[start:end],start))
  assert len(instructions)==(end-start)//4,(name,len(instructions))
  ranges[name]=[{"pc":hex(i.address),"op":i.mnemonic,"args":i.op_str,
    "le_hex":raw[i.address:i.address+4].hex()} for i in instructions]
  decoded.update({i.address:(i.mnemonic,i.op_str) for i in instructions})
 for pc,pin in PINS.items():assert decoded[pc]==pin,(hex(pc),pin,decoded.get(pc))
 result={"checkpoint":460,"original_elf_sha256":SHA,"static_opcode_pins_verified":True,
  "original_native_first_tree_insertion_unexecuted":True,"windows":ranges}
 if args.output:args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
 for name in ranges:
  print("CHECKPOINT460_ORIGINAL_"+name.upper()+"="+json.dumps(ranges[name],separators=(",",":")))
if __name__=="__main__":main()
