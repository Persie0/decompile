#!/usr/bin/env python3
"""Checkpoint352: source-child pointer provenance in real provider constructor.

The original provider constructor at 0x343e74 receives pointer-vector
input as X1 and stores the provider child-pointer vector at +0x28.
In a verified block it copies *existing 8-byte pointers* from
X19=source-X1 into the provider-owned vector. The real original getter
0x3448d0 loads one of those exact pointers.

This scan is source-original ARM64 STATIC EVIDENCE only: no concrete
runtime child vtable, child constructor or callback computation proven.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
CONSTRUCTOR_START=0x343e74
CONSTRUCTOR_END=0x3440ec
GETTER_START=0x3448d0
GETTER_END=0x344978
PINS={
 0x343e88:("adrp","x8, #0x40d000"),
 0x343e94:("add","x8, x8, #0xc10"),
 0x343ea8:("str","x8, [x0]"),
 0x343eb4:("str","q0, [x21, #0x28]!"),
 0x343ecc:("mov","x19, x1"),
 0x343ed4:("ldp","x9, x10, [x1]"),
 0x343f04:("ldp","x8, x9, [x19]"),
 0x343f54:("ldr","x8, [x19]"),
 0x343f7c:("ldr","x10, [x8]"),
 0x343f84:("ldr","x11, [x21]"),
 0x343f8c:("str","x10, [x11]"),
 0x343f9c:("ldr","x11, [x19]"),
 0x343fa4:("ldr","x12, [x21]"),
 0x343fac:("ldr","x11, [x11, x10]"),
 0x343fb0:("str","x11, [x12, x10]"),
 0x343fbc:("str","x20, [x24]"),
 0x3448dc:("ldp","x8, x9, [x0, #0x28]"),
 0x3448f4:("ldr","x0, [x8, x0, lsl #3]"),
}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint352-child-provenance.json"))
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,(op,arg) in PINS.items():
  ins=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==(op,arg),(hex(pc),op,arg,ins)
 rows=[]
 for name,start,end in (("constructor",CONSTRUCTOR_START,CONSTRUCTOR_END),
                         ("getter",GETTER_START,GETTER_END)):
  ins=list(cs.disasm(raw[start:end],start))
  assert len(ins)*4==(end-start),(name,start,end,len(ins))
  rows.append({
   "name":name,"original_fde":[hex(start),hex(end)],
   "source_original_instruction_count":len(ins),
   "source_original_pinned_dataflow_instructions":[
      {"pc":hex(pc),"op":PINS[pc][0],"args":PINS[pc][1]}
      for pc in sorted(PINS) if start<=pc<end
   ],
  })
 report={
  "checkpoint":352,"original_elf_sha256":SHA,
  "source_original_opcode_pins":len(PINS),
  "source_original_provider_constructor_va":"0x343e74",
  "source_original_provider_returned_vptr_va":"0x40dc10",
  "source_original_provider_config_input_x1_saved_in_x19":True,
  "source_original_pointer_vector_created_at_provider_plus_0x28":True,
  "source_original_existing_child_pointers_copied_from_config_input":True,
  "source_original_provider_getter_reads_copied_pointer_vector":True,
  "source_original_getter_child_index_stride_bytes":8,
  "source_original_actual_child_vtable_not_resolved":True,
  "source_original_child_constructor_executed":False,
  "source_original_child_callback_implementations_executed":False,
  "original_windows":rows,
 }
 args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT352_ORIGINAL_CHILD_POINTER_COPY_PROVENANCE_PASS",len(PINS),len(rows))
if __name__=="__main__":
 main()
