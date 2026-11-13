#!/usr/bin/env python3
"""Source-only GCam ARM64 scan of point-cost owner tail and residual loop.

No runtime / native Ceres solver claim.
"""
import argparse,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS={
 "point_loop_top":(0x128d88,0x128e44),
 "owner_branch_and_tail":(0x128e8c,0x128ee4),
 "native_cost_consumer":(0x128ea8,0x128ec8)}
PINS={
 0x128eb8:("cbz","x0, #0x128db4"),
 0x128ebc:("str","x0, [x28, #0x10]"),
 0x128ec0:("bl","#0x3f1a98"),
 0x128ec4:("b","#0x128db4")}
def main():
 a=argparse.ArgumentParser()
 a.add_argument("elf",type=Path)
 a.add_argument("--output",type=Path)
 args=a.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 with args.elf.open("rb") as f:
  assert ELFFile(f)["e_machine"]=="EM_AARCH64"
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 out={"checkpoint":451,"original_elf_sha256":SHA,
      "original_native_loop_executed":False,
      "original_ceres_problem_registration_executed":False,
      "original_numerical_residual_evaluated":False}
 for key,(begin,end) in WINDOWS.items():
  instr=list(cs.disasm(raw[begin:end],begin))
  assert len(instr)==(end-begin)//4
  out[key]=[{"pc":hex(i.address),"op":i.mnemonic+" "+i.op_str,
             "mnemonic":i.mnemonic,"operands":i.op_str,
             "opcode_le_hex":raw[i.address:i.address+4].hex()}
            for i in instr]
 bypc={int(row["pc"],16):row for entries in out.values() if isinstance(entries,list) for row in entries}
 for pc,(mn,op) in PINS.items():
  assert (bypc[pc]["mnemonic"],bypc[pc]["operands"])==(mn,op),(
      "source original opcode pin",hex(pc),bypc[pc])
 out["original_branch_pins"]=[hex(pc) for pc in PINS]
 print("CHECKPOINT451_ORIGINAL_POINT_LOOP_SCAN",json.dumps(out,separators=(",",":")))
 if args.output:
  args.output.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
if __name__=="__main__":
 main()
