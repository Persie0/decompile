#!/usr/bin/env python3
"""Checkpoint346: ELF FDE postgraph optimizer and status-provenance survey.

Audit actual original ARM64 callees appearing in finalizer after
0x11e930 graph call. Full native registration 0xf1d48 is also listed.
Disassembly is STATIC, so no claim of transitive dynamic execution or
that a function storing +0x40 necessarily writes pair status (pointer
type must be proven separately). No original Ceres or images execute.
"""
from __future__ import annotations
import argparse, bisect, hashlib, json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TARGETS={
 "postgraph_finalize_helper":0x11ccfc,
 "postgraph_model_solver":0x122fcc,
 "postgraph_pose_context":0x128780,
 "postgraph_conditioning":0x123334,
 "auxiliary_cleanup":0xf1728,
 "registration_entry":0xf1d48,
 "graph_entry":0x3172a4,
}
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint346-targeted-postgraph-callees.json"))
 a=p.parse_args()
 raw=a.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 with a.elf.open("rb") as fd:
  elf=ELFFile(fd)
  fdes=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"]))
     for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
 starts=[p[0] for p in fdes]
 def owner(pc):
  idx=bisect.bisect_right(starts,pc)-1
  if idx>=0 and fdes[idx][0]<=pc<fdes[idx][1]:return fdes[idx]
  return None
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 rows=[]
 for name,pc in TARGETS.items():
  reg=owner(pc)
  assert reg is not None and reg[0]==pc and 0<reg[1]-reg[0]<0x20000,(name,reg)
  start,end=reg
  decoded=list(cs.disasm(raw[start:end],start))
  assert len(decoded)*4==end-start,(name,start,end,len(decoded))
  inst=[{"pc":hex(i.address),"op":i.mnemonic,"args":i.op_str,
         "original_word_hex":raw[i.address:i.address+4].hex()} for i in decoded]
  calls=[r for r in inst if r["op"] in ("bl","blr","br")]
  stores=[r for r in inst if r["op"].startswith(("str","stur","stp"))]
  statuslike=[r for r in stores if any(k in r["args"] for k in
             ("#0x40","#0x44","#0x48","#0x24","#0x1c"))]
  print("CHECKPOINT346_CALLEE_FDE",name,hex(start),hex(end),
        "instructions",len(inst),"calls",len(calls),"stores",len(stores),
        "status_offset_candidate_stores",len(statuslike))
  for r in calls:
   print("CHECKPOINT346_CALLEE_CALL",name,r["pc"],r["op"],r["args"])
  for r in statuslike:
   print("CHECKPOINT346_POTENTIAL_FIELD_WRITE",name,r["pc"],r["op"],r["args"])
  rows.append({"name":name,"start":hex(start),"end":hex(end),
               "original_instructions":inst,
               "calls":calls,"memory_stores":stores,
               "potential_status_offset_writes_not_proven_pair_records":statuslike})
 result={"checkpoint":346,"original_elf_sha256":SHA,
         "source_original_static_disassembly_only":True,
         "source_original_optimizer_function_executed":False,
         "source_original_pair_status_zero_mutation_proven":False,
         "functions":rows}
 a.output.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT346_POSTGRAPH_CALLEE_SCAN_PASS",len(rows),sum(len(x["original_instructions"]) for x in rows))
if __name__=="__main__":
 main()
