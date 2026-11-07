#!/usr/bin/env python3
"""Checkpoint351 source-original estimator+0x70 provider factory 0x343d24.

The constructor FDE at 0x11c86c allocates 0x278 estimator bytes,
initializes graph+0xf8 and zeroes provider+0x70, later:
  0x11cab0 LDR X0,[X19,#0x80]  (owner config)
  0x11cab4 BL  #0x343d24     (provider factory)
  0x11cab8 MOV X8,X0
  0x11cac0 STR X8,[X19,#0x70]
Trace original 0x343d24 factory ELF/FDE and exact return
value construction. Do NOT assert unknown factory's returned vtable
until the native source instruction and relocation are verified.
"""
from __future__ import annotations
import argparse,bisect,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PINS={
  0x11c8c4:("mov","w0, #0x278"),
  0x11c8d8:("mov","x19, x0"),
  0x11c944:("str","xzr, [x19, #0x70]"),
  0x11ca34:("bl","#0x345b14"),
  0x11ca3c:("str","x21, [x19, #0x80]"),
  0x11cab0:("ldr","x0, [x19, #0x80]"),
  0x11cab4:("bl","#0x343d24"),
  0x11cab8:("mov","x8, x0"),
  0x11cabc:("ldr","x0, [x19, #0x70]"),
  0x11cac0:("str","x8, [x19, #0x70]"),
}
TARGETS={
 "estimator_model_provider_factory":0x343d24,
 "estimator_model_provider_source_builder":0x345b14,
 "other_estimator_model_factory_for_plus_0x68":0x303b08,
}
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint351-model-provider-factory.json"))
 a=p.parse_args()
 raw=a.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,expected in PINS.items():
  got=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(got)==1 and (got[0].mnemonic,got[0].op_str)==expected,(hex(pc),expected,got)
 with a.elf.open("rb") as fd:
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
  idx=bisect.bisect_right(starts,pc)-1
  return fdes[idx] if idx>=0 and fdes[idx][0]<=pc<fdes[idx][1] else None
 results=[]
 for name,entry in TARGETS.items():
  r=owner(entry)
  assert r is not None and lo<=r[0]<r[1]<=hi and 0<r[1]-r[0]<=0x30000,(name,r)
  start,end=r
  ins=list(cs.disasm(code[start-lo:end-lo],start))
  assert len(ins)==(end-start)//4,(name,start,end,len(ins))
  rows=[{"pc":hex(i.address),"op":i.mnemonic,"args":i.op_str} for i in ins]
  calls=[x for x in rows if x["op"] in ("bl","blr","br")]
  ret=[x for x in rows if x["op"]=="ret"]
  print("CHECKPOINT351_PROVIDER_FACTORY_FDE",name,hex(start),hex(end),"insns",len(rows),"calls",len(calls))
  for x in rows:
   print("CHECKPOINT351_FACTORY_INST",name,x["pc"],x["op"],x["args"])
  results.append({
   "name":name,"source_original_target_pc":hex(entry),
   "source_original_fde":[hex(start),hex(end)],
   "source_original_insn_count":len(ins),
   "source_original_instructions":rows,"source_original_calls":calls,
   "source_original_returns":ret
  })
 report={
  "checkpoint":351,"original_elf_sha256":SHA,
  "source_original_exact_opcode_pins":len(PINS),
  "original_estimator_allocation_bytes":0x278,
  "source_original_estimator_constructor_pc":"0x11c86c",
  "source_original_model_provider_assignment_pc":"0x11cac0",
  "source_original_model_provider_factory_pc":"0x343d24",
  "source_original_factory_input_owner_member":"estimator+0x80",
  "source_original_factory_output_owner_member":"estimator+0x70",
  "source_original_factory_concrete_returned_vtable_proven":False,
  "source_original_factory_executed":False,
  "other_model_factory_output_owner_member":"estimator+0x68",
  "original_source_targets":results
 }
 a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT351_ORIGINAL_PROVIDER_FACTORY_SOURCE_PASS",len(PINS),len(results),sum(r["source_original_insn_count"] for r in results))
if __name__=="__main__":main()
