#!/usr/bin/env python3
"""Checkpoint333 native candidate 128-byte input record producer disassembly.

Resolve source-original finalizer call 0x11e930→0x3172a4, model getter
slot +0x20, and 128-byte pair helper paths. NO execution claimed.
"""
import argparse,bisect,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE
from elftools.elf.relocation import RelocationSection
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TARGETS={"finalize_original":0x11e87c,
         "candidate_pair_record_helper":0x3172a4,
         "finalize_member":0x11ccfc,
         "original_assembly_helper":0x123334,
         "finalizer_cleanup":0xf1728,
         "model_factory":0x11c86c,
         "model_vptr_0x20":0x11cee0}
def main():
 p=argparse.ArgumentParser();p.add_argument("elf",type=Path);p.add_argument("--output",type=Path,default=Path("checkpoint333-pair-writer-candidate.json"));a=p.parse_args()
 b=a.elf.read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
 with a.elf.open("rb") as f:
  elf=ELFFile(f)
  spans=sorted((int(d["initial_location"]),int(d["initial_location"])+int(d["address_range"])) for d in elf.get_dwarf_info().EH_CFI_entries() if isinstance(d,FDE))
  relocs={}
  for sec in elf.iter_sections():
   if isinstance(sec,RelocationSection):
    for r in sec.iter_relocations():
     off=int(r["r_offset"])
     if 0x3fdca0<=off<=0x3fdd38:
      relocs[hex(off)]={"type":int(r["r_info_type"]),"addend":int(r["r_addend"]) if r.is_RELA() else None}
 starts=[s[0] for s in spans]
 def owner(pc):
  i=bisect.bisect_right(starts,pc)-1
  return spans[i] if i>=0 and pc<spans[i][1] else None
 decoder=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 results={}
 for name,pc in TARGETS.items():
  span=owner(pc)
  if not span: 
   print("CHECKPOINT333_NO_FDE",name,hex(pc));continue
  assert span[1]-span[0]<=0x5000,(name,span)
  ins=list(decoder.disasm(b[span[0]:span[1]],span[0]))
  assert 4*len(ins)==span[1]-span[0]
  rows=[{"pc":hex(i.address),"mnemonic":i.mnemonic,"operand":i.op_str,"word":b[i.address:i.address+4].hex()} for i in ins]
  results[name]={"fde":list(map(hex,span)),"instruction_count":len(ins),"instructions":rows}
  print("CHECKPOINT333_CANDIDATE",name,*map(hex,span),len(ins))
  for i in ins:
   if name in ("candidate_pair_record_helper","model_vptr_0x20") or (
       name=="finalize_original" and i.address<0x11e9b0) or (
       name=="finalize_member" and (i.address<pc+0xb0 or i.mnemonic in ("bl","blr"))) or (
       name in ("original_assembly_helper","finalizer_cleanup") and i.mnemonic in ("bl","blr","ret","str","stp","stur")
   ):
    print("CHECKPOINT333_INST",name,hex(i.address),i.mnemonic,i.op_str)
 for slot in [0x10,0x18,0x20,0x28,0x30,0x40,0x48,0x50]:
  print("CHECKPOINT333_VTABLE",hex(slot),relocs.get(hex(0x3fdca0+slot)))
 a.output.write_text(json.dumps({"checkpoint":333,"sha256":SHA,"static_only":True,"native_pair_source_writer_unverified":True,
 "functions":results,"vptr_relocations":relocs},indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT333_CANDIDATE_SCAN_PASS",len(results))
if __name__=="__main__":main()
