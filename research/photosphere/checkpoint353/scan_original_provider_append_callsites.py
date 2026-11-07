#!/usr/bin/env python3
"""Checkpoint353: original ARM64 virtual +0x60 callsite candidates.

Original provider vptr 0x40dc10 +0x60 resolves to 0x3450dc.
Enumerate all original ELF .text LDR [reg,#0x60] instructions
followed by BLR of their loaded destination register (<=4 insns).
A vtable-slot match alone DOES NOT prove the receiver class.
Inspect original nearby estimator+0x70 loads to prove calls
to the concrete provider, and X1 child source receiver provenance.
"""
from __future__ import annotations
import argparse,hashlib,json,re,bisect
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
VTABLE=0x40dc10
APPEND_METHOD=0x3450dc
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint353-append-callsites.json"))
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 with args.elf.open("rb") as fd:
  elf=ELFFile(fd)
  sec=elf.get_section_by_name(".text")
  assert sec is not None
  lo=int(sec["sh_addr"])
  hi=lo+int(sec["sh_size"])
  code=sec.data()
  fdes=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"]))
     for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
 starts=[f[0] for f in fdes]
 def owner(pc):
  i=bisect.bisect_right(starts,pc)-1
  return fdes[i] if i>=0 and fdes[i][0]<=pc<fdes[i][1] else None
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 ins=list(cs.disasm(code,lo))
 assert len(ins)*4==len(code)-len(code)%4
 candidates=[]
 for k,i in enumerate(ins):
  if i.mnemonic!="ldr":continue
  m=re.fullmatch(r"(x\d+), \[(x\d+), #0x60\]",i.op_str)
  if not m:continue
  target=m.group(1)
  if any(q.mnemonic=="blr" and q.op_str==target for q in ins[k+1:k+5]):
   ind=next(q for q in ins[k+1:k+5] if q.mnemonic=="blr" and q.op_str==target)
   own=owner(i.address)
   ctx=[]
   for row in ins[max(0,k-16):min(len(ins),k+10)]:
    ctx.append({"pc":hex(row.address),"op":row.mnemonic,"args":row.op_str})
   provider_member_reads=[row for row in ctx if row["op"]=="ldr" and
     "#0x70" in row["args"]]
   candidate={
    "vtable_slot_load_pc":hex(i.address),
    "indirect_call_pc":hex(ind.address),
    "loaded_target_register":target,
    "function_fde":[hex(own[0]),hex(own[1])] if own else None,
    "proximity_to_estimator_plus_0x70_read":len(provider_member_reads)>0,
    "nearby_potential_estimator_model_provider_reads":provider_member_reads,
    "caller_neighborhood":ctx,
    "receiver_is_concrete_provider_proven":False
   }
   candidates.append(candidate)
   print("CHECKPOINT353_APPEND_CALLSITE_CANDIDATE",hex(i.address),hex(ind.address),
         str(candidate["function_fde"]),"has_estimator_plus70",
         candidate["proximity_to_estimator_plus_0x70_read"])
 source={
  "checkpoint":353,"original_elf_sha256":SHA,
  "original_concrete_provider_append_function":hex(APPEND_METHOD),
  "original_concrete_provider_vtable":hex(VTABLE),
  "original_concrete_provider_append_slot":"0x60",
  "original_source_text_start":hex(lo),
  "original_source_text_end":hex(hi),
  "candidate_count":len(candidates),
  "candidate_virtual_plus_0x60_callsites":candidates,
  "candidate_vtable_match_alone_proves_caller_identity":False
 }
 args.output.write_text(json.dumps(source,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT353_APPEND_CALLSITE_SCAN_PASS",len(candidates))
if __name__=="__main__":main()
