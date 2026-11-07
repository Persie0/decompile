#!/usr/bin/env python3
"""Checkpoint348 original solver's direct per-pair predicate 0x31701c.

Source original solver vtable +0x18 -> 0x1287c0, which walks the
estimator+0xf8 128-byte pair vector and BLs 0x31701c per candidate.
Decode source original callee, exact ABI and call branch. Static only;
unexecuted transitive optimizer or pair status transitions unproven.
"""
from __future__ import annotations
import argparse,bisect,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PINS={
 0x1287fc:("mov","x25, x1"),
 0x128b10:("ldp","x21, x8, [x25]"),
 0x128b20:("cmp","x20, x8, asr #7"),
 0x128b28:("add","x26, x21, x20, lsl #7"),
 0x128b2c:("mov","x0, x26"),
 0x128b30:("bl","#0x31701c"),
 0x128b34:("tbz","w0, #0, #0x128b0c"),
 0x128b38:("ldpsw","x23, x22, [x26, #0x44]"),
}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint348-original-pair-eligibility.json"))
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
 reg=owner(0x31701c)
 assert reg is not None
 begin,end=reg
 assert end>begin and end-begin<0x5000,(hex(begin),hex(end))
 rows=[{"pc":hex(x.address),"op":x.mnemonic,"args":x.op_str}
  for x in cs.disasm(raw[begin:end],begin)]
 assert len(rows)==(end-begin)//4
 for row in rows:print("CHECKPOINT348_PAIR_ELIGIBILITY_INST",row["pc"],row["op"],row["args"])
 report={
  "checkpoint":348,"original_elf_sha256":SHA,
  "exact_original_opcode_pins":len(PINS),
  "original_receiver_virtual_target":"0x1287c0",
  "source_original_solver_pair_predicate_caller":"0x128b30",
  "source_original_solver_pair_predicate_pc":"0x31701c",
  "source_original_pair_vector_arg_x1_is_estimator_plus_f8":True,
  "source_original_pair_record_stride_bytes":128,
  "source_original_pair_predicate_branch_on_w0_bit0":True,
  "original_pair_predicate_fde":[hex(begin),hex(end)],
  "original_pair_predicate_instructions":rows,
  "source_original_pair_predicate_executed":False,
  "source_original_real_model_executed":False,
  "source_original_status_mutation_proven":False
 }
 args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT348_PAIR_PREDICATE_SOURCE_PASS",len(PINS),hex(begin),hex(end),len(rows))
if __name__=="__main__":main()
