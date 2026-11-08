#!/usr/bin/env python3
"""Checkpoint354: possible indirect callers of original estimator vtable+0x28.

Original source constructor 0x11c8d0..0x11c8e0 installs
concrete estimator vptr 0x3fdca0. Original ELF vptr+0x28
0x3fdcc8 -> native AddImage 0x11d570.

This scans all native .text potential vtable+0x28 caller BLRs.
A matching offset ALONE is not evidence of the concrete estimator;
the output explicitly records unproven receiver identity and
nearby register assignments (X0/X3/X4) for manual follow-up.
"""
from __future__ import annotations
import argparse,bisect,hashlib,json,re
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PINNED={
 0x11c8d0:("adrp","x8, #0x3fd000"),
 0x11c8d4:("add","x8, x8, #0xca0"),
 0x11c8e0:("str","x8, [x0]"),
 0x11d2d8:("adrp","x9, #0x3fd000"),
 0x11d2e4:("add","x9, x9, #0xca0"),
 0x11d2e8:("str","x9, [x0]"),
 0x11d590:("mov","x20, x0"),
 0x11d59c:("mov","x19, x3"),
 0x11d598:("mov","x25, x4"),
 0x11d5c0:("ldr","x8, [x8, #0x10]"),
 0x11d5c4:("blr","x8"),
 0x11d5cc:("mov","x28, x0"),
 0x11d794:("ldr","x0, [x20, #0x70]"),
 0x11d7a8:("blr","x8"),
}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint354-estimator-indirect-candidates.json"))
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,pin in PINNED.items():
  d=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(d)==1 and (d[0].mnemonic,d[0].op_str)==pin,(hex(pc),pin,d)
 with args.elf.open("rb") as fd:
  elf=ELFFile(fd)
  txt=elf.get_section_by_name(".text")
  assert txt is not None
  lo=int(txt["sh_addr"]);code=txt.data()
  fdes=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"]))
     for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
 starts=[x[0] for x in fdes]
 def owner(pc):
  i=bisect.bisect_right(starts,pc)-1
  return fdes[i] if i>=0 and fdes[i][0]<=pc<fdes[i][1] else None
 allins=list(cs.disasm(code,lo))
 candidates=[]
 for k,ins in enumerate(allins):
  if ins.mnemonic not in ("ldr","ldur"):continue
  m=re.fullmatch(r"(x\d+), \[(x\d+), #0x28\]",ins.op_str)
  if not m:continue
  dst=m.group(1);src=m.group(2)
  after=allins[k+1:k+7]
  for q in after:
   if q.mnemonic!="blr" or q.op_str!=dst:continue
   fde=owner(ins.address)
   context=[{"pc":hex(v.address),"op":v.mnemonic,"args":v.op_str}
       for v in allins[max(0,k-36):min(len(allins),k+12)]]
   x3assign=[v for v in context if v["op"] in
       ("mov","ldr","ldp","add","adrp") and v["args"].startswith(("x3,","w3,"))]
   x4assign=[v for v in context if v["op"] in
       ("mov","ldr","ldp","add","adrp") and v["args"].startswith(("x4,","w4,"))]
   record={
     "original_slot_load_pc":hex(ins.address),
     "original_blr_pc":hex(q.address),
     "vtable_load_register":src,
     "indirect_target_register":dst,
     "source_original_function_fde":[hex(fde[0]),hex(fde[1])] if fde else None,
     "recent_x3_assignments":x3assign[-8:],
     "recent_x4_assignments":x4assign[-8:],
     "original_caller_context":context,
     "source_receiver_is_estimator_vptr_0x3fdca0_proven":False,
   }
   candidates.append(record)
   print("CHECKPOINT354_ESTIMATOR_PLUS28_CALL_CANDIDATE",
       record["original_slot_load_pc"],record["original_blr_pc"],
       record["source_original_function_fde"],
       "x3assign",len(x3assign),"x4assign",len(x4assign))
   break
 result={
   "checkpoint":354,"original_elf_sha256":SHA,
   "source_original_opcode_pins":len(PINNED),
   "source_original_estimator_vptr_va":"0x3fdca0",
   "source_original_addimage_vtable_slot_va":"0x3fdcc8",
   "source_original_addimage_vtable_slot_offset_bytes":40,
   "source_original_addimage_entry":"0x11d570",
   "source_original_all_vtable_plus28_blr_candidate_count":len(candidates),
   "source_original_all_vtable_plus28_blr_candidates":candidates,
   "source_original_estimator_specific_callsite_identity_proven":False,
   "source_original_x3_concrete_class_proven":False,
   "source_original_x3_child_vptr_proven":False,
 }
 args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT354_VIRTUAL_ADDIMAGE_CANDIDATES_PASS",len(PINNED),len(candidates))
if __name__=="__main__":main()
