#!/usr/bin/env python3
"""Checkpoint325 source-original FOV estimator 0xf0fc8 instruction/control-flow survey.

Use only SHA-pinned original GCam 8.8.225 ARM64 ELF. Disassemble the
unmodified estimator unwind owner, call targets, pair-result accesses,
and branch targets; no runtime behavior is inferred from the scan alone.
"""
from pathlib import Path
import argparse,bisect,hashlib,json
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0xf0fc8
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint325-original-attempt-scan.json"))
 args=p.parse_args()
 data=args.elf.read_bytes()
 assert hashlib.sha256(data).hexdigest()==SHA
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 from elftools.elf.elffile import ELFFile
 from elftools.dwarf.callframe import FDE
 with args.elf.open("rb") as f:
  elf=ELFFile(f)
  frames=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"])) for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
 begins=[e[0] for e in frames]
 def owner(pc):
  i=bisect.bisect_right(begins,pc)-1
  return frames[i] if i>=0 and frames[i][1]>pc else None
 boundary=owner(ENTRY)
 assert boundary is not None and boundary[0]==ENTRY,(ENTRY,boundary)
 start,end=boundary
 assert end-start<0x8000
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 ins=list(cs.disasm(data[start:end],start))
 assert len(ins)*4==end-start
 calls=[];branches=[];loads=[];stores=[]
 for i in ins:
  op=i.mnemonic+" "+i.op_str
  if i.mnemonic in ("bl","blr","blraa","blrab"):
   dest=int(i.op_str[1:],16) if i.op_str.startswith("#0x") else None
   calls.append({"pc":hex(i.address),"ins":op,"callee":hex(dest) if dest is not None else None,"callee_owner":[hex(v) for v in owner(dest)] if dest is not None and owner(dest) else None})
  if i.mnemonic.startswith(("b.","cb","tb")) or i.mnemonic in ("b","br","ret"):
   branches.append({"pc":hex(i.address),"ins":op})
  if i.mnemonic.startswith(("ldr","ldp","ldur")):loads.append({"pc":hex(i.address),"ins":op})
  if i.mnemonic.startswith(("str","stp","stur")):stores.append({"pc":hex(i.address),"ins":op})
 report={"checkpoint":325,"original_elf_sha256":SHA,
   "original_estimator_entry":hex(ENTRY),"original_unwind_fde":[hex(start),hex(end)],
   "original_estimator_instruction_count":len(ins),
   "original_calls":calls,"original_branches":branches,
   "original_loads":loads,"original_stores":stores,
   "original_instructions":[{"pc":hex(i.address),"ins":i.mnemonic+" "+i.op_str,"opcode":data[i.address:i.address+4].hex()} for i in ins],
   "original_source_disassembled":True,
   "original_full_registration_executed":False}
 args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT325_ORIGINAL_ESTIMATOR_SCAN",len(ins),len(calls),len(branches),len(frames),hex(start),hex(end))
 for i in ins:print("ASM",hex(i.address),i.mnemonic,i.op_str)
 for c in calls:print("CALL",json.dumps(c,sort_keys=True))
if __name__=="__main__":main()
