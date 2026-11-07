#!/usr/bin/env python3
"""Checkpoint347 source original 0x122fcc model solver virtual receiver ABI.

This is an instruction-proven STATIC pointer provenance, not proof
of the behavior of a BLR target or any pair status mutation.
Original ELF is pinned by SHA; no original images or Ceres execute.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
RANGES={
 "original_finalizer_solver_call":(0x11eae4,0x11eaf8),
 "original_solver_receiver_and_pair_vector_provenance":(0x122fe4,0x123028),
 "original_solver_return_success_bit":(0x1232a0,0x1232d4),
}
PINS={
 0x11eaec:("mov","x0, x19"),
 0x11eaf0:("mov","x1, x20"),
 0x11eaf4:("bl","#0x122fcc"),
 0x122fe4:("mov","x22, x0"),
 0x122fe8:("ldr","x0, [x0, #0x68]"),
 0x122fec:("mov","x20, x2"),
 0x122ff0:("mov","x21, x1"),
 0x122ffc:("blr","x8"),
 0x123008:("ldr","x4, [x22, #0x70]"),
 0x12300c:("add","x1, x22, #0xf8"),
 0x123010:("mov","x0, x21"),
 0x123014:("mov","x2, x20"),
 0x123018:("ldr","x8, [x8, #0x18]"),
 0x12301c:("mov","x3, x19"),
 0x123020:("blr","x8"),
 0x123024:("ldr","x21, [x22, #0x70]"),
 0x1232b4:("and","w0, w20, #1"),
}
def main():
 a=argparse.ArgumentParser()
 a.add_argument("elf",type=Path)
 a.add_argument("--output",type=Path,default=Path("checkpoint347-solver-virtual-receiver.json"))
 args=a.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,expected in PINS.items():
  ins=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==expected,(hex(pc),expected,ins)
 data={}
 for name,(start,stop) in RANGES.items():
  rows=[{"pc":hex(x.address),"mnemonic":x.mnemonic,"operands":x.op_str}
        for x in cs.disasm(raw[start:stop],start)]
  assert len(rows)==(stop-start)//4,(name,len(rows))
  data[name]=rows
  for row in rows:print("CHECKPOINT347_SOLVER_INST",name,row["pc"],row["mnemonic"],row["operands"])
 report={
  "checkpoint":347,"original_elf_sha256":SHA,
  "source_original_opcode_pins":len(PINS),
  "source_original_finalizer_calls_solver_0x122fcc":True,
  "source_original_solver_receives_estimator_as_x0":True,
  "source_original_solver_virtual_receiver_is_caller_x1":True,
  "source_original_solver_virtual_slot": "0x18",
  "source_original_solver_virtual_x1_pair_pointer_source":"estimator+0xf8",
  "source_original_solver_virtual_x2_from_solver_x2":True,
  "source_original_solver_virtual_x3_from_estimator_plus_0x68_virtual_0x10_return":True,
  "source_original_solver_virtual_x4_from_estimator_plus_0x70":True,
  "source_original_solver_vtable_concrete_target_proven":False,
  "source_original_solver_pair_status_zero_writer_executed":False,
  "original_windows":data,
 }
 args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT347_SOLVER_VIRTUAL_PROVENANCE_PASS",len(PINS),sum(len(x) for x in data.values()))
if __name__=="__main__":main()
