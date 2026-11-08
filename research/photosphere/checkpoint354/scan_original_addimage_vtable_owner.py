#!/usr/bin/env python3
"""Checkpoint354 source ELF vtable ownership and indirect AddImage caller scan.

Original 0x11d570 AddImage has NO direct .text BL/B callers. Its
source R_AARCH64_RELATIVE relocation at 0x3fdcc8 is thus crucial.
Decode nearby vtable slots and constructor ADRP+ADD/store sequences
from the exact original ARM64 ELF. Do not infer vtable base from
the numeric relocation address alone: a table may have multiple
address points or adjacent classes.
"""
from __future__ import annotations
import argparse,hashlib,json,bisect,re
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
from elftools.dwarf.callframe import FDE
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
SLOT=0x3fdcc8
ADDIMAGE=0x11d570
WINDOW_LO=SLOT-0x140
WINDOW_HI=SLOT+0x180
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint354-original-addimage-vtable-owner.json"))
 args=p.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 with args.elf.open("rb") as fd:
  elf=ELFFile(fd)
  txt=elf.get_section_by_name(".text")
  assert txt is not None
  code=txt.data();lo=int(txt["sh_addr"]);hi=lo+len(code)
  fdes=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"]))
    for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
  starts=[f[0] for f in fdes]
  def owner(pc):
   i=bisect.bisect_right(starts,pc)-1
   return fdes[i] if i>=0 and fdes[i][0]<=pc<fdes[i][1] else None
  relocation_rows=[]
  for sec in elf.iter_sections():
   if not isinstance(sec,RelocationSection):continue
   for x in sec.iter_relocations():
    va=int(x["r_offset"])
    if not WINDOW_LO<=va<WINDOW_HI:continue
    item={
     "va":hex(va),
     "source_original_relocation_section":sec.name,
     "original_type":int(x["r_info_type"]),
     "original_symbol_index":int(x["r_info_sym"]),
     "source_original_addend":hex(int(x["r_addend"])) if x.is_RELA() else None,
    }
    relocation_rows.append(item)
  assert any(int(r["va"],16)==SLOT and r["source_original_addend"]==hex(ADDIMAGE)
   for r in relocation_rows),("not native ELF AddImage relocation",relocation_rows)
  original=next(r for r in relocation_rows if int(r["va"],16)==SLOT)
  print("CHECKPOINT354_ORIGINAL_ADDIMAGE_RELOCATION_PIN",original)
  nearby=sorted(relocation_rows,key=lambda x:int(x["va"],16))
  for row in nearby:
   print("CHECKPOINT354_VTABLE_NEIGHBOR",row["va"],row["source_original_addend"])
  ins=list(cs.disasm(code,lo))
  adrps=[]
  nearstr=[]
  for i,x in enumerate(ins):
   if x.mnemonic!="adrp":continue
   a=re.fullmatch(r"(x\d+), #0x([0-9a-f]+)",x.op_str)
   if not a:continue
   reg,page=a.group(1),int(a.group(2),16)
   if not (WINDOW_LO-0x1000)<=page<WINDOW_HI+0x1000:continue
   for y in ins[i+1:i+8]:
    if y.mnemonic not in ("add","ldr"):continue
    m=re.fullmatch(r"(x\d+), (x\d+), #0x([0-9a-f]+)",y.op_str)
    if not m or m.group(1)!=reg or m.group(2)!=reg:continue
    vptr_va=page+int(m.group(3),16)
    if not WINDOW_LO<=vptr_va<WINDOW_HI:continue
    own=owner(x.address)
    following=[{"pc":hex(z.address),"op":z.mnemonic,"args":z.op_str}
      for z in ins[i:min(len(ins),i+16)]]
    writes=[z for z in following if z["op"] in ("str","stur","stp") and
            z["args"].startswith(reg+",")]
    rec={
      "original_adrp_pc":hex(x.address),"original_add_pc":hex(y.address),
      "reconstructed_address_point_va":hex(vptr_va),
      "function_fde":[hex(own[0]),hex(own[1])] if own else None,
      "nearby_register_stores":writes,
      "original_instruction_context":following,
      "concrete_addimage_vptr_proven":False,
    }
    adrps.append(rec)
    print("CHECKPOINT354_ADDRESS_POINT_CANDIDATE",rec["original_adrp_pc"],
       rec["reconstructed_address_point_va"],rec["function_fde"],
       "stores",len(writes))
  # Capture raw read-only bytes at relocation neighborhood but no binary
  # bytes emitted, avoiding proprietary .so contents in artifacts.
  possible_bases=sorted({
    int(row["reconstructed_address_point_va"],16) for row in adrps
    if int(row["reconstructed_address_point_va"],16)<=SLOT and
       (SLOT-int(row["reconstructed_address_point_va"],16))%8==0
  })
  result={
   "checkpoint":354,"original_elf_sha256":SHA,
   "source_original_addimage_entry":hex(ADDIMAGE),
   "source_original_addimage_vtable_slot_va":hex(SLOT),
   "source_original_addimage_vtable_relative_relocation_proven":True,
   "source_original_relocation_neighbor_count":len(nearby),
   "source_original_relocation_neighbors":nearby,
   "original_adrp_address_point_candidate_count":len(adrps),
   "original_adrp_address_point_candidates":adrps,
   "source_original_possible_vtable_bases_from_adrp":[hex(v) for v in possible_bases],
   "original_x3_child_source_class_proven":False,
   "source_original_full_indirect_addimage_caller_proven":False,
  }
 args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT354_VTABLE_OWNER_SOURCE_PASS",len(nearby),len(adrps),len(possible_bases))
if __name__=="__main__":main()
