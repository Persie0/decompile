#!/usr/bin/env python3
"""Checkpoint348 source-original solver virtual receiver vtable resolution.

The original finalizer creates a 16-byte object through function 0x128780,
whose constructor stores the vtable VA 0x3fdf88. It later passes that object
to solver 0x122fcc, which dispatches a virtual +0x18 method at 0x123020
with X1=estimator+0xf8 (original 128-byte pair records).
Resolve original ELF RELATIVE relocations to source-original function VA.

Static target discovery only: no solver, model callback, actual camera
matching, registration or status-zero transition is executed. Proprietary
APK/ELF must remain in ephemeral public Playground job and never archived.
"""
from __future__ import annotations
import argparse,bisect,hashlib,json,struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
from elftools.dwarf.callframe import FDE
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
FACTORY=0x128780
VTABLE=0x3fdf88
SLOT=0x18
CONCRETE_RELOCATION=VTABLE+SLOT
PINS={
 0x11e970:("bl","#0x128780"),
 0x11e97c:("str","x0, [sp, #0x10]"),
 0x11eae4:("ldr","x20, [sp, #0x10]"),
 0x11eaec:("mov","x0, x19"),
 0x11eaf0:("mov","x1, x20"),
 0x11eaf4:("bl","#0x122fcc"),
 0x128784:("mov","w0, #0x10"),
 0x128790:("adrp","x9, #0x3fd000"),
 0x128798:("add","x9, x9, #0xf88"),
 0x12879c:("str","x9, [x0]"),
 0x122fe4:("mov","x22, x0"),
 0x122ff0:("mov","x21, x1"),
 0x123000:("ldr","x8, [x21]"),
 0x12300c:("add","x1, x22, #0xf8"),
 0x123010:("mov","x0, x21"),
 0x123018:("ldr","x8, [x8, #0x18]"),
 0x123020:("blr","x8"),
}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint348-original-solver-vtable.json"))
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,expected in PINS.items():
  ins=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==expected,(hex(pc),expected,ins)
 with args.elf.open("rb") as fd:
  elf=ELFFile(fd)
  fdes=sorted((int(f["initial_location"]),int(f["initial_location"])+int(f["address_range"]))
   for f in elf.get_dwarf_info().EH_CFI_entries() if isinstance(f,FDE))
  starts=[x[0] for x in fdes]
  def owner(pc):
   i=bisect.bisect_right(starts,pc)-1
   return fdes[i] if i>=0 and fdes[i][0]<=pc<fdes[i][1] else None
  relocs={}
  lo=VTABLE
  hi=VTABLE+0x80
  sections=[]
  for sec in elf.iter_sections():
   if isinstance(sec,RelocationSection):
    count=0
    for r in sec.iter_relocations():
     off=int(r["r_offset"])
     if lo<=off<hi:
      info={"offset":hex(off),"type":int(r["r_info_type"]),
            "is_rela":r.is_RELA(),
            "addend":int(r["r_addend"]) if r.is_RELA() else None,
            "symbol_index":int(r["r_info_sym"])}
      relocs[off]=info
      count+=1
    if count:sections.append({"name":sec.name,"count":count})
  for sec in elf.iter_sections():
   if sec.name==".relr.dyn":
    secraw=sec.data()
    next_addr=0
    for (v,) in struct.iter_unpack("<Q",secraw):
     if v&1==0:
      reloc_addr=v
      next_addr=v+8
      if lo<=reloc_addr<hi and reloc_addr not in relocs:
       relocs[reloc_addr]={"offset":hex(reloc_addr),"type":"RELR",
         "is_rela":False,"addend":None,"symbol_index":0}
     else:
      bits=v>>1
      for bit in range(63):
       if bits & (1<<bit):
        addr=next_addr+bit*8
        if lo<=addr<hi and addr not in relocs:
         relocs[addr]={"offset":hex(addr),"type":"RELR",
           "is_rela":False,"addend":None,"symbol_index":0}
      next_addr+=63*8
  slots=[]
  for off in range(0,0x80,8):
   pc=VTABLE+off
   # ELF .so layout previously verified with matched VA/file offsets
   old=struct.unpack_from("<Q",raw,pc)[0]
   reloc=relocs.get(pc)
   target=reloc["addend"] if reloc and reloc["addend"] is not None else (old if old else None)
   this_owner=owner(target) if target is not None else None
   row={"offset":hex(off),"va":hex(pc),
        "raw_qword":hex(old),
        "elf_relocation":reloc,
        "resolved_addend_or_raw_target":hex(target) if target is not None else None,
        "target_fde":list(map(hex,this_owner)) if this_owner else None}
   slots.append(row)
   print("CHECKPOINT348_VTABLE_SLOT",row)
  chosen=slots[SLOT//8]
  if chosen["resolved_addend_or_raw_target"] is None:
   raise AssertionError(("source vtable slot not resolved",hex(CONCRETE_RELOCATION),chosen,sections))
  target=int(chosen["resolved_addend_or_raw_target"],16)
  callee_owner=owner(target)
  assert callee_owner is not None,(hex(target),chosen)
  begin,end=callee_owner
  assert end>begin and end-begin<0x40000,(hex(begin),hex(end))
  insn=list(cs.disasm(raw[begin:end],begin))
  assert len(insn)==(end-begin)//4,(hex(begin),hex(end),len(insn))
  instructions=[{"pc":hex(x.address),"op":x.mnemonic,"args":x.op_str}
                for x in insn]
  calls=[r for r in instructions if r["op"] in ("bl","blr","br")]
  status_field_stores=[r for r in instructions
    if r["op"].startswith(("str","stur","stp"))
    and any(v in r["args"] for v in ("#0x40","#0x44","#0x48"))]
  for i in instructions:
   print("CHECKPOINT348_TARGET_INST",i["pc"],i["op"],i["args"])
  result={
   "checkpoint":348,
   "original_elf_sha256":SHA,
   "source_exact_opcode_pins":len(PINS),
   "original_finalizer_factory_entry":hex(FACTORY),
   "original_factory_vtable_va":hex(VTABLE),
   "original_solver_virtual_slot_va":hex(CONCRETE_RELOCATION),
   "original_solver_virtual_receiver_vtable_provenance":True,
   "relocation_sections_used":sections,
   "original_solver_virtual_target_va":hex(target),
   "original_solver_virtual_target_fde":[hex(begin),hex(end)],
   "original_solver_virtual_target_instructions":instructions,
   "original_solver_virtual_target_calls":calls,
   "original_solver_virtual_target_field_store_candidates":status_field_stores,
   "original_solver_virtual_target_executed":False,
   "original_pair_status_zero_write_proven":False,
   "original_device_parity_proven":False,
   "vtable_slots":slots,
  }
 args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT348_VTABLE_TARGET_SOURCE_RESOLVED",hex(target),hex(begin),hex(end),len(PINS),len(instructions))
if __name__=="__main__":main()
