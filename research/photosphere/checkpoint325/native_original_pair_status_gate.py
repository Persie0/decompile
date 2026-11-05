#!/usr/bin/env python3
"""Checkpoint325 original FOV pair-result status gate source execution.

Execute original GCam 8.8.225 ARM64 0xf10ec..0xf1174 for
synthetic 128-byte pair records and original ELF opcode verification.
A pair failure exits at 0xf12a0, before original logging;
all-success exits at 0xf1178, after the source stores
the synthetic virtual getter's f32 output and inverts W20.
Do NOT claim original registration, getter, logging, or cleanup execution.
"""
import argparse,hashlib,json,struct
from pathlib import Path
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
START=0xf10ec
OK_STOP=0xf1178
FAIL_STOP=0xf12a0
PAIR_BYTES=0x80
STATUS_OFF=0x40
STACK=0x250800
PAIRS=0x241000
MODEL=0x244000
VTABLE=0x245000
OUTPUT=0x242000
METHOD_PREP=0x230100
METHOD_READ=0x230200
RET=b"\xc0\x03\x5f\xd6"
CASES=[
 ("zero_records",[]),("one_ok",[0]),("one_bad",[9]),
 ("two_ok",[0,0]),("two_first_bad",[6,0]),("two_last_bad",[0,7]),
 ("three_ok",[0,0,0]),("three_middle_bad",[0,3,0]),
 ("three_last_bad",[0,0,8]),("four_ok",[0,0,0,0]),
 ("four_last_bad",[0,0,0,5]),
]
PINS={
0xf10ec:("ldp","x9, x8, [sp, #0x18]"),
0xf10f4:("lsr","x8, x10, #7"),
0xf10fc:("b.lt","#0xf1148"),
0xf1100:("ldr","w8, [x9, #0x40]"),
0xf1104:("cbnz","w8, #0xf1298"),
0xf1118:("cmp","x10, x9"),
0xf1120:("ldr","w12, [x11], #0x80"),
0xf1128:("cbz","w12, #0xf1118"),
0xf1134:("cset","w20, lt"),
0xf1138:("b","#0xf12a0"),
0xf1148:("mov","w20, wzr"),
0xf115c:("blr","x8"),
0xf1168:("blr","x8"),
0xf116c:("str","s0, [x19]"),
0xf1174:("eor","w20, w20, #1"),
0xf1298:("mov","x19, xzr"),
0xf129c:("mov","w20, #1"),
}
def run_case(elf,case):
 from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
 from unicorn.arm64_const import (UC_ARM64_REG_SP,UC_ARM64_REG_X19,UC_ARM64_REG_X20,
  UC_ARM64_REG_X0,UC_ARM64_REG_S0)
 name,statuses=case
 vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 vm.mem_map(0xf0000,0x2000)
 vm.mem_write(0xf0000,elf[0xf0000:0xf2000])
 vm.mem_map(0x230000,0x1000)
 vm.mem_write(METHOD_PREP,RET)
 vm.mem_write(METHOD_READ,RET)
 vm.mem_map(0x240000,0x7000)
 vm.mem_map(0x250000,0x2000)
 vm.reg_write(UC_ARM64_REG_SP,STACK)
 vm.reg_write(UC_ARM64_REG_X19,OUTPUT)
 vm.reg_write(UC_ARM64_REG_X20,0)
 vm.mem_write(OUTPUT,struct.pack("<f",0.0))
 vm.mem_write(STACK+0x18,struct.pack("<QQ",PAIRS,PAIRS+len(statuses)*PAIR_BYTES))
 vm.mem_write(STACK+0x70,struct.pack("<Q",MODEL))
 vm.mem_write(MODEL,struct.pack("<Q",VTABLE))
 vm.mem_write(VTABLE+0x20,struct.pack("<Q",METHOD_PREP))
 vm.mem_write(VTABLE+0x40,struct.pack("<Q",METHOD_READ))
 for j,status in enumerate(statuses):
  vm.mem_write(PAIRS+j*PAIR_BYTES+STATUS_OFF,struct.pack("<I",status))
 pcs=[];calls=[];final={}
 def hook(u,pc,size,_):
  pcs.append(pc)
  if pc==METHOD_PREP:
   calls.append({"method":"virtual_0x20","return_pc":"0xf1160"})
  if pc==METHOD_READ:
   calls.append({"method":"virtual_0x40","return_pc":"0xf116c"})
   u.reg_write(UC_ARM64_REG_S0,struct.unpack("<I",struct.pack("<f",72.25))[0])
  if pc in (OK_STOP,FAIL_STOP):
   final.update({"pc":hex(pc),
     "w20":u.reg_read(UC_ARM64_REG_X20)&0xffffffff,
     "x19":u.reg_read(UC_ARM64_REG_X19),
     "output_fov_bits":struct.unpack("<I",bytes(u.mem_read(OUTPUT,4)))[0]})
   u.emu_stop()
 vm.hook_add(UC_HOOK_CODE,hook)
 vm.emu_start(START,FAIL_STOP+4,timeout=1000000,count=220)
 assert pcs[0]==START and pcs[-1] in (OK_STOP,FAIL_STOP),(name,pcs)
 expected_bad=next((i for i,s in enumerate(statuses) if s!=0),None)
 expect_success=expected_bad is None
 assert final["pc"]==hex(OK_STOP if expect_success else FAIL_STOP),(name,final)
 assert len(calls)==(2 if expect_success else 0),(name,calls)
 assert final["output_fov_bits"]==(0x42908000 if expect_success else 0),(name,final)
 assert final["w20"]==1,(name,final)
 if expected_bad is not None:
  assert final["x19"]==expected_bad,(name,expected_bad,final)
 else:
  assert final["x19"]==PAIRS,(name,final) # original 0xf1170 restores result-vector begin
 return {"name":name,"synthetic_pair_statuses":statuses,
  "original_pair_record_size":PAIR_BYTES,"original_status_offset":STATUS_OFF,
  "original_first_failed_pair_index":expected_bad,
  "original_status_gate_result":expect_success,
  "original_gate_stop_pc":final["pc"],
  "original_gate_regs":final,
  "original_virtual_method_stubs":calls,
  "original_instruction_pcs":[hex(x) for x in pcs]}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint325-original-pair-gate.json"))
 args=ap.parse_args()
 data=args.elf.read_bytes()
 assert hashlib.sha256(data).hexdigest()==SHA
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,expected in PINS.items():
  got=list(cs.disasm(data[pc:pc+4],pc))
  assert len(got)==1 and (got[0].mnemonic,got[0].op_str)==expected,(hex(pc),expected,got)
 rows=[run_case(data,c) for c in CASES]
 report={"checkpoint":325,"original_elf_sha256":SHA,
   "original_estimator_pc":"0xf0fc8","original_gate_fragment_start":hex(START),
   "original_gate_success_stop_pc":hex(OK_STOP),
   "original_gate_error_stop_pc":hex(FAIL_STOP),
   "original_opcode_pins":len(PINS),
   "original_case_count":len(rows),
   "original_virtual_getter_calls":sum(len(x["original_virtual_method_stubs"]) for x in rows),
   "original_registration_call_executed":False,
   "original_result_vector_helper_executed":False,
   "original_real_getter_executed":False,
   "original_error_logging_executed":False,
   "original_full_estimator_executed":False,
   "original_pair_gate_fragment_source_executed":True,
   "cases":rows}
 args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT325_ORIGINAL_PAIR_GATE_PASS",len(rows),sum(x["original_status_gate_result"] for x in rows),len(PINS))
if __name__=="__main__":main()
