#!/usr/bin/env python3
"""Pin original Photo Sphere ARM64 cost-vtable and parameter-block producer instructions.

Pure original-ELF static study, not an emulator execution or proof of runtime
eligibility. Confirm post-prologue stack producer PCs and X8/X9/X10 definitions.
"""
import argparse
import hashlib
import json
from pathlib import Path

from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS={
 "camera_block_initialization":(0x128880,0x1289b4),
 "source_camera_and_cost_vtable_setup":(0x128a10,0x128b30),
 "point_cost_consumer":(0x128e80,0x128ec8),
}
PINS={
 0x128aec:("ldr","q0, [x9, #0xf0]"),
 0x128af0:("add","x8, x8, #0x10"),
 0x128af4:("str","q0, [sp, #0x50]"),
 0x128af8:("str","x8, [sp, #0x48]"),
 0x128afc:("add","x8, x10, #0x10"),
 0x128b00:("str","x8, [sp, #0x40]"),
 0x128b04:("b","#0x128b28"),
 0x128e90:("ldr","x8, [sp, #0x40]"),
 0x128e98:("str","x8, [x28]"),
 0x128eb0:("ldr","q0, [sp, #0x50]"),
 0x128eb4:("str","q0, [x29]"),
}
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path)
 a=p.parse_args()
 raw=a.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 with a.elf.open("rb") as f:
  assert ELFFile(f)["e_machine"]=="EM_AARCH64"
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 rows={}
 for name,(begin,end) in WINDOWS.items():
  op=list(cs.disasm(raw[begin:end],begin))
  assert len(op)==(end-begin)//4,("bad native ARM64 decode",name)
  rows[name]=[{"pc":hex(i.address),"op":i.mnemonic+" "+i.op_str,
               "mnemonic":i.mnemonic,"operands":i.op_str,
               "opcode_le_hex":raw[i.address:i.address+4].hex()}
              for i in op]
 bypc={int(row["pc"],16):row for group in rows.values() for row in group}
 for pc,expected in PINS.items():
  assert (bypc[pc]["mnemonic"],bypc[pc]["operands"])==expected,(
    hex(pc),bypc[pc],expected)
 producer=rows["source_camera_and_cost_vtable_setup"]
 candidates=[r for r in producer if any(
      z in r["operands"].lower() for z in ("x8","x9","x10","w8","w9","w10"))
       or r["mnemonic"].startswith(("b","cb","tb"))]
 result={
  "checkpoint":450,"original_elf_sha256":SHA,
  "source_native_vtable_producers_executed":False,
  "source_original_cost_problem_registration_executed":False,
  "native_source_opcode_pins":[hex(x) for x in PINS],
  "windows":rows,
  "register_and_branch_candidates":candidates,
  "source_native_branch_reachability_not_yet_proven":True,
 }
 print("CHECKPOINT450_NATIVE_ORIGINAL_VTABLE_SCAN",json.dumps({
  "checkpoint":450,
  "source_original_vtable_window":producer,
  "source_original_register_and_branch_candidates":candidates,
  "source_original_cost_consumers":rows["point_cost_consumer"],
  "native_source_opcode_pins":[hex(x) for x in PINS],
 },separators=(",",":")))
 if a.output:
  a.output.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
if __name__=="__main__":
 main()
