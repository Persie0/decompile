#!/usr/bin/env python3
"""Checkpoint351 original model-provider constructed object 0x343e74.

The source estimator constructor 0x11c86c assigns
estimator+0x70 = BL 0x343d24(estimator+0x80).
Factory 0x343d24 mallocs 0x40, populates temporary vectors
and calls 0x343e74(newobj, vec8, vec36, source).
Trace original 0x343e74's vptr assignment and original
provider model vtable entries; exact relocation checks follow.
Static source only, no real callback implementation executed.
"""
from __future__ import annotations
import argparse,bisect,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TARGETS={
 "concrete_provider_constructor":0x343e74,
 "estimator_provider_config_loader":0x3471d8,
}
def main():
 a=argparse.ArgumentParser()
 a.add_argument("elf",type=Path)
 a.add_argument("--output",type=Path,default=Path("checkpoint351-concrete-provider-constructor.json"))
 args=a.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 with args.elf.open("rb") as fd:
  elf=ELFFile(fd)
  sec=elf.get_section_by_name(".text")
  assert sec is not None
  lo=int(sec["sh_addr"]);hi=lo+int(sec["sh_size"])
  rawtext=sec.data()
  fdes=sorted((int(f["initial_location"]),int(f["initial_location"])+int(f["address_range"]))
   for f in elf.get_dwarf_info().EH_CFI_entries() if isinstance(f,FDE))
 starts=[r[0] for r in fdes]
 def owner(pc):
  i=bisect.bisect_right(starts,pc)-1
  return fdes[i] if i>=0 and fdes[i][0]<=pc<fdes[i][1] else None
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 report=[]
 for name,pc in TARGETS.items():
  fde=owner(pc)
  assert fde is not None,(name,hex(pc))
  start,stop=fde
  assert lo<=start<stop<=hi and stop-start<0x20000
  ins=list(cs.disasm(rawtext[start-lo:stop-lo],start))
  assert len(ins)*4==stop-start
  rows=[{"pc":hex(i.address),"op":i.mnemonic,"args":i.op_str} for i in ins]
  calls=[x for x in rows if x["op"] in ("bl","blr","br")]
  stores=[x for x in rows if x["op"].startswith(("str","stur","stp","stnp"))]
  print("CHECKPOINT351_PROVIDER_IMPL_SOURCE_FDE",name,hex(start),hex(stop),"count",len(rows),"calls",len(calls))
  for row in rows:
   print("CHECKPOINT351_PROVIDER_IMPL_SOURCE_INST",name,row["pc"],row["op"],row["args"])
  report.append({
   "name":name,"source_original_entry_pc":hex(pc),
   "source_original_fde":[hex(start),hex(stop)],
   "source_original_instruction_count":len(ins),
   "source_original_instructions":rows,
   "source_original_calls":calls,
   "source_original_stores":stores,
   "concrete_returned_vtable_relocation_proven":False
  })
 obj={
  "checkpoint":351,"original_elf_sha256":SHA,
  "source_original_estimator_constructor":"0x11c86c",
  "source_original_provider_factory":"0x343d24",
  "source_original_provider_concrete_constructor":"0x343e74",
  "source_original_estimator_model_provider_owner_offset":"0x70",
  "source_original_factory_allocated_object_bytes":64,
  "source_original_runtime_provider_vtable_proven":False,
  "source_original_provider_impl_source_executed":False,
  "targets":report,
 }
 args.output.write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT351_PROVIDER_IMPL_SOURCE_SCAN_PASS",len(report),sum(r["source_original_instruction_count"] for r in report))
if __name__=="__main__":
 main()
