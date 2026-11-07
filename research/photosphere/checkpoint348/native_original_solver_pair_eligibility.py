#!/usr/bin/env python3
"""Checkpoint348: source-execute the concrete solver pair predicate 0x31701c.

Original finalizer 0x11e970 constructs a 16-byte virtual receiver using
0x128780; its vtable +0x18 RELATIVE relocation resolves to 0x1287c0.
That concrete 0x1287c0 source function iterates estimator+0xf8
128-byte pair records, calling 0x31701c with X0=each record.
Execute unchanged source 0x31701c..0x317034 and assert all 128
input bytes unchanged across full-u32 status boundary cases.

Only original eligibility predicate source is executed, not
the complete 0x1287c0 real solver, registration or camera device.
"""
from __future__ import annotations
import argparse,hashlib,json,struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_X0,UC_ARM64_REG_W0,UC_ARM64_REG_X30
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0x31701c
STOP=0x317034
RET=0x230800
RECORD=0x230100
STATUS_OFFSET=0x40
ORIGINAL_MASK=0x6a1
CASES=[
 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,
 31,32,33,34,63,64,127,255,256,0x10000,0x7fffffff,
 0x80000000,0x80000005,0xffffffff
]
PINNED={
 0x31701c:("ldr","w9, [x0, #0x40]"),
 0x317020:("mov","w8, #0x6a1"),
 0x317024:("cmp","w9, #0xb"),
 0x317028:("lsr","w8, w8, w9"),
 0x31702c:("cset","w10, lo"),
 0x317030:("and","w0, w10, w8"),
 0x317034:("ret",""),
}
def run_case(raw,status):
 vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 vm.mem_map(0x317000,0x1000)
 vm.mem_write(0x317000,raw[0x317000:0x318000])
 vm.mem_map(0x230000,0x1000)
 vm.mem_write(RET,bytes.fromhex("c0035fd6"))
 record=bytes((i*37+11)&255 for i in range(128))
 record=record[:STATUS_OFFSET]+struct.pack("<I",status)+record[STATUS_OFFSET+4:]
 vm.mem_write(RECORD,record)
 vm.reg_write(UC_ARM64_REG_X0,RECORD)
 vm.reg_write(UC_ARM64_REG_X30,RET)
 pcs=[]
 def on_code(u,pc,size,_):
  pcs.append(pc)
  if pc==RET:u.emu_stop()
 vm.hook_add(UC_HOOK_CODE,on_code)
 vm.emu_start(ENTRY,RET+4,timeout=1_000_000,count=50)
 assert pcs==list(range(ENTRY,STOP+4,4))+[RET],(status,pcs)
 assert bytes(vm.mem_read(RECORD,128))==record,(status,"source modified pair payload")
 result=vm.reg_read(UC_ARM64_REG_W0)
 assert result in (0,1),(status,"unexpected source return W0",result)
 eligible=bool(status<=10 and ((ORIGINAL_MASK>>status)&1))
 assert bool(result)==eligible,(status,hex(result),eligible)
 return {
  "input_full_u32_status":status,
  "source_original_predicate_eligible":bool(result),
  "source_original_return_w0":result,
  "source_original_record_bytes_unchanged":True,
  "source_original_instruction_count":len(pcs),
  "source_original_stop_pc":hex(RET),
 }
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint348-solver-pair-eligibility-source.json"))
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,pin in PINNED.items():
  ins=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==pin,(hex(pc),pin,ins)
 results=[run_case(raw,status) for status in CASES]
 print("CHECKPOINT348_ELIGIBILITY_NATIVE_CASES",len(results))
 for r in results:
  print("CHECKPOINT348_ELIGIBILITY_CASE_PASS",r["input_full_u32_status"],int(r["source_original_predicate_eligible"]))
 report={
  "checkpoint":348,"original_elf_sha256":SHA,
  "source_original_opcode_pins":len(PINNED),
  "original_solver_vtable_target":"0x1287c0",
  "original_solver_pair_predicate_caller_pc":"0x128b30",
  "original_solver_pair_predicate_entry_pc":hex(ENTRY),
  "original_solver_pair_predicate_return_pc":hex(STOP),
  "original_solver_pair_predicate_mask":hex(ORIGINAL_MASK),
  "source_original_128_byte_record_inputs_synthetic":True,
  "source_original_solver_pair_predicate_executed":True,
  "source_original_complete_0x1287c0_solver_executed":False,
  "source_original_pair_status_mutation_proven":False,
  "source_original_full_camera_parity_proven":False,
  "cases":results,
 }
 args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT348_SOLVER_NATIVE_PREDICATE_PASS",len(results),len(PINNED))
if __name__=="__main__":main()
