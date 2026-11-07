#!/usr/bin/env python3
"""Checkpoint351 inspect original owner-field writer candidate 0x11c86c.

This source-original FDE contains both:
  0x11c944 STR XZR,[X19,#0x70]
  0x11cac0 STR X8, [X19,#0x70]
and also accesses +0x68 and +0x270. Trace X19 / X8
dataflow before calling it an estimator+0x70 model-provider setter.
Do not conflate other same-offset classes or pair nested36.end.
Source static disassembly only; no runtime callback targets proven.
"""
import argparse,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
START=0x11c86c
STOP=0x11ccf4
PINS={
  0x11c944:("str","xzr, [x19, #0x70]"),
  0x11cac0:("str","x8, [x19, #0x70]"),
}
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint351-owner-constructor.json"))
 a=p.parse_args()
 raw=a.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 ins=list(cs.disasm(raw[START:STOP],START))
 assert len(ins)==(STOP-START)//4
 rows=[{"pc":hex(i.address),"op":i.mnemonic,"args":i.op_str,
        "source_original_opcode_word":raw[i.address:i.address+4].hex()} for i in ins]
 for pc,(op,args) in PINS.items():
  d=next(r for r in rows if int(r["pc"],16)==pc)
  assert (d["op"],d["args"])==(op,args),(hex(pc),op,args,d)
 for i in rows:
  print("CHECKPOINT351_OWNER_SOURCE_INST",i["pc"],i["op"],i["args"])
 data={
   "checkpoint":351,"original_elf_sha256":SHA,
   "original_elf_source_fde":[hex(START),hex(STOP)],
   "original_elf_original_instruction_count":len(rows),
   "original_source_opcode_pins":len(PINS),
   "source_original_x19_plus70_zero_store_pc":"0x11c944",
   "source_original_x19_plus70_x8_store_pc":"0x11cac0",
   "estimator_provider_pointer_concrete_class_proven":False,
   "original_x8_source_concrete_vtable_proven":False,
   "full_original_source_instruction_rows":rows,
 }
 a.output.write_text(json.dumps(data,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT351_CANDIDATE_OWNER_FDE_PASS",len(rows),len(PINS))
if __name__=="__main__":
 main()
