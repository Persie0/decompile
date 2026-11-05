#!/usr/bin/env python3
"""Checkpoint324 source-execute original GCam 8.8.225 FOV retry wrapper.

Unmodified original 0xf1458..0xf14b8 logic, including float32 seed MOV
and first/second call success-bit branches. The only patched instruction
is a RET at inner attempt entry 0xf0fc8, whose return W0 and synthetic
output float are supplied by a controlled CPU hook. The original
registration/optimization attempt is NOT executed.
"""
import argparse,hashlib,json,struct
from pathlib import Path
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0xf1458
ATTEMPT=0xf0fc8
STOP=0x230300
CALIBRATOR=0x241000
RESULT=0x242000
RET=bytes.fromhex("c0035fd6")
CASES=[
 ("first_success",[1],1),
 ("second_success",[0,1],1),
 ("third_success",[0,0,1],1),
 ("all_failed",[0,0,0],0),
 ("non_boolean_first_failed_second_bit_success",[2,3],1),
 ("third_returns_raw_status",[0,0,2],2),
 ("first_bit_success_with_extra_flags",[5],1),
]
PINNED_OPCODES={
 0xf1460:bytes.fromhex("884ba852"),
 0xf1470:bytes.fromhex("d6feff97"),
 0xf1474:bytes.fromhex("e0000037"),
 0xf1478:bytes.fromhex("4850a852"),
 0xf1488:bytes.fromhex("d0feff97"),
 0xf148c:bytes.fromhex("a0000036"),
 0xf14ac:bytes.fromhex("8846a852"),
 0xf14b8:bytes.fromhex("c4feff17"),
}
def native_case(blob,case):
 from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
 from unicorn.arm64_const import (UC_ARM64_REG_SP,UC_ARM64_REG_X0,UC_ARM64_REG_X1,
  UC_ARM64_REG_W0,UC_ARM64_REG_X30,UC_ARM64_REG_S0)
 name,statuses,expected_return=case
 vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 vm.mem_map(0xf0000,0x3000)
 vm.mem_write(0xf0000,blob[0xf0000:0xf3000])
 vm.mem_write(ATTEMPT,RET)
 vm.mem_map(0x230000,0x1000)
 vm.mem_write(STOP,RET)
 vm.mem_map(0x240000,0x4000)
 vm.mem_map(0x250000,0x2000)
 vm.reg_write(UC_ARM64_REG_SP,0x250800)
 vm.reg_write(UC_ARM64_REG_X0,CALIBRATOR)
 vm.reg_write(UC_ARM64_REG_X1,RESULT)
 vm.reg_write(UC_ARM64_REG_X30,STOP)
 vm.mem_write(RESULT,struct.pack("<f",-1.0))
 trace=[];attempts=[]
 def hook(uc,pc,size,_):
  trace.append(pc)
  if pc==STOP:uc.emu_stop()
  if pc==ATTEMPT:
   i=len(attempts)
   if i>=len(statuses):raise AssertionError((name,"too many calls",i))
   bits=uc.reg_read(UC_ARM64_REG_S0)
   if isinstance(bits,bytes):bits=int.from_bytes(bits,"little")
   bits=int(bits)&0xffffffff
   status=statuses[i]
   expected_output=45.0+10.0*i
   uc.mem_write(RESULT,struct.pack("<f",expected_output))
   attempts.append({"seed_float_bits":bits,
      "return_status":status,
      "calibrator_x0":uc.reg_read(UC_ARM64_REG_X0),
      "output_x1":uc.reg_read(UC_ARM64_REG_X1),
      "return_pc":hex(uc.reg_read(UC_ARM64_REG_X30)),
      "synthetic_estimate":expected_output})
   uc.reg_write(UC_ARM64_REG_W0,status)
 vm.hook_add(UC_HOOK_CODE,hook)
 vm.emu_start(ENTRY,STOP+4,timeout=1000000,count=80)
 assert trace[-1]==STOP,(name,trace)
 assert len(attempts)==len(statuses),(name,attempts,statuses)
 expected_bits=[0x425c0000,0x42820000,0x42340000][:len(statuses)]
 assert [x["seed_float_bits"] for x in attempts]==expected_bits,(name,attempts)
 assert vm.reg_read(UC_ARM64_REG_W0)==expected_return,(name,attempts)
 assert all(x["calibrator_x0"]==CALIBRATOR and x["output_x1"]==RESULT for x in attempts)
 result=struct.unpack("<f",bytes(vm.mem_read(RESULT,4)))[0]
 assert result==attempts[-1]["synthetic_estimate"],(name,result,attempts)
 return {"name":name,"source_original_attempt_count":len(attempts),
   "source_native_original_attempts":attempts,
   "source_native_original_return_w0":vm.reg_read(UC_ARM64_REG_W0),
   "source_last_synthetic_result":result,
   "source_original_trace_pcs":[hex(v) for v in trace]}
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint324-fov-retry-native.json"))
 args=p.parse_args()
 data=args.elf.read_bytes()
 assert hashlib.sha256(data).hexdigest()==SHA
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,opcode in PINNED_OPCODES.items():
  assert data[pc:pc+4]==opcode,hex(pc)
 assert data[ATTEMPT:ATTEMPT+4]!=RET,"caller isn't expected to target an original RET"
 rows=[native_case(data,x) for x in CASES]
 report={"checkpoint":324,"original_elf_sha256":SHA,
   "original_wrapper_entry":hex(ENTRY),"original_inner_attempt_entry":hex(ATTEMPT),
   "original_original_wrapper_source_executed":True,
   "original_inner_attempt_entry_ret_stubbed":True,
   "original_real_numerical_fov_solver_executed":False,
   "original_device_execution":False,
   "original_opcode_pins":len(PINNED_OPCODES),
   "original_case_count":len(rows),
   "original_total_inner_attempts":sum(x["source_original_attempt_count"] for x in rows),
   "cases":rows}
 args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT324_ORIGINAL_RETRY_WRAPPER_PASS",len(rows),report["original_total_inner_attempts"],len(PINNED_OPCODES))
if __name__=="__main__":main()
