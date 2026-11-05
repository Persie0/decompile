#!/usr/bin/env python3
"""Checkpoint319 source-execute exact GCam logger-level and fatal-gate ARM64.

The original line_finder.cc:445 diagnostic supplies W3=1 to
0x3b69a4 -> 0x3b6674. This executes the genuine original severity
normalization at 0x3b6784 and the original fatal-only gate at
0x3b6c74. The log output, nested helper calls and allocator are NOT
executed; no inference about real Android logger completion.
"""
import argparse,hashlib,json,struct
from pathlib import Path
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PINS={
 0x314300:("mov","w3, #1"),0x314304:("bl","#0x3b69a4"),
 0x3b69b4:("mov","w19, w3"),0x3b69ec:("mov","w3, w19"),
 0x3b69fc:("bl","#0x3b6674"),0x3b66d8:("mov","w22, w3"),
 0x3b6784:("cmp","w22, #3"),0x3b6788:("mov","w8, #2"),
 0x3b678c:("csel","w8, w8, w22, gt"),
 0x3b6790:("cmp","w22, #0"),0x3b6794:("and","w9, w0, #1"),
 0x3b6798:("csel","w8, wzr, w8, lt"),
 0x3b67a8:("stp","w8, w10, [x19, #0x28]"),
 0x3b6b70:("cmp","w8, #1"),0x3b6b74:("b.lt","#0x3b6b80"),
 0x3b6c74:("ldr","w8, [x8, #0x28]"),
 0x3b6c78:("cmp","w8, #3"),0x3b6c7c:("b.ne","#0x3b6cb0"),
}
CASES=[-3,-1,0,1,2,3,4,7]
def run(blob,severity):
 from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
 from unicorn.arm64_const import (UC_ARM64_REG_X19,UC_ARM64_REG_X20,UC_ARM64_REG_X21,
     UC_ARM64_REG_X8,UC_ARM64_REG_X22,UC_ARM64_REG_W0)
 u=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 u.mem_map(0x3b6000,0x2000)
 u.mem_write(0x3b6000,blob[0x3b6000:0x3b8000])
 u.mem_map(0x240000,0x2000)
 obj=0x240100
 u.reg_write(UC_ARM64_REG_X19,obj)
 u.reg_write(UC_ARM64_REG_X20,0x11112222)
 u.reg_write(UC_ARM64_REG_X21,0x33334444)
 u.reg_write(UC_ARM64_REG_X22,severity & 0xffffffffffffffff)
 u.reg_write(UC_ARM64_REG_W0,1)
 trace=[]
 def onpc(vm,pc,size,_):
  trace.append(pc)
  if pc==0x3b67ac:vm.emu_stop()
 u.hook_add(UC_HOOK_CODE,onpc)
 u.emu_start(0x3b6784,0x3b6800,timeout=1000000,count=20)
 assert trace[-1]==0x3b67ac,(severity,trace)
 normalized,aux=struct.unpack("<ii",bytes(u.mem_read(obj+0x28,8)))
 expected=0 if severity<0 else (2 if severity>3 else severity)
 assert normalized==expected,(severity,normalized,expected)
 assert aux==-1,(severity,aux)
 u.reg_write(UC_ARM64_REG_X8,obj)
 gate=[]
 def gatepc(vm,pc,size,_):
  gate.append(pc)
  if pc in (0x3b6c80,0x3b6cb0):vm.emu_stop()
 u.hook_add(UC_HOOK_CODE,gatepc)
 u.emu_start(0x3b6c74,0x3b6d00,timeout=1000000,count=10)
 expected_pc=0x3b6c80 if normalized==3 else 0x3b6cb0
 assert gate==([0x3b6c74,0x3b6c78,0x3b6c7c,expected_pc]),(severity,gate)
 return {"source_w3_level":severity,"original_stored_level":normalized,
         "original_fatal_subpath_entered":expected_pc==0x3b6c80,
         "original_constructor_trace":[hex(pc) for pc in trace],
         "original_fatal_gate_trace":[hex(pc) for pc in gate],
         "original_fatal_gate_exit_pc":hex(expected_pc)}
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint319-original-severity-gate.json"))
 args=p.parse_args()
 blob=args.elf.read_bytes()
 assert hashlib.sha256(blob).hexdigest()==SHA
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 decoder=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,want in PINS.items():
  dis=list(decoder.disasm(blob[pc:pc+4],pc))
  assert len(dis)==1 and (dis[0].mnemonic,dis[0].op_str)==want,(hex(pc),dis,want)
 cases=[run(blob,s) for s in CASES]
 report={"checkpoint":319,"original_elf_sha256":SHA,
         "original_caller_diagnostic_pc":"0x3142f0",
         "original_source_diagnostic_w3":1,
         "original_source_w3_reaches_constructor_w22":True,
         "original_logger_constructor_pc":"0x3b6674",
         "original_severity_normalization_pc":"0x3b6784",
         "original_fatal_level_gate_pc":"0x3b6c7c",
         "original_fatal_gate_takes_nonfatal_branch_pc":"0x3b6cb0",
         "original_fatal_gate_fallthrough_pc":"0x3b6c80",
         "original_exact_opcode_pins":len(PINS),
         "original_fixture_count":len(cases),
         "original_level_one_normalized":cases[3]["original_stored_level"],
         "original_level_one_enters_fatal_subpath":cases[3]["original_fatal_subpath_entered"],
         "original_level_one_logger_complete_or_return_proven":False,
         "original_original_arm64_gate_segments_executed":True,
         "original_external_logger_execution":False,
         "original_android_device_executed":False,
         "cases":cases}
 args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT319_ORIGINAL_SEVERITY_GATE_PASS",len(cases),len(PINS),"W3=1 normalized",cases[3]["original_stored_level"],"fatal",cases[3]["original_fatal_subpath_entered"])
if __name__=="__main__":main()
