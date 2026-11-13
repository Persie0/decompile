#!/usr/bin/env python3
"""Pin exact GCam ARM64 Ceres internal Problem initializer 0x1342ec.

Static only: original-ELF decoded opcodes and constructor dependency inventory;
does not establish native Ceres or registration execution.
"""
import argparse, hashlib, json
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from elftools.elf.elffile import ELFFile

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS={
  "original_problem_wrapper_ctor":(0x133b48,0x133b74),
  "internal_problem_ctor":(0x1342ec,0x13459c),
  "residual_32byte_owner_ctor":(0x14d238,0x14d3d8),
  "internal_216byte_initializer":(0x1399c0,0x139ad0),
  "native_pre_problem_call":(0x128a2c,0x128a5c),
  "original_registration_entry":(0x134720,0x13478c),
}
PINS={
  0x133b54:("mov","w0, #0xc0"),
  0x133b58:("bl","#0x3f19f4"),
  0x133b60:("bl","#0x1342ec"),
  0x133b64:("str","x20, [x19]"),
  0x128a3c:("add","x0, sp, #0x4a0"),
  0x128a44:("bl","#0x133b48"),
  0x134740:("ldp","x9, x8, [x1, #8]"),
  0x134760:("b.ne","#0x134c70"),
}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path); ap.add_argument("--output",type=Path)
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 with args.elf.open("rb") as f:
  assert ELFFile(f)["e_machine"]=="EM_AARCH64"
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 windows={}
 for name,(a,b) in WINDOWS.items():
  code=list(cs.disasm(raw[a:b],a))
  assert len(code)==(b-a)//4,(name,"decode failure")
  windows[name]=[{"pc":hex(i.address),"mnemonic":i.mnemonic,"operands":i.op_str,
                  "opcode_le_hex":raw[i.address:i.address+4].hex()} for i in code]
 bypc={int(i["pc"],16):i for ins in windows.values() for i in ins}
 for pc,(mn,op) in PINS.items():
  assert (bypc[pc]["mnemonic"],bypc[pc]["operands"])==(mn,op),(hex(pc),bypc[pc])
 def transfer(ins):
  return [{"pc":i["pc"],"mnemonic":i["mnemonic"],"operands":i["operands"]}
          for i in ins if i["mnemonic"] in ("bl","blr","br","ret") or
          i["mnemonic"].startswith(("b.","cb","tb"))]
 result={
   "checkpoint":453,"original_elf_sha256":SHA,
   "source_original_internal_problem_ctor_executed":False,
   "source_original_residual_registration_executed":False,
   "source_original_problem_constructor_entry":"0x1342ec",
   "source_original_wrapper_constructor":"0x133b48",
   "source_original_problem_allocation_bytes":192,
   "source_original_residual_owner_constructor":"0x14d238",
   "source_opcode_pins_verified":[hex(pc) for pc in PINS],
   "source_windows":windows,
   "internal_problem_ctor_transfers":transfer(windows["internal_problem_ctor"]),
   "residual_owner_ctor_transfers":transfer(windows["residual_32byte_owner_ctor"]),
   "source_ceres_runtime_unverified":True,
 }
 print("CHECKPOINT453_ORIGINAL_PROBLEM_CONSTRUCTOR_SCAN",json.dumps({
   "checkpoint":453,
   "internal_problem_ctor":windows["internal_problem_ctor"],
   "problem_ctor_transfers":result["internal_problem_ctor_transfers"],
   "native_pre_problem_call":windows["native_pre_problem_call"],
   "residual_owner_ctor":windows["residual_32byte_owner_ctor"],
   "residual_ctor_transfers":result["residual_owner_ctor_transfers"],
   "internal_216byte_initializer":windows["internal_216byte_initializer"],
   "source_original_internal_problem_ctor_executed":False,
 },separators=(",",":")))
 if args.output:args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
if __name__=="__main__":
 main()
