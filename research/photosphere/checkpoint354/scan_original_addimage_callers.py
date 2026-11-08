#!/usr/bin/env python3
"""Checkpoint354: trace original AddImage X3 and its virtual +0x10 chain.

Original estimator AddImage FDE 0x11d570... source:
X3 -> X19, original X3.vtable+0x10 -> X28,
original X28.vtable+0x10 -> real provider child pointer
(provider+0x60 function 0x3450dc).
Find actual callers and vtable references to *this* AddImage
method, and inspect original creation/use of X3 at those callers.

No speculative class identification. Direct original ELF BL target
and exact relocation addends are machine-checked and separately
classified; unresolved virtual caller identity stays unresolved.
"""
from __future__ import annotations
import argparse,hashlib,json,re,bisect
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
from elftools.dwarf.callframe import FDE
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ADDIMAGE=0x11d570
APPEND=0x3450dc
PINS={
 0x11d590:("mov","x20, x0"),
 0x11d598:("mov","x25, x4"),
 0x11d59c:("mov","x19, x3"),
 0x11d5c4:("blr","x8"),
 0x11d5cc:("mov","x28, x0"),
 0x11d794:("ldr","x0, [x20, #0x70]"),
 0x11d798:("mov","x1, x28"),
 0x11d79c:("mov","x2, x25"),
 0x11d7a4:("ldr","x8, [x8, #0x60]"),
 0x11d7a8:("blr","x8"),
 0x345104:("ldr","x8, [x8, #0x10]"),
 0x345108:("blr","x8"),
}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint354-original-addimage-callers.json"))
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,(op,operand) in PINS.items():
  d=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(d)==1 and (d[0].mnemonic,d[0].op_str)==(op,operand),(hex(pc),op,operand,d)
 with args.elf.open("rb") as fd:
  elf=ELFFile(fd)
  section=elf.get_section_by_name(".text")
  assert section is not None
  lo=int(section["sh_addr"])
  code=section.data()
  hi=lo+len(code)
  fdes=sorted((int(x["initial_location"]),int(x["initial_location"])+int(x["address_range"]))
   for x in elf.get_dwarf_info().EH_CFI_entries() if isinstance(x,FDE))
  starts=[start for start,end in fdes]
  def owner(pc):
   i=bisect.bisect_right(starts,pc)-1
   return fdes[i] if i>=0 and fdes[i][0]<=pc<fdes[i][1] else None
  allins=list(cs.disasm(code,lo))
  calls=[]
  for k,i in enumerate(allins):
   if i.mnemonic not in ("bl","b") or i.op_str not in ("#0x11d570", "#0x11d574", "#0x11d578"):
    continue
   fde=owner(i.address)
   nearby=[{"pc":hex(x.address),"op":x.mnemonic,"args":x.op_str}
           for x in allins[max(0,k-32):min(len(allins),k+18)]]
   record={
      "pc":hex(i.address),"opcode":i.mnemonic,"target":i.op_str,
      "source_fde":[hex(fde[0]),hex(fde[1])] if fde else None,
      "previous_source_instructions":nearby,
      "x3_provenance_concrete_type_known":False,
   }
   calls.append(record)
   print("CHECKPOINT354_DIRECT_ADDIMAGE_CALLER",record["pc"],record["source_fde"])
  vtable_links=[]
  for s in elf.iter_sections():
   if not isinstance(s,RelocationSection):continue
   for rel in s.iter_relocations():
    if not rel.is_RELA():continue
    target=int(rel["r_addend"])
    if ADDIMAGE<=target<ADDIMAGE+0x14:
     vtable_links.append({
      "relocation_section":s.name,
      "relocation_va":hex(int(rel["r_offset"])),
      "target_addend":hex(target),
      "relocation_type":int(rel["r_info_type"]),
      "symbol_index":int(rel["r_info_sym"]),
      "addimage_concrete_receiver_proven":False,
     })
  for x in vtable_links:
   print("CHECKPOINT354_ADDIMAGE_VTABLE_RELOCATION",x["relocation_va"],x["target_addend"])
  # Dataflow evidence is original X3 passed from the direct caller or a
  # virtual-interface user. The original X28 comes FROM source X3+0x10.
  start=0x11d570;end=0x11d7ac
  bounded=[{"pc":hex(i.address),"op":i.mnemonic,"args":i.op_str}
            for i in cs.disasm(raw[start:end],start)]
  assert len(bounded)==(end-start)//4
  result={
   "checkpoint":354,"original_elf_sha256":SHA,
   "source_original_opcode_pins":len(PINS),
   "original_addimage_entry_pc":hex(ADDIMAGE),
   "original_addimage_bounded_window":[hex(start),hex(end)],
   "original_addimage_bounded_instruction_count":len(bounded),
   "original_addimage_x3_origin_type_proven":False,
   "original_addimage_x3_virtual_plus10_dispatch":"0x11d5c4",
   "original_addimage_returned_x28_pc":"0x11d5cc",
   "original_child_source_x28_virtual_plus10_dispatch":"0x345108",
   "original_provider_append_pc":hex(APPEND),
   "original_addimage_direct_callsite_count":len(calls),
   "original_addimage_direct_callers":calls,
   "original_addimage_vtable_relocation_count":len(vtable_links),
   "original_addimage_vtable_relocations":vtable_links,
   "original_addimage_bounded_original_instructions":bounded,
   "original_real_child_vptr_verified":False,
  }
 args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT354_ORIGINAL_ADDIMAGE_CALLER_SURVEY_PASS",
       len(PINS),len(calls),len(vtable_links),len(bounded))
if __name__=="__main__":main()
