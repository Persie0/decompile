#!/usr/bin/env python3
"""Checkpoint346 source-original finalizer/registration static source survey.

This is an exact SHA-pinned original ARM64 instruction survey, not an
assumed optimizer implementation. It includes the WHOLE remaining finalizer
0x11e934..0x11ec84, registration 0xf1d48..0xf213c, and finalizer's
native graph caller context. It reports all direct BL/BLR/BR, instructions
using pair/status offsets and the control flow in their own original words.

Machine-code executable source must not be conflated with C++ algorithm
behavior: the dynamic bounded probes separately prove the executed path.
"""
from __future__ import annotations
import argparse,hashlib,json,struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
REGIONS={
  "finalizer_after_original_graph_return":(0x11e934,0x11ec84),
  "finalizer_original_graph_call_context":(0x11e8fc,0x11e950),
  "original_registration_entry_and_status_owner":(0xf1d48,0xf213c),
  "original_auxiliary_vector_copier_helper":(0x124098,0x1242a0),
  "original_camera_update":(0x11ec84,0x11eef4),
}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint346-finalizer-static.json"))
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 report=[]
 for name,(start,stop) in REGIONS.items():
  assert stop>start and (stop-start)%4==0
  original=raw[start:stop]
  insns=list(cs.disasm(original,start))
  assert len(insns)==(stop-start)//4,(name,len(insns),stop-start)
  rows=[{"pc":hex(i.address),"op":i.mnemonic,"args":i.op_str,
         "opcode":original[i.address-start:i.address-start+4].hex()} for i in insns]
  calls=[r for r in rows if r["op"] in ("bl","blr","br")]
  stores=[r for r in rows if r["op"].startswith(("str","stur","stp"))]
  relevant=[r for r in rows if r["op"] in ("bl","blr","br") or
          any(k in r["args"] for k in
              ("#0x40","#0xf8","#0x110","#0x128","#0x140",
               "#0x158","#0x170","#0x188","#0x270",
               "#0x48","#0x60","#0x78","#0x90"))]
  print("CHECKPOINT346_REGION",name,hex(start),hex(stop),
        "instructions",len(rows),"calls",len(calls),"stores",len(stores))
  for r in rows:
   print("CHECKPOINT346_INST",name,r["pc"],r["op"],r["args"])
  report.append({"name":name,"start_pc":hex(start),"stop_pc":hex(stop),
                 "original_instruction_count":len(rows),
                 "original_instructions":rows,"source_direct_and_indirect_calls":calls,
                 "source_memory_stores":stores,"highlighted_instructions":relevant})
 pins={
  0x11e91c:("cbz","w0, #0x11eaa4"),
  0x11e920:("add","x22, x19, #0xf8"),
  0x11e928:("fmov","s0, #10.00000000"),
  0x11e92c:("mov","x0, x22"),
  0x11e930:("bl","#0x3172a4"),
  0x11ec10:("ldp","x1, x2, [x19, #0xf8]"),
  0x11ec14:("bl","#0x124098"),
 }
 for pc,exp in pins.items():
  got=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(got)==1 and (got[0].mnemonic,got[0].op_str)==exp,(hex(pc),exp,got)
 result={"checkpoint":346,"original_elf_sha256":SHA,
         "survey_unmodified_original_source_only":True,
         "original_ceres_optimization_source_executed":False,
         "original_device_camera_source_executed":False,
         "opcode_pins":len(pins),
         "original_regions":report}
 args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT346_STATIC_SOURCE_PASS",len(report),sum(r["original_instruction_count"] for r in report),len(pins))
if __name__=="__main__":main()
