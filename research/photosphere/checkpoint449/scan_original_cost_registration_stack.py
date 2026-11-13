#!/usr/bin/env python3
"""Checkpoint449 static source-original AArch64 stack provenance for point cost wiring.

Find native writes/reads that could supply SP+0x40 (owner vptr override)
and SP+0x50 (two-parameter pointer block) before 0x128e90.
No claim that the source solver/body was executed.
"""
import argparse, hashlib, json, re
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
START=0x1287c0
END=0x128ed0
TARGETS={0x40,0x48,0x50,0x58}
PINS={0x128e90:("ldr","x8, [sp, #0x40]"),
      0x128e98:("str","x8, [x28]"),
      0x128ea0:("str","w8, [x28, #0x20]"),
      0x128eb0:("ldr","q0, [sp, #0x50]"),
      0x128eb4:("str","q0, [x29]")}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path);ap.add_argument("--output",type=Path)
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 with args.elf.open("rb") as f:
  assert ELFFile(f)["e_machine"]=="EM_AARCH64"
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 ins=list(cs.disasm(raw[START:END],START))
 assert len(ins)==(END-START)//4
 loc={i.address:i for i in ins}
 for pc,expected in PINS.items():
  assert (loc[pc].mnemonic,loc[pc].op_str)==expected,(hex(pc),loc[pc].mnemonic,loc[pc].op_str)
 rows=[]
 for i,v in enumerate(ins):
  matches=list(re.finditer(r"\\[sp, #0x([0-9a-f]+)\\]",v.op_str))
  for m in matches:
   disp=int(m.group(1),16)
   if not 0x20<=disp<=0x70:
    continue
   # Candidate assignment to same stack frame; caller/callee may use
   # multiple SP frames, which static text alone cannot disambiguate.
   context=[{"pc":hex(x.address),"op":x.mnemonic+" "+x.op_str}
            for x in ins[max(0,i-2):min(len(ins),i+3)]]
   rows.append({"pc":hex(v.address),"op":v.mnemonic+" "+v.op_str,
                "sp_disp":hex(disp),
                "op_class":"write" if v.mnemonic.startswith(("st","stur")) else
                    "read" if v.mnemonic.startswith(("ld","ldur")) else "other",
                "near":context})
 result={"checkpoint":449,"original_elf_sha256":SHA,
         "source_original_full_solver_executed":False,
         "source_original_stack_value_proven_natural":False,
         "original_cost_registration_target_pcs":{
           hex(pc):{"mnemonic":loc[pc].mnemonic,"operands":loc[pc].op_str}
           for pc in PINS},
         "candidate_original_stack_accesses":rows,
         "candidate_before_owner_load":[x for x in rows
            if int(x["pc"],16)<0x128e90 and x["sp_disp"] in ("0x40","0x48","0x50","0x58")],
         "source_original_early_constructor_stack_dependency_unresolved":True}
 print("CHECKPOINT449_ORIGINAL_COST_STACK_SCAN",json.dumps(result,separators=(",",":")))
 if args.output:
  args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
if __name__=="__main__":
 main()
