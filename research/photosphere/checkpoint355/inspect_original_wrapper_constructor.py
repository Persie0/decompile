#!/usr/bin/env python3
"""Checkpoint355: original wrapper constructor +0x48 and +0x58 provenance.

Original 0x11a204 FDE constructs an object of >=0x90 bytes
and at 0x11a268 stores X20 into +0x48 and at 0x11a298
stores X24 into +0x58. Its methods 0x11b18c,
0x11b5f4 call 0x11be38, whose candidate AddImage
BLR 0x11bef4 gets receiver [+0x48] and X3 [+0x58].
Extract actual input register writers/producer direct callers.
No speculative assertion that X20 is estimator until sourced.
"""
from __future__ import annotations
import argparse,hashlib,bisect,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PIN={
 0x11a248:("bl","#0x3f19f4"),
 0x11a260:("mov","x22, x0"),
 0x11a268:("stp","x20, xzr, [x0, #0x48]"),
 0x11a298:("str","x24, [x0, #0x58]"),
 0x11a5a4:("ldr","x0, [x19, #0x58]"),
 0x11a5a8:("str","xzr, [x19, #0x58]"),
 0x11a5d4:("ldr","x0, [x19, #0x48]"),
 0x11a5d8:("str","xzr, [x19, #0x48]"),
 0x11b2ac:("bl","#0x11be38"),
 0x11b730:("bl","#0x11be38"),
}
FDE_ENTRIES=[0x11a204,0x11a52c,0x11b18c,0x11b5f4]
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint355-wrapper-constructor.json"))
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,expected in PIN.items():
  got=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(got)==1 and (got[0].mnemonic,got[0].op_str)==expected,(hex(pc),expected,got)
 with args.elf.open("rb") as fd:
  elf=ELFFile(fd)
  text=elf.get_section_by_name(".text")
  assert text is not None
  start=int(text["sh_addr"]);code=text.data()
  fdes=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"]))
    for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
 starts=[a for a,b in fdes]
 def owner(pc):
  i=bisect.bisect_right(starts,pc)-1
  return fdes[i] if i>=0 and fdes[i][0]<=pc<fdes[i][1] else None
 ins=list(cs.disasm(code,start))
 direct=[]
 targets={0x11a204,0x11a52c,0x11b18c,0x11b5f4}
 for k,i in enumerate(ins):
  if i.mnemonic not in ("bl","b") or not i.op_str.startswith("#0x"):continue
  target=int(i.op_str[1:],16)
  if target not in targets:continue
  fde=owner(i.address)
  row={
   "pc":hex(i.address),"target":hex(target),
   "caller_fde":[hex(fde[0]),hex(fde[1])] if fde else None,
   "nearby_instruction_context":[
     {"pc":hex(v.address),"op":v.mnemonic,"args":v.op_str}
     for v in ins[max(0,k-23):min(len(ins),k+13)]
   ],"model_source_receiver_type_proven":False,
  }
  direct.append(row)
  print("CHECKPOINT355_DIRECT_WRAPPER_CONSTRUCTOR_CALL",row["pc"],row["target"],row["caller_fde"])
 owners=[]
 for entry in FDE_ENTRIES:
  fde=owner(entry)
  assert fde is not None,(hex(entry),"no original FDE")
  lo,hi=fde
  allrows=[{"pc":hex(i.address),"op":i.mnemonic,"args":i.op_str}
     for i in cs.disasm(raw[lo:hi],lo)]
  assert len(allrows)==(hi-lo)//4
  print("CHECKPOINT355_WRAPPER_FDE",hex(entry),hex(lo),hex(hi),len(allrows))
  # Print all of ctor FDE, and only caller interesting instructions elsewhere.
  for row in allrows:
   if entry==0x11a204 or row["op"] in ("bl","blr","br","str","stur","stp"):
    print("CHECKPOINT355_WRAPPER_CTOR_INST",hex(entry),row["pc"],row["op"],row["args"])
  owners.append({
   "entry":hex(entry),"original_fde":[hex(lo),hex(hi)],
   "original_instruction_count":len(allrows),
   "original_instructions":allrows,
  })
 report={
  "checkpoint":355,"original_elf_sha256":SHA,
  "source_original_pinned_opcode_count":len(PIN),
  "source_original_wrapper_constructor_entry":"0x11a204",
  "source_original_wrapper_stores_x20_to_plus0x48_pc":"0x11a268",
  "source_original_wrapper_stores_x24_to_plus0x58_pc":"0x11a298",
  "source_original_wrapper_dtor_zeros_plus0x48_and_plus0x58":True,
  "source_original_wrapper_estimator_member_type_proven":False,
  "source_original_model_source_member_type_proven":False,
  "source_original_direct_callers":direct,
  "source_original_wrapper_functions":owners,
 }
 args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT355_ORIGINAL_WRAPPER_CONSTRUCTOR_PASS",
       len(PIN),len(owners),len(direct))
if __name__=="__main__":main()
