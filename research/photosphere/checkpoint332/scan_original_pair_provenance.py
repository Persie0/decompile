#!/usr/bin/env python3
"""Checkpoint332 original FOV pair-record input/source ownership survey.

Resolve exact source-original instruction paths in the pinned GCam 8.8
ELF: 0xf0fc8 registration→collector, 0x318770 selector, estimator
finalize +0x40 / camera update +0x48 and model vtable getters.

This is a *static* provenance survey. Does not execute producer/Ceres.
"""
import argparse,hashlib,json,bisect
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TARGETS={
 "estimator_fov_invocation":(0xf0fc8,0xf1344,[(0xf0fc8,0xf1178)]),
 "registration_producer":(0xf1d48,0xf213c,[(0xf1d48,0xf1f10),(0xf1f50,0xf206c)]),
 "pair_record_collector":(0x318770,0x318990,[(0x318770,0x3188d0)]),
 "alignment_finalize":(0x11e87c,0x11ec84,[(0x11e87c,0x11e974),(0x11ebc8,0x11ec50)]),
 "alignment_camera_update":(0x11ec84,0x11eef4,[(0x11ec84,0x11edcc)]),
}
def main():
 p=argparse.ArgumentParser();p.add_argument("elf",type=Path);p.add_argument("--output",type=Path,default=Path("checkpoint332-original-provenance.json"));a=p.parse_args()
 b=a.elf.read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
 with a.elf.open("rb") as fp:
  e=ELFFile(fp)
  ranges=sorted((int(f["initial_location"]),int(f["initial_location"])+int(f["address_range"])) for f in e.get_dwarf_info().EH_CFI_entries() if isinstance(f,FDE))
 starts=[r[0] for r in ranges]
 def owner(pc):
  index=bisect.bisect_right(starts,pc)-1
  return ranges[index] if index>=0 and pc<ranges[index][1] else None
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 items=[]
 for name,(begin,end,windows) in TARGETS.items():
  assert owner(begin)==(begin,end),(name,owner(begin))
  seq=list(cs.disasm(b[begin:end],begin))
  assert len(seq)*4==end-begin
  item={"name":name,"fde":[hex(begin),hex(end)],"total_source_instructions":len(seq),"windows":[]}
  print("SOURCE_FDE",name,hex(begin),hex(end),len(seq))
  for start,stop in windows:
   sub=[{"pc":hex(i.address),"mnemonic":i.mnemonic,"operand":i.op_str,"word":b[i.address:i.address+4].hex()} for i in seq if start<=i.address<stop]
   item["windows"].append({"start":hex(start),"end":hex(stop),"original_instructions":sub})
   print("SOURCE_WINDOW",name,hex(start),hex(stop))
   for x in sub:print("ORIGINAL",name,x["pc"],x["mnemonic"],x["operand"])
  items.append(item)
 d={"checkpoint":332,"elf_sha256":SHA,"original_disassembly_only":True,"original_pair_producer_executed":False,"functions":items}
 a.output.write_text(json.dumps(d,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT332_ORIGINAL_PROVENANCE_SURVEY_PASS",len(items))
if __name__=="__main__":main()
