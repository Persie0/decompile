#!/usr/bin/env python3
"""Checkpoint326 original FOV registration producer and vector collector scan.

Disassemble both exact SHA-pinned GCam 8.8.225 native functions using
the ELF's .eh_frame function boundaries, track direct call ownership and
all conditional transfers; source scan is NOT original execution.
"""
import argparse,bisect,hashlib,json
from pathlib import Path
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TARGETS={"registration_producer":0xf1d48,"pair_record_collector":0x318770}
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint326-original-functions.json"))
 args=p.parse_args()
 binary=args.elf.read_bytes()
 assert hashlib.sha256(binary).hexdigest()==SHA
 from elftools.elf.elffile import ELFFile
 from elftools.dwarf.callframe import FDE
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 with args.elf.open("rb") as f:
  elf=ELFFile(f)
  fdes=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"])) for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
 starts=[x[0] for x in fdes]
 def owner(pc):
  i=bisect.bisect_right(starts,pc)-1
  return fdes[i] if i>=0 and pc<fdes[i][1] else None
 decoder=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 functions=[]
 for name,entry in TARGETS.items():
  bounds=owner(entry)
  assert bounds and bounds[0]==entry and bounds[1]-bounds[0]<0x4000,(name,bounds)
  begin,end=bounds
  instructions=list(decoder.disasm(binary[begin:end],begin))
  assert 4*len(instructions)==end-begin,(name,bounds)
  calls=[];branches=[];return_sites=[]
  for ins in instructions:
   if ins.mnemonic in ("bl","blr"):
    dest=int(ins.op_str[1:],16) if ins.op_str.startswith("#0x") else None
    calls.append({"pc":hex(ins.address),"ins":ins.mnemonic+" "+ins.op_str,
      "target":hex(dest) if dest else None,
      "callee_fde":[hex(x) for x in owner(dest)] if dest is not None and owner(dest) else None})
   if ins.mnemonic.startswith(("b.","tb","cb")) or ins.mnemonic in ("b","br"):
    branches.append({"pc":hex(ins.address),"ins":ins.mnemonic+" "+ins.op_str})
   if ins.mnemonic in ("ret","br","brk"):
    return_sites.append({"pc":hex(ins.address),"ins":ins.mnemonic+" "+ins.op_str})
  functions.append({"name":name,"entry":hex(entry),"original_function_fde":[hex(begin),hex(end)],
    "original_instruction_count":len(instructions),"calls":calls,"branches":branches,"returns":return_sites,
    "instructions":[{"pc":hex(i.address),"ins":i.mnemonic+" "+i.op_str,"bytes":binary[i.address:i.address+4].hex()} for i in instructions]})
 report={"checkpoint":326,"original_elf_sha256":SHA,"original_unwind_fde_count":len(fdes),
   "original_source_disassembled":True,"original_source_executed":False,"functions":functions}
 args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT326_ORIGINAL_PRODUCER_COLLECTOR_SCAN",len(functions),sum(f["original_instruction_count"] for f in functions),sum(len(f["calls"]) for f in functions))
 for f in functions:
  print("FUNCTION",f["name"],f["original_function_fde"],f["original_instruction_count"])
  for x in f["instructions"]:print("ASM",f["name"],x["pc"],x["ins"])
  for x in f["calls"]:print("CALL",f["name"],x["pc"],x["ins"],x["callee_fde"])
if __name__=="__main__":main()
