#!/usr/bin/env python3
"""Checkpoint355: original AddImage wrapper and X3 source owner investigation.

Original function 0x11be38..0x11bffc calls vtable+0x28 at
0x11bef4 with receiver [X20+0x48], X3=[X20+0x58],
X4=X19+0x18. Original estimator AddImage vptr+0x28
is original 0x11d570; numeric offset alone is insufficient.
Enumerate relevant original FDEs, direct constructor callers,
nearby member writes and exact ABI instruction pins.
"""
from __future__ import annotations
import argparse,bisect,hashlib,json,re
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PINS={
 0x11bed8:("ldr","x0, [x20, #0x48]"),
 0x11bedc:("add","x4, x19, #0x18"),
 0x11bee0:("ldr","x3, [x20, #0x58]"),
 0x11bee4:("mov","x1, sp"),
 0x11bee8:("mov","x2, x19"),
 0x11beec:("ldr","x8, [x0]"),
 0x11bef0:("ldr","x8, [x8, #0x28]"),
 0x11bef4:("blr","x8"),
 0x11bc24:("ldr","x0, [x0, #0x48]"),
 0x11bc2c:("ldr","x8, [x0]"),
 0x11bc30:("ldr","x8, [x8, #0x58]"),
 0x11bc34:("blr","x8"),
 0x11c8d0:("adrp","x8, #0x3fd000"),
 0x11c8d4:("add","x8, x8, #0xca0"),
 0x11c8e0:("str","x8, [x0]"),
}
WINDOW=(0x110000,0x120000)
OWNERS=[0x11bc14,0x11be38]
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint355-original-addimage-wrapper.json"))
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,expected in PINS.items():
  got=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(got)==1 and (got[0].mnemonic,got[0].op_str)==expected,(hex(pc),expected,got)
 with args.elf.open("rb") as fd:
  elf=ELFFile(fd)
  sec=elf.get_section_by_name(".text")
  assert sec is not None
  code=sec.data();lo=int(sec["sh_addr"])
  fdes=sorted((int(f["initial_location"]),int(f["initial_location"])+int(f["address_range"]))
    for f in elf.get_dwarf_info().EH_CFI_entries() if isinstance(f,FDE))
 starts=[x[0] for x in fdes]
 def owner(pc):
  i=bisect.bisect_right(starts,pc)-1
  return fdes[i] if i>=0 and fdes[i][0]<=pc<fdes[i][1] else None
 allins=list(cs.disasm(code,lo))
 direct=[]
 for k,i in enumerate(allins):
  if i.mnemonic not in ("bl","b") or not i.op_str.startswith("#0x"):continue
  target=int(i.op_str[1:],16)
  if target not in (0x11c86c,0x11d570,0x11d2d0,0x11be38):continue
  fde=owner(i.address)
  nearby=[{"pc":hex(z.address),"op":z.mnemonic,"args":z.op_str}
      for z in allins[max(0,k-16):min(len(allins),k+13)]]
  direct.append({
    "source_original_caller":hex(i.address),
    "source_original_direct_target":hex(target),
    "source_original_fde":[hex(fde[0]),hex(fde[1])] if fde else None,
    "source_original_callsite_context":nearby,
    "source_original_estimator_field_plus48_ownership_proven":False,
  })
  print("CHECKPOINT355_DIRECT_MODEL_RELATIVE_CALLER",
        hex(i.address),hex(target),str(direct[-1]["source_original_fde"]))
 candidates=[]
 for k,i in enumerate(allins):
  if not WINDOW[0]<=i.address<WINDOW[1]:continue
  if i.mnemonic not in ("str","stur","stp","stnp","ldr","ldur","ldp"):continue
  m=re.search(r"\[(x\d+), #0x(48|58)\]",i.op_str)
  if not m:continue
  func=owner(i.address)
  record={
    "pc":hex(i.address),"op":i.mnemonic,"args":i.op_str,
    "receiver":m.group(1),"offset":"0x"+m.group(2),
    "source_fde":[hex(func[0]),hex(func[1])] if func else None,
    "nearby_original_instructions":[
      {"pc":hex(z.address),"op":z.mnemonic,"args":z.op_str}
      for z in allins[max(0,k-8):min(len(allins),k+9)]
    ],
    "same_field_same_owner_proven":False,
  }
  candidates.append(record)
 for entry in OWNERS:
  fde=owner(entry)
  assert fde is not None,(hex(entry),"FDE not found")
  print("CHECKPOINT355_OWNER_FDE",hex(entry),hex(fde[0]),hex(fde[1]))
  ins=list(cs.disasm(raw[fde[0]:fde[1]],fde[0]))
  assert len(ins)*4==fde[1]-fde[0]
  for x in ins:
   print("CHECKPOINT355_WRAPPER_ORIGINAL_INSTRUCTION",hex(entry),
         hex(x.address),x.mnemonic,x.op_str)
 report={
  "checkpoint":355,"original_elf_sha256":SHA,
  "source_original_exact_opcode_pins":len(PINS),
  "source_original_estimator_constructor_vptr":"0x3fdca0",
  "source_original_estimator_constructor_pc":"0x11c86c",
  "source_original_addimage_method_pc":"0x11d570",
  "original_candidate_wrapper_virtual_plus0x28_dispatch_pc":"0x11bef4",
  "original_candidate_wrapper_receiver_owner_field":"+0x48",
  "original_candidate_wrapper_x3_source_owner_field":"+0x58",
  "original_candidate_wrapper_x4_metadata_input":"X19+0x18",
  "original_candidate_wrapper_matches_addimage_abi":True,
  "original_candidate_wrapper_concrete_estimator_receiver_proven":False,
  "source_original_field_scan_window":[hex(x) for x in WINDOW],
  "source_original_direct_caller_count":len(direct),
  "source_original_direct_callers":direct,
  "source_original_owner_field_refs_count":len(candidates),
  "source_original_owner_field_refs":candidates,
  "source_original_target_wrapper_fdes":[
    [hex(x) for x in owner(entry)] for entry in OWNERS
  ],
  "source_original_x3_concrete_vptr_resolved":False,
 }
 args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT355_ORIGINAL_ADDIMAGE_WRAPPER_SOURCE_PASS",
       len(PINS),len(direct),len(candidates))
if __name__=="__main__":main()
