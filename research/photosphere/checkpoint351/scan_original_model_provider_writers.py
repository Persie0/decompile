#!/usr/bin/env python3
"""Checkpoint351 original ELF estimator+0x70 model-provider ownership survey.

Separate genuinely source-proven estimator model-provider LOADS
from visually similar pair-relative nested-vector accesses at +0x70.
Enumerate C++ ARM64 FDE STORE candidates that MAY initialize a pointer
at +0x70. Stores in unknown objects are NOT evidence of provider
construction. This is a static source survey only.
"""
from __future__ import annotations
import argparse,bisect,hashlib,json,re
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PINNED={
  0x11e904:("ldr","x0, [x19, #0x70]"),
  0x123008:("ldr","x4, [x22, #0x70]"),
  0x1287e8:("cbz","x4, #0x129ac8"),
  0x1287fc:("mov","x25, x1"),
  0x128d84:("ldr","x8, [x21, #0x70]"),
  0x128d88:("ldr","x9, [x29]"),
}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint351-provider-owner-candidates.json"))
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,pin in PINNED.items():
  got=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(got)==1 and (got[0].mnemonic,got[0].op_str)==pin,(hex(pc),pin,got)
 with args.elf.open("rb") as fd:
  elf=ELFFile(fd)
  textsec=elf.get_section_by_name(".text")
  assert textsec is not None
  text_lo=int(textsec["sh_addr"])
  text_hi=text_lo+int(textsec["sh_size"])
  text_data=textsec.data()
  fdes=sorted((int(f["initial_location"]),int(f["initial_location"])+int(f["address_range"]))
   for f in elf.get_dwarf_info().EH_CFI_entries() if isinstance(f,FDE))
 assert fdes
 store_fdes=[]
 owners_with_possible_model_pointer=0
 all_stores=0
 for start,end in fdes:
  if start<text_lo or end>text_hi or start>=end:
   continue
  if end-start>0x30000:
   continue
  ins=list(cs.disasm(text_data[start-text_lo:end-text_lo],start))
  if 4*len(ins)!=end-start:
   continue
  store_candidates=[]
  offsets={}
  for x in ins:
   m=re.search(r'\[(x\d+), #0x([0-9a-f]+)\]',x.op_str)
   if not m:continue
   receiver=m.group(1)
   off=int(m.group(2),16)
   if off in (0x68,0x70,0xf8,0x110,0x270):
    offsets.setdefault(receiver,set()).add(off)
   if x.mnemonic in ("str","stur") and x.op_str.startswith("x") and off==0x70:
    store_candidates.append({"pc":hex(x.address),"op":x.mnemonic,
        "args":x.op_str,"base":receiver,"byte_offset":112,
        "candidate_pointer_width_bytes":8})
   if x.mnemonic in ("stp","stnp") and x.op_str.startswith("x") and off==0x68:
    store_candidates.append({"pc":hex(x.address),"op":x.mnemonic,
        "args":x.op_str,"base":receiver,"byte_offset":104,
        "candidate_second_8byte_pointer_at_plus_0x70":True})
  if not store_candidates:continue
  all_stores+=len(store_candidates)
  match_score=0
  for row in store_candidates:
   near=offsets.get(row["base"],set())
   if 0x68 in near:match_score+=1
   if 0xf8 in near:match_score+=2
   if 0x110 in near:match_score+=2
   if 0x270 in near:match_score+=3
   row["same_base_other_offsets"]=[hex(x) for x in sorted(near)]
  if match_score>0:owners_with_possible_model_pointer+=1
  store_fdes.append({
   "owner_start_pc":hex(start),"owner_end_pc":hex(end),
   "original_instruction_count":len(ins),
   "possible_store_count":len(store_candidates),
   "same_fde_base_offset_heuristic_score":match_score,
   "source_stores_to_candidate_field":store_candidates,
   "provider_identity_proven":False,
  })
 store_fdes.sort(key=lambda x:(-x["same_fde_base_offset_heuristic_score"],int(x["owner_start_pc"],16)))
 result={
  "checkpoint":351,"original_elf_sha256":SHA,
  "source_original_exact_opcode_pins":len(PINNED),
  "source_original_estimator_provider_read_pc":"0x11e904",
  "source_original_solver_provider_read_pc":"0x123008",
  "source_original_solver_receiver_x4_zero_guard_pc":"0x1287e8",
  "source_original_pair_relative_nested36_end_read_pc":"0x128d84",
  "source_original_pair_and_estimator_plus70_are_distinct_receivers":True,
  "original_fde_count":len(fdes),
  "original_candidate_writer_fde_count":len(store_fdes),
  "original_candidate_store_count":all_stores,
  "candidate_writer_owner_with_additional_same_base_offset_evidence":owners_with_possible_model_pointer,
  "source_original_provider_concrete_vtable_target_proven":False,
  "source_original_model_provider_runtime_pointer_provenance_verified":False,
  "caution":"Many classes can write their own +0x70 field; these are original source candidates, not proven estimator model-provider initializers",
  "original_candidate_writer_fdes":store_fdes,
 }
 args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT351_MODEL_PROVIDER_SOURCE_SURVEY_PASS",len(fdes),len(store_fdes),all_stores,len(PINNED))
 for f in store_fdes[:35]:
  print("CHECKPOINT351_POTENTIAL_WRITER",f["owner_start_pc"],f["owner_end_pc"],
        f["same_fde_base_offset_heuristic_score"],
        " / ".join(f'{x["pc"]} {x["op"]} {x["args"]}' for x in f["source_stores_to_candidate_field"][:4]))
 print("CHECKPOINT351_SOURCE_CONCRETE_VTABLE_NOT_PROVEN")
if __name__=="__main__":main()
