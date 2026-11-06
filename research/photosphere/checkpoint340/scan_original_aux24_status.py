#!/usr/bin/env python3
"""Checkpoint340 original ARM64 source static map for pair status and aux24.

Disassemble all of original 0x124880–0x124adc (151 ARM64 instructions)
and source graph-status + selected-winner bytes from 0x317920–0x3179e0,
plus estimator finalizer 0x11e87c–0x11ec84 and camera-update
0x11ec84–0x11eef4. Do not claim execution by disassembly alone.
"""
import argparse,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TARGETS={
 "aux24_assignment":(0x124880,0x124adc),
 "aux24_existing_record_assign":(0x124adc,0x124e14),
 "aux24_record_copy_constructor":(0x124e14,0x12512c),
 "source_graph_winner_and_status_writer":(0x317920,0x3179e0),
 "original_full_graph_group_implementation":(0x3172a4,0x317b28),
 "original_alignment_finalizer":(0x11e87c,0x11ec84),
 "original_camera_update":(0x11ec84,0x11eef4),
}
def main():
 p=argparse.ArgumentParser();p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint340-original-source-map.json"))
 a=p.parse_args();raw=a.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 d=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 rows=[]
 for name,(begin,end) in TARGETS.items():
  ins=list(d.disasm(raw[begin:end],begin))
  assert len(ins)*4==end-begin
  data=[{"pc":hex(i.address),"mnemonic":i.mnemonic,"operand":i.op_str,
     "original_opcode_hex":raw[i.address:i.address+4].hex()} for i in ins]
  calls=[x for x in data if x["mnemonic"] in ("bl","blr","br")]
  rows.append({"name":name,"source_range":[hex(begin),hex(end)],
    "instruction_count":len(ins),"original_instructions":data,"calls":calls})
  print("CHECKPOINT340_FDE",name,hex(begin),hex(end),len(ins))
  for x in data:
   if name in ("aux24_assignment","aux24_existing_record_assign","aux24_record_copy_constructor") or name=="source_graph_winner_and_status_writer" or (
      x["mnemonic"] in ("bl","blr","br") or any(z in x["operand"] for z in
         ("#0xf8","#0x40","#0x24","#0x50","#0x58","#0x60","#0x270","#0x110"))):
    print("CHECKPOINT340_ARM64",name,x["pc"],x["mnemonic"],x["operand"])
 assert len(rows)==7
 report={"checkpoint":340,"original_elf_sha256":SHA,
  "original_static_disassembly_only":True,"source_record_mutation_join_executed":False,
  "source_aux24_copy_executed":False,"source_functions":rows}
 a.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT340_STATIC_SOURCE_PASS 7")
if __name__=="__main__":main()
