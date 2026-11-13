#!/usr/bin/env python3
"""Checkpoint452 source-original AArch64 registration-call identity and object provenance.

This is a static source scan; it makes no assertion that original Ceres registration
or its numerical solver has run. Exact GCam APK-extracted ELF sha256 required.
"""
import argparse,hashlib,json,re
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS={
  "solver_early_stack_object_init":(0x1287c0,0x128b38),
  "point_residual_registration_caller":(0x128db4,0x128e4c),
  "callee_133ba0":(0x133ba0,0x133cc0),
  "adjacent_133ba8":(0x133ba8,0x133c28),
  "adjacent_133bc0":(0x133bc0,0x133ca8),
  "stack_owner_native_init_133b48":(0x133b40,0x133ba0),
  "forwarded_native_134720":(0x134720,0x134970),
  "pre_call_stack_owner_128a00":(0x128a00,0x128ab8),
}
CALL=0x133ba0
PIN_CALL=0x128e04
def main():
 a=argparse.ArgumentParser()
 a.add_argument("elf",type=Path)
 a.add_argument("--output",type=Path)
 args=a.parse_args()
 data=args.elf.read_bytes()
 assert hashlib.sha256(data).hexdigest()==SHA
 with args.elf.open("rb") as f:
  assert ELFFile(f)["e_machine"]=="EM_AARCH64"
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 windows={}
 for key,(begin,end) in WINDOWS.items():
  inst=list(cs.disasm(data[begin:end],begin))
  assert len(inst)==(end-begin)//4,("original ELF decode",key)
  windows[key]=[{"pc":hex(i.address),"mnemonic":i.mnemonic,
                 "operands":i.op_str,"opcode_le_hex":data[i.address:i.address+4].hex()}
                for i in inst]
 bypc={int(z["pc"],16):z for group in windows.values() for z in group}
 assert (bypc[PIN_CALL]["mnemonic"],bypc[PIN_CALL]["operands"])==(
    "bl","#0x133ba0"),bypc[PIN_CALL]
 early=windows["solver_early_stack_object_init"]
 touches=[x for x in early if any(k in x["operands"] for k in (
    "[sp, #0x4a0]","[sp, #0x4a8]","[sp, #0x4b0]",
    "sp, #0x4a0","sp, #0x4a8","sp, #0x4b0"))]
 callee=windows["callee_133ba0"]
 direct_branches=[x for x in callee if x["mnemonic"].startswith(
    ("b","bl","cb","tb","ret"))]
 # Show every direct intra-function instruction and every source stack owner
 # site; keep read-only output and explicit boundary limitations.
 result={
   "checkpoint":452,"source_original_elf_sha256":SHA,
   "source_original_ceres_problem_registration_executed":False,
   "source_original_ceres_residual_numeric_body_executed":False,
   "caller_pc":"0x128e04","source_callee_pc":"0x133ba0",
   "original_opcodes":windows,
   "source_early_solver_stack_4a0_related":touches,
   "original_callee_direct_branches":direct_branches,
   "stack_owner_native_init_133b48":windows["stack_owner_native_init_133b48"],
   "forwarded_native_134720":windows["forwarded_native_134720"],
   "pre_call_stack_owner_128a00":windows["pre_call_stack_owner_128a00"],
   "first_callee_instruction":callee[0],
   "source_full_solver_entry_natural_not_executed":True
 }
 print("CHECKPOINT452_ORIGINAL_CALL_IDENTITY",json.dumps({
   "checkpoint":452,"caller_pc":result["caller_pc"],
   "first_callee_instruction":callee[0],
   "callee_133ba0":callee,
   "early_solver_stack_owner_related":touches,
   "callee_direct_branches":direct_branches,
   "stack_owner_native_init_133b48":windows["stack_owner_native_init_133b48"],
   "forwarded_native_134720":windows["forwarded_native_134720"],
   "pre_call_stack_owner_128a00":windows["pre_call_stack_owner_128a00"],
   "source_original_ceres_problem_registration_executed":False
 },separators=(",",":")))
 if args.output:
  args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
if __name__=="__main__":
 main()
