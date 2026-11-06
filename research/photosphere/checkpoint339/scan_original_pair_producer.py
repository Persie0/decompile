#!/usr/bin/env python3
"""Checkpoint339 checksum-pinned original ARM64 128-byte producer candidate survey.

No executable source path is claimed here: this decodes the real original
AlignmentEstimator AddImage (0x11d570..0x11e3e4), finalization (0x11e87c),
and candidate append and 28-byte producer helpers, along with exact
+0xf8 ownership operands and 128-byte stride/growth operations.

Track only evidence-backed direct call targets. In particular, image
graph reciprocal link 0x122dbc is not a 128-byte record constructor,
and finalizer copy 0x124098 is not the producer of source records.
"""
from __future__ import annotations
import argparse,bisect,hashlib,json
from pathlib import Path
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TARGETS={
 "addimage":0x11d570,
 "finalizer":0x11e87c,
 "camera_update":0x11ec84,
 "pair_candidate_helper":0x123334,
 "pair_child28_writer":0x122384,
 "pair_graph_mutator":0x3172a4,
 "pair_assignment":0x124098,
 "pair_constructor":0x1246e8,
 "aux_24_assignment":0x124880,
 "aux_12_assignment":0x12512c,
 "model_factory":0x11c86c,
 "original_pair_metric":0x316a40,
}
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint339-original-producer-survey.json"))
 a=p.parse_args()
 b=a.elf.read_bytes()
 assert hashlib.sha256(b).hexdigest()==SHA
 with a.elf.open("rb") as f:
  e=ELFFile(f)
  fdes=sorted((int(x["initial_location"]),int(x["initial_location"])+int(x["address_range"])) for x in e.get_dwarf_info().EH_CFI_entries() if isinstance(x,FDE))
 start=[x[0] for x in fdes]
 def owner(x):
  i=bisect.bisect_right(start,x)-1
  return fdes[i] if i>=0 and x<fdes[i][1] else None
 dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 rows=[]
 all_calls=[]
 for name,pc in TARGETS.items():
  span=owner(pc)
  assert span is not None,(name,hex(pc))
  lo,hi=span
  assert hi-lo<0x16000,(name,span)
  ins=list(dis.disasm(b[lo:hi],lo))
  assert len(ins)*4==hi-lo
  calls=[];important=[]
  for i in ins:
   if i.mnemonic in ("bl","blr","br"):
    target=int(i.op_str[1:],16) if i.op_str.startswith("#0x") else None
    callee=owner(target) if target is not None else None
    c={"pc":hex(i.address),"op":i.mnemonic,"arg":i.op_str,"callee_fde":[hex(z) for z in callee] if callee else None}
    calls.append(c)
    all_calls.append({"caller":name,**c})
   key=(name in ("addimage","finalizer","camera_update") and
         (i.mnemonic in ("bl","blr","br") or any(k in i.op_str for k in
          ("#0xf8","#0x110","#0x128","#0x140","#0x270","#0x80","#0x40",
           "#0x50","#0x68","#0x78","#0x90"))))
   if name=="addimage" and 0x11d9c8<=i.address<=0x11e3e4:
    key = (i.mnemonic in ("bl","blr","br")
           or i.mnemonic.startswith(("str","stp","stur"))
           or any(k in i.op_str for k in ("#0xf8","#0x80","#0x40","#0x50","#0x68")))
   if name in ("pair_candidate_helper","pair_child28_writer"):
    key=True
   if key:
    important.append({"pc":hex(i.address),"mnemonic":i.mnemonic,"operand":i.op_str,"original_word":b[i.address:i.address+4].hex()})
  item={"name":name,"requested_pc":hex(pc),
    "source_original_fde":[hex(lo),hex(hi)],"source_instructions":len(ins),
    "calls":calls,"selected_source_original_instructions":important}
  rows.append(item)
  print("CHECKPOINT339_FDE",name,hex(lo),hex(hi),len(ins),len(calls))
  for x in important:
   print("CHECKPOINT339_ORIGINAL_INST",name,x["pc"],x["mnemonic"],x["operand"])
 # Ensure source proven custody and that AddImage is actually visited
 pins={
  0x11e920:("add","x22, x19, #0xf8"),
  0x11e930:("bl","#0x3172a4"),
  0x11ec00:("ldr","x21, [x19, #0x270]"),
  0x11ec04:("add","x0, x21, #0x48"),
  0x11ec10:("ldp","x1, x2, [x19, #0xf8]"),
  0x11ec14:("bl","#0x124098"),
  0x11ee60:("ldp","x1, x2, [x19, #0xf8]"),
  0x11ee64:("bl","#0x124098"),
  0x11db9c:("mov","x0, x28"),
  0x11dba4:("bl","#0x122dbc"),
  0x11dbb0:("bl","#0x122dbc"),
 }
 for pc,exp in pins.items():
  it=list(dis.disasm(b[pc:pc+4],pc))
  assert len(it)==1 and (it[0].mnemonic,it[0].op_str)==exp,(hex(pc),exp,it)
 report={"checkpoint":339,"original_elf_sha256":SHA,
  "disassembly_only":True,"original_record_creator_executed":False,
  "source_original_128_byte_pair_vector_producer_identified":False,
  "source_owner_transfer_verified_previously_checkpoint338":True,
  "original_pinned_instructions":len(pins),
  "functions":rows,"calls":all_calls}
 a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT339_ORIGINAL_PRODUCER_SURVEY_PASS",len(rows),len(pins))
if __name__=="__main__":main()
