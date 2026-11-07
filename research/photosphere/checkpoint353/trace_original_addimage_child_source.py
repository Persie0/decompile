#!/usr/bin/env python3
"""Checkpoint353: original AddImage X28 (source object) and X25 provenance.

Confirmed concrete source callsite 0x11d794–0x11d7a8:
[estimator X20+0x70] provider, X28=source object, X25=36B metadata,
then provider vptr+0x60 -> actual method 0x3450dc.
That method calls [source X1.vptr+0x10] to obtain child ptr.

Disassemble ORIGINAL AddImage FDE *before* this call to find
register writers for X28/X25 and any directly observable
source model construction. Static writer proximity alone does NOT
prove concrete source virtual class or returned child vtable.
"""
from __future__ import annotations
import argparse,hashlib,json,re
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
START=0x11d570
STOP=0x11d7ac
PINS={
 0x11d73c:("ldr","x0, [x20, #0x68]"),
 0x11d74c:("ldr","x8, [x8, #0x60]"),
 0x11d750:("blr","x8"),
 0x11d794:("ldr","x0, [x20, #0x70]"),
 0x11d798:("mov","x1, x28"),
 0x11d79c:("mov","x2, x25"),
 0x11d7a0:("ldr","x8, [x0]"),
 0x11d7a4:("ldr","x8, [x8, #0x60]"),
 0x11d7a8:("blr","x8"),
}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint353-original-addimage-x28.json"))
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 allins=list(cs.disasm(raw[START:STOP],START))
 assert len(allins)*4==STOP-START
 for pc,pin in PINS.items():
  ins=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==pin,(hex(pc),pin,ins)
 rows=[{"pc":hex(x.address),"op":x.mnemonic,"args":x.op_str} for x in allins]
 writers=[]
 for k,row in enumerate(rows):
  mnemonic=row["op"];args_str=row["args"]
  # ARM64 first register operand written by LDR/MOV/ADD etc, or
  # LDP where both first and second register are destinations.
  first=args_str.split(",")[0].strip() if args_str else ""
  ldp_dest=args_str.split(",")[1].strip() if "," in args_str else ""
  is_writer=(
   (first in ("x28","w28","x25","w25","x20","w20") and
    mnemonic in ("ldr","ldur","ldp","mov","movz","movk","add","sub","adrp","adr","orr","and","mul","madd","sxtw","addg"))
   or (mnemonic.startswith("ldp") and ldp_dest in ("x28","x25","x20"))
  )
  if is_writer:
   writers.append({
    "pc":row["pc"],"op":row["op"],"args":args_str,
    "bounded_original_context":rows[max(0,k-5):min(len(rows),k+7)]
   })
 calls=[row for row in rows if row["op"] in ("bl","blr","br")]
 result={
  "checkpoint":353,"original_elf_sha256":SHA,
  "source_original_pinned_opcode_count":len(PINS),
  "source_original_addimage_bounded_window":[hex(START),hex(STOP)],
  "source_original_bounded_window_instruction_count":len(rows),
  "source_original_estimator_provider_member_offset":"0x70",
  "source_original_estimator_other_provider_member_offset":"0x68",
  "source_original_provider_append_call_pc":"0x11d7a8",
  "source_original_x28_is_child_source_object_argument":True,
  "source_original_x25_is_36byte_metadata_argument":True,
  "source_original_x28_concrete_vtable_proven":False,
  "source_original_child_plus0x10_real_callee_executed":False,
  "source_original_bounded_original_rows":rows,
  "source_original_x28_x25_x20_register_writer_candidates":writers,
  "source_original_bounded_call_sites":calls,
 }
 args.output.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
 for row in writers:print("CHECKPOINT353_ADDIMAGE_ORIGINAL_REGISTER_WRITER",
                        row["pc"],row["op"],row["args"])
 print("CHECKPOINT353_ADDIMAGE_ORIGINAL_CHILD_SOURCE_PROVENANCE_PASS",
       len(PINS),len(rows),len(writers))
if __name__=="__main__":main()
