#!/usr/bin/env python3
"""Checkpoint448: source-original AArch64 point cost owner and constructor instructions.

Static evidence only. Does not assert Ceres numerical residual execution.
"""
import argparse, hashlib, json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS={
 "point_cost_owner_allocation_and_handoff":(0x128e70,0x128ed0),
 "native_point_cost_owner_constructor":(0x12e2fc,0x12e3bc),
}
PINS={0x128e80:("mov","w0, #0x38"),
      0x128e84:("bl","#0x3f19f4"),
      0x128e88:("mov","x28, x0"),
      0x128e8c:("bl","#0x12e2fc"),
      0x128e90:("ldr","x8, [sp, #0x40]")}
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path);p.add_argument("--output",type=Path)
 args=p.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 with args.elf.open("rb") as f:
  assert ELFFile(f)["e_machine"]=="EM_AARCH64"
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 result={"checkpoint":448,"original_elf_sha256":SHA,
         "original_native_constructor_executed":False,
         "original_ceres_problem_executed":False}
 for name,(start,end) in WINDOWS.items():
  op=list(cs.disasm(raw[start:end],start))
  assert len(op)==(end-start)//4
  result[name]=[{"pc":hex(i.address),"mnemonic":i.mnemonic,
                 "operands":i.op_str,
                 "original_opcode_le_hex":raw[i.address:i.address+4].hex()}
                for i in op]
 point={int(x["pc"],16):x for x in result["point_cost_owner_allocation_and_handoff"]}
 for pc,expected in PINS.items():
  assert (point[pc]["mnemonic"],point[pc]["operands"])==expected,(hex(pc),point[pc],expected)
 print("CHECKPOINT448_ORIGINAL_COST_OWNER_OPCODE_SCAN",json.dumps(result,separators=(",",":")))
 if args.output:
  args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
if __name__=="__main__":
 main()
