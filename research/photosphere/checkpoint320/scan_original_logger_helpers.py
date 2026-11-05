#!/usr/bin/env python3
"""Checkpoint320: identify original nested logger helpers and threshold source.

Static direct disassembly only, no implied runtime return. Distinguish
the integer threshold provider from writer/allocator helper behavior.
"""
import argparse,bisect,hashlib,json
from pathlib import Path
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TARGETS=(0x3b87f4,0x3b67cc,0x3b70b8,0x3b6ce4,0x3b8764,0x3f7670)
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint320-original-nested-callees.json"))
 args=p.parse_args()
 data=args.elf.read_bytes()
 assert hashlib.sha256(data).hexdigest()==SHA
 from elftools.elf.elffile import ELFFile
 from elftools.dwarf.callframe import FDE
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 with args.elf.open("rb") as stream:
  elf=ELFFile(stream)
  fdes=sorted((int(f["initial_location"]),int(f["initial_location"])+int(f["address_range"])) for f in elf.get_dwarf_info().EH_CFI_entries() if isinstance(f,FDE))
 starts=[x[0] for x in fdes]
 dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 rows=[]
 for target in TARGETS:
  i=bisect.bisect_right(starts,target)-1
  owner=fdes[i] if i>=0 and fdes[i][1]>target else None
  length=min((owner[1]-target if owner else 0x100),0x280)
  instructions=list(dis.disasm(data[target:target+length],target))
  entries=[{"pc":hex(x.address),"ins":x.mnemonic+" "+x.op_str} for x in instructions]
  calls=[e for e in entries if e["ins"].startswith(("bl ","blr "))]
  exits=[e for e in entries if e["ins"].startswith(("ret ","brk ","hlt ","svc ","b ")) ]
  rows.append({"original_helper_entry_pc":hex(target),
               "original_unwind_owner":[hex(x) for x in owner] if owner else None,
               "original_disassembled_instructions":len(instructions),
               "original_calls":calls,"original_exits_and_unconditional_branches":exits,
               "original_instructions":entries})
 report={"checkpoint":320,"original_elf_sha256":SHA,
         "original_nested_helper_count":len(rows),
         "original_nested_helper_bodies_disassembled":True,
         "original_nested_helpers_executed":False,
         "original_android_device_executed":False,
         "functions":rows}
 args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT320_ORIGINAL_NESTED_HELPERS_SCANNED",len(rows),sum(x["original_disassembled_instructions"] for x in rows))
 for row in rows:
  print("NESTED",row["original_helper_entry_pc"],"OWNER",row["original_unwind_owner"],"COUNT",row["original_disassembled_instructions"])
  for x in row["original_instructions"][:36]:print("SOURCE",row["original_helper_entry_pc"],x["pc"],x["ins"])
if __name__=="__main__":main()
