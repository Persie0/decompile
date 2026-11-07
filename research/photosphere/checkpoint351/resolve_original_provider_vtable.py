#!/usr/bin/env python3
"""Checkpoint351 original model-provider vtable +0x28 resolution.

Source estimator constructor 0x11c86c calls factory 0x343d24
with [estimator+0x80]. Factory allocates 0x40 and calls
constructor 0x343e74. Original constructor:
  0x343e88 ADRP X8,#0x40d000
  0x343e94 ADD X8,X8,#0xc10
  0x343ea8 STR X8,[X0]
Thus returned provider is polymorphic with vptr 0x40dc10.
Original solver 0x128b54 loads [vptr+0x28] as its FIRST
model per-pair callback. Resolve that exact ELF relocation
to concrete native function source, not a synthetic test stub.
"""
from __future__ import annotations
import argparse,bisect,hashlib,json,struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
from elftools.dwarf.callframe import FDE
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
VTABLE=0x40dc10
SLOT=0x28
PINS={
 0x343d38:("mov","w0, #0x40"),
 0x343e88:("adrp","x8, #0x40d000"),
 0x343e94:("add","x8, x8, #0xc10"),
 0x343ea8:("str","x8, [x0]"),
 0x128b4c:("ldr","x8, [x8, #0x28]"),
 0x128b54:("blr","x8"),
}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint351-provider-vtable.json"))
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,expected in PINS.items():
  got=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(got)==1 and (got[0].mnemonic,got[0].op_str)==expected,(hex(pc),expected,got)
 with args.elf.open("rb") as fd:
  elf=ELFFile(fd)
  sections=[s for s in elf.iter_sections()
            if int(s["sh_addr"])<=VTABLE<int(s["sh_addr"])+int(s["sh_size"])]
  assert sections,hex(VTABLE)
  sec=sections[-1]
  sec_va=int(sec["sh_addr"])
  secdata=sec.data()
  def qword(va):
   assert sec_va<=va and va+8<=sec_va+len(secdata)
   return struct.unpack_from("<Q",secdata,va-sec_va)[0]
  fdes=sorted((int(f["initial_location"]),int(f["initial_location"])+int(f["address_range"]))
   for f in elf.get_dwarf_info().EH_CFI_entries() if isinstance(f,FDE))
  starts=[x[0] for x in fdes]
  def owner(pc):
   i=bisect.bisect_right(starts,pc)-1
   return fdes[i] if i>=0 and fdes[i][0]<=pc<fdes[i][1] else None
  reloc={}
  for rs in elf.iter_sections():
   if not isinstance(rs,RelocationSection):continue
   for r in rs.iter_relocations():
    off=int(r["r_offset"])
    if VTABLE<=off<VTABLE+0x90:
     reloc[off]={
      "section":rs.name,
      "offset":hex(off),
      "relocation_type":int(r["r_info_type"]),
      "symbol_index":int(r["r_info_sym"]),
      "addend":int(r["r_addend"]) if r.is_RELA() else None,
     }
  for rs in elf.iter_sections():
   if rs.name!=".relr.dyn":continue
   next_address=0
   for (v,) in struct.iter_unpack("<Q",rs.data()):
    if v&1==0:
     addr=v
     next_address=v+8
     if VTABLE<=addr<VTABLE+0x90 and addr not in reloc:
      reloc[addr]={"section":rs.name,"offset":hex(addr),"relocation_type":"RELR","addend":None}
    else:
     for bit in range(63):
      if (v>>1)&(1<<bit):
       addr=next_address+8*bit
       if VTABLE<=addr<VTABLE+0x90 and addr not in reloc:
        reloc[addr]={"section":rs.name,"offset":hex(addr),"relocation_type":"RELR","addend":None}
     next_address+=63*8
  slots=[]
  for off in range(0,0x90,8):
   va=VTABLE+off
   rawvalue=qword(va)
   rel=reloc.get(va)
   target=rel["addend"] if rel and rel["addend"] is not None else rawvalue
   if target==0:target=None
   fde=owner(target) if target is not None else None
   row={
    "slot":hex(off),"source_vtable_slot_va":hex(va),
    "original_raw_qword":hex(rawvalue),
    "original_elf_relocation":rel,
    "resolved_function":hex(target) if target is not None else None,
    "original_function_fde":[hex(fde[0]),hex(fde[1])] if fde else None,
   }
   slots.append(row)
   print("CHECKPOINT351_MODEL_PROVIDER_VTABLE_SLOT",row)
  choice=slots[SLOT//8]
  assert choice["resolved_function"] is not None,choice
  target=int(choice["resolved_function"],16)
  fde=owner(target)
  assert fde is not None,(hex(target),choice)
  start,end=fde
  assert 0<end-start<0x50000,(hex(start),hex(end))
  textsec=elf.get_section_by_name(".text")
  assert textsec is not None
  lo=int(textsec["sh_addr"]);hi=lo+int(textsec["sh_size"])
  assert lo<=start<end<=hi
  code=textsec.data()
  ins=list(cs.disasm(code[start-lo:end-lo],start))
  assert 4*len(ins)==end-start,(len(ins),start,end)
  rows=[{"pc":hex(i.address),"op":i.mnemonic,"args":i.op_str} for i in ins]
  calls=[x for x in rows if x["op"] in ("bl","blr","br")]
  for row in rows:
   print("CHECKPOINT351_MODEL_PROVIDER_GETTER_INST",row["pc"],row["op"],row["args"])
 report={
  "checkpoint":351,"original_elf_sha256":SHA,
  "source_original_opcode_pins":len(PINS),
  "source_original_estimator_model_provider_factory":"0x343d24",
  "source_original_provider_object_constructor":"0x343e74",
  "source_original_concrete_provider_vptr":hex(VTABLE),
  "source_original_solver_provider_virtual_slot":hex(SLOT),
  "source_original_solver_provider_virtual_slot_va":hex(VTABLE+SLOT),
  "source_original_provider_getter_function":hex(target),
  "source_original_provider_getter_fde":[hex(start),hex(end)],
  "source_original_provider_getter_instructions":rows,
  "source_original_provider_getter_direct_indirect_calls":calls,
  "source_original_provider_getter_source_executed":False,
  "source_original_provider_returned_child_concrete_vtable_proven":False,
  "source_original_full_solver_executed":False,
  "source_original_vtable_slots":slots,
 }
 args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT351_CONCRETE_PROVIDER_GETTER_VTABLE_PASS",hex(target),len(ins),len(PINS))
if __name__=="__main__":main()
