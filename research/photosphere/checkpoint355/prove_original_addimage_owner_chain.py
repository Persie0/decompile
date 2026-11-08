#!/usr/bin/env python3
"""Checkpoint355: prove actual original AddImage wrapper concrete receiver.

The caller 0x10f3cc invokes wrapper constructor 0x11a204
with X4 returned from 0x11ccf4 -> source estimator constructor
0x11c86c (concrete vptr 0x3fdca0), and X3 returned by a
source-original upstream +0x10 virtual call at 0x10f3a4.
Original wrapper constructor writes X4 -> owner+0x48,
X3 -> owner+0x58. Original wrapper 0x11be38 loads
X0=[owner+0x48], X3=[owner+0x58], dispatches vptr+0x28
at 0x11bef4; concrete estimator vptr 0x3fdca0 slot
0x3fdcc8 -> source AddImage 0x11d570 (ELF RELATIVE).

This is actual source PROVENANCE from original byte-exact
instructions and native ELF relocation, not numeric +0x28
candidate guessing. The model-source virtual CALLEE
0x10f3a4 remains unknown.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
EST_VPTR=0x3fdca0
ADDIMAGE_SLOT=EST_VPTR+0x28
PINS={
 0x10f39c:("ldr","x8, [x0]"),
 0x10f3a0:("ldr","x8, [x8, #0x10]"),
 0x10f3a4:("blr","x8"),
 0x10f3a8:("mov","x22, x0"),
 0x10f3ac:("mov","w0, w24"),
 0x10f3b0:("bl","#0x11ccf4"),
 0x10f3b4:("mov","x4, x0"),
 0x10f3b8:("add","x2, sp, #0x30"),
 0x10f3bc:("mov","w0, w27"),
 0x10f3c0:("mov","x1, x21"),
 0x10f3c4:("mov","x3, x22"),
 0x10f3c8:("mov","x5, x28"),
 0x10f3cc:("bl","#0x11a204"),
 0x11ccf4:("mov","x1, xzr"),
 0x11ccf8:("b","#0x11c86c"),
 0x11c8d0:("adrp","x8, #0x3fd000"),
 0x11c8d4:("add","x8, x8, #0xca0"),
 0x11c8e0:("str","x8, [x0]"),
 0x11a224:("mov","x20, x4"),
 0x11a228:("mov","x24, x3"),
 0x11a268:("stp","x20, xzr, [x0, #0x48]"),
 0x11a298:("str","x24, [x0, #0x58]"),
 0x11bed8:("ldr","x0, [x20, #0x48]"),
 0x11bedc:("add","x4, x19, #0x18"),
 0x11bee0:("ldr","x3, [x20, #0x58]"),
 0x11bee4:("mov","x1, sp"),
 0x11bee8:("mov","x2, x19"),
 0x11beec:("ldr","x8, [x0]"),
 0x11bef0:("ldr","x8, [x8, #0x28]"),
 0x11bef4:("blr","x8"),
}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint355-proven-addimage-owner.json"))
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,pin in PINS.items():
  d=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(d)==1 and (d[0].mnemonic,d[0].op_str)==pin,(hex(pc),pin,d)
 with args.elf.open("rb") as fd:
  elf=ELFFile(fd)
  links=[]
  for rs in elf.iter_sections():
   if not isinstance(rs,RelocationSection):continue
   for r in rs.iter_relocations():
    if int(r["r_offset"])!=ADDIMAGE_SLOT:continue
    links.append({
      "relocation_section":rs.name,
      "va":hex(int(r["r_offset"])),
      "type":int(r["r_info_type"]),
      "addend":hex(int(r["r_addend"])) if r.is_RELA() else None,
    })
  assert len(links)==1 and links[0]["addend"]=="0x11d570",links
  assert links[0]["type"]==1027,links  # ELF R_AARCH64_RELATIVE
 src_chains={
  "checkpoint":355,"original_elf_sha256":SHA,
  "source_original_exact_opcode_pins":len(PINS),
  "original_native_estimator_constructor_pc":"0x11c86c",
  "original_native_estimator_factory_thunk_pc":"0x11ccf4",
  "original_native_estimator_factory_direct_caller":"0x10f3b0",
  "original_native_estimator_constructor_concrete_vptr":"0x3fdca0",
  "original_native_wrapper_constructor_direct_caller":"0x10f3cc",
  "original_native_wrapper_constructor_pc":"0x11a204",
  "original_wrapper_incoming_estimator_argument_register":"X4",
  "original_wrapper_incoming_model_source_argument_register":"X3",
  "original_wrapper_estimator_store_owner_offset_bytes":72,
  "original_wrapper_model_source_store_owner_offset_bytes":88,
  "original_wrapper_estimator_field_store_pc":"0x11a268",
  "original_wrapper_model_source_field_store_pc":"0x11a298",
  "original_wrapper_addimage_dispatch_pc":"0x11bef4",
  "original_wrapper_addimage_receiver_field_offset_bytes":72,
  "original_wrapper_addimage_x3_field_offset_bytes":88,
  "original_wrapper_addimage_x4_metadata_offset_bytes":24,
  "original_native_addimage_vtable_offset_bytes":40,
  "original_native_addimage_vtable_slot_va":"0x3fdcc8",
  "original_native_addimage_concrete_target_pc":"0x11d570",
  "original_source_original_native_addimage_receiver_concrete_estimator_proven":True,
  "original_source_upstream_model_source_getter_call_pc":"0x10f3a4",
  "original_source_upstream_model_source_getter_virtual_offset_bytes":16,
  "original_source_upstream_model_source_concrete_class_proven":False,
  "original_source_model_child_concrete_vtable_proven":False,
  "original_constructor_full_body_executed":False,
  "original_addimage_full_body_executed":False,
  "original_estimator_addimage_vtable_relocation":links[0],
  "original_opcode_pins":[{"pc":hex(pc),"op":op,"args":arg}
                         for pc,(op,arg) in sorted(PINS.items())],
 }
 args.output.write_text(json.dumps(src_chains,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT355_ACTUAL_ADDIMAGE_OWNER_SOURCE_PASS",
       len(PINS),len(links),hex(EST_VPTR),hex(ADDIMAGE_SLOT))
if __name__=="__main__":
 main()
