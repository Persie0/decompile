#!/usr/bin/env python3
"""Checkpoint339 original AddImage upstream pair-record producer call chain.

Disassemble every original ARM64 instruction in the postlink source
window 0x11dc00..0x11df40, not just filtered STR/BL instructions.
Also decode every instruction of direct callees reached from the same
window which consume the estimator +0xf8 pair-vector or produce an
observation: 0x317038, 0x316e24, 0x3171cc, 0x318ed0,
0x122384, 0x11ccfc.

Source static ONLY. This does not execute the original producer,
numerical optimizer or actual Android camera.
"""
import argparse,bisect,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
DIRECT={
 "last_estimator_pair_accessor":0x317038,
 "source_pair_status_helper":0x316e24,
 "source_pair_record_state_helper":0x3171cc,
 "source_match_position_builder":0x318ed0,
 "source_point_observation_writer":0x122384,
 "source_model_finalize_helper":0x11ccfc,
}
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint339-original-upstream-producer.json"))
 a=p.parse_args()
 raw=a.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 with a.elf.open("rb") as f:
  e=ELFFile(f)
  fdes=sorted((int(x["initial_location"]),int(x["initial_location"])+int(x["address_range"])) for x in e.get_dwarf_info().EH_CFI_entries() if isinstance(x,FDE))
 start=[z[0] for z in fdes]
 def owner(pc):
  i=bisect.bisect_right(start,pc)-1
  return fdes[i] if i>=0 and pc<fdes[i][1] else None
 dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 targets={"addimage_pair_path":(0x11dc00,0x11df40)}
 for name,entry in DIRECT.items():
  region=owner(entry)
  assert region and region[0]==entry and region[1]-region[0]<0x16000,(name,region)
  targets[name]=region
 rows=[]
 for name,(begin,end) in targets.items():
  ins=list(dis.disasm(raw[begin:end],begin))
  assert len(ins)*4==end-begin,(name,begin,end)
  records=[{"pc":hex(i.address),"op":i.mnemonic,"args":i.op_str,
    "original_word":raw[i.address:i.address+4].hex()} for i in ins]
  rows.append({"name":name,"source_window":[hex(begin),hex(end)],
   "source_instructions":len(records),"original_arm64_instructions":records})
  print("CHECKPOINT339_UPSTREAM_FDE",name,hex(begin),hex(end),len(records))
  for r in records:print("CHECKPOINT339_UPSTREAM_INST",name,r["pc"],r["op"],r["args"])
 a.output.write_text(json.dumps({"checkpoint":339,
   "original_elf_sha256":SHA,
   "original_producer_original_instructions_disassembled":True,
   "original_pair_producer_source_executed":False,
   "producer_output_construction_proven":False,
   "functions":rows,
 },indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT339_ORIGINAL_UPSTREAM_SURVEY_PASS",len(rows))
if __name__=="__main__":main()
