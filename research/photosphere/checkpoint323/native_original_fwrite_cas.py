#!/usr/bin/env python3
"""Checkpoint323 original native fwrite caller and compare-exchange fast path.

Original source ARM64 at 0x3b81b8..0x3b870c sets fwrite args;
stop before executing imported libc fwrite. Original 0x3bb4b0 and
0x3f7800 source CAS helper execute unmodified (LSE CASL or
LDXR/STLXR) with controlled concurrent-memory-change simulation;
stop before the original slow fallback 0x3ba490.
"""
import argparse, hashlib, json, struct
from pathlib import Path
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
STOP=0x230300
PTR=0x240800
MSG=0x244000
BUF=0x247000
TLS=0x248000
PLT_FWRITE=0x3fbdc0
CAS=0x3f7800
SLOW=0x3ba490
END_FAST=0x3bb4fc
WORD=0x4317c0
MASK=(1<<64)-1
RET=bytes.fromhex("c0035fd6")
PINS={
 0x3b81b8:("ldrb","w8, [x0]"),
 0x3b81bc:("cmp","w8, #1"),
 0x3b81c0:("b.ne","#0x3b81e0"),
 0x3b81c4:("ldp","x0, x8, [x19, #0x48]"),
 0x3b81c8:("ldr","w2, [x19, #0x28]"),
 0x3b81d4:("sub","x1, x8, #1"),
 0x3b81dc:("b","#0x3b86fc"),
 0x3b86fc:("adrp","x8, #0x414000"),
 0x3b8700:("mov","w2, #1"),
 0x3b870c:("b","#0x3fbdc0"),
 0x3bb4c4:("and","x8, x20, x8"),
 0x3bb4cc:("b.ne","#0x3bb500"),
 0x3bb4d8:("cinc","x8, x8, hs"),
 0x3bb4e8:("bl","#0x3f7800"),
 0x3bb4ec:("cmp","x0, x20"),
 0x3bb4fc:("ret",""),
 0x3bb510:("b","#0x3ba490"),
 0x3f7800:("bti","c"),
 0x3f7808:("ldrb","w16, [x16, #0x7c0]"),
 0x3f780c:("cbz","w16, #0x3f7818"),
 0x3f7810:("casl","x0, x1, [x2]"),
 0x3f7814:("ret",""),
 0x3f7818:("mov","x16, x0"),
 0x3f781c:("ldxr","x0, [x2]"),
 0x3f7820:("cmp","x0, x16"),
 0x3f7828:("stlxr","w17, x1, [x2]"),
 0x3f7830:("ret",""),
}
WRITES=[
 ("realistic_zero",0,1,0x22),
 ("realistic_one",1,1,0x44),
 ("realistic_seventeen",17,1,0xa5),
 ("realistic_512",512,1,0xffff),
]
FAST=[
 ("no_tag_zero",0,False),
 ("no_tag_5",5,False),
 ("1_pass",1,False),
 ("1_contention",1,True),
 ("101_pass",0x101,False),
 ("101_contention",0x101,True),
 ("201_pass",0x201,False),
 ("201_contention",0x201,True),
 ("601_pass",0x601,False),
 ("601_contention",0x601,True),
 ("215_skip",0x215,False),
]
def vm_for(blob):
 from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM
 vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 for base,size in ((0x3b8000,0x1000),(0x3ba000,0x1000),(0x3bb000,0x1000),
                   (0x3f7000,0x1000),(0x3fb000,0x1000),(0x414000,0x1000),
                   (0x431000,0x1000),(0x230000,0x1000),
                   (0x240000,0x9000),(0x250000,0x2000)):
  vm.mem_map(base,size)
 for base in (0x3b8000,0x3ba000,0x3bb000,0x3f7000):
  vm.mem_write(base,blob[base:base+0x1000])
 vm.mem_write(STOP,RET)
 return vm
def run_fwrite(blob,case):
 from unicorn import UC_HOOK_CODE
 from unicorn.arm64_const import (UC_ARM64_REG_SP,UC_ARM64_REG_X0,
  UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X3,UC_ARM64_REG_X19,UC_ARM64_REG_X30)
 name,length,recursion,severity=case
 vm=vm_for(blob)
 vm.mem_write(TLS,bytes([recursion]))
 vm.mem_write(MSG+0x48,struct.pack("<QQ",BUF,length+1))
 vm.mem_write(MSG+0x28,struct.pack("<I",severity))
 vm.mem_write(0x4143b8,struct.pack("<Q",PTR))
 vm.mem_write(PTR,struct.pack("<Q",0x246800))
 vm.reg_write(UC_ARM64_REG_SP,0x250800)
 vm.mem_write(0x250800,struct.pack("<QQQQQQ",STOP,0,0,0,0,0))
 vm.reg_write(UC_ARM64_REG_X0,TLS)
 vm.reg_write(UC_ARM64_REG_X19,MSG)
 vm.reg_write(UC_ARM64_REG_X30,STOP)
 pcs=[];at_plt={}
 def hook(u,pc,size,_):
  pcs.append(pc)
  if pc==PLT_FWRITE:
   at_plt.update({"x0":u.reg_read(UC_ARM64_REG_X0),
      "x1":u.reg_read(UC_ARM64_REG_X1),
      "x2":u.reg_read(UC_ARM64_REG_X2),
      "x3":u.reg_read(UC_ARM64_REG_X3),
      "lr":u.reg_read(UC_ARM64_REG_X30)})
   u.emu_stop()
 vm.hook_add(UC_HOOK_CODE,hook)
 vm.emu_start(0x3b81b8,PLT_FWRITE+4,timeout=1000000,count=40)
 assert pcs[-1]==PLT_FWRITE,(name,pcs)
 assert pcs.count(0x3b86fc)==1,(name,pcs)
 assert at_plt=={"x0":BUF,"x1":length,"x2":1,"x3":0x246800,"lr":STOP},(name,at_plt)
 return {"name":name,"synthetic_message_length":length,
  "synthetic_message_length_plus_one":length+1,
  "original_source_fwrite_parameters":at_plt,
  "original_unmodified_caller_executed":True,
  "original_libc_fwrite_executed":False,
  "original_trace_pcs":[hex(x) for x in pcs]}
def run_atomic(blob,name,tag,contended,lse):
 from unicorn import UC_HOOK_CODE
 from unicorn.arm64_const import (UC_ARM64_REG_SP,UC_ARM64_REG_X0,UC_ARM64_REG_X1,
   UC_ARM64_REG_X2,UC_ARM64_REG_X30)
 vm=vm_for(blob)
 vm.mem_write(WORD,bytes([lse]))
 vm.mem_write(PTR,struct.pack("<Q",tag))
 vm.reg_write(UC_ARM64_REG_SP,0x250800)
 vm.reg_write(UC_ARM64_REG_X0,PTR)
 vm.reg_write(UC_ARM64_REG_X1,0)
 vm.reg_write(UC_ARM64_REG_X30,STOP)
 pcs=[];observed=[];end={}
 def hook(u,pc,size,_):
  pcs.append(pc)
  if pc==CAS:
   old=struct.unpack("<Q",bytes(u.mem_read(PTR,8)))[0]
   if contended:
    u.mem_write(PTR,struct.pack("<Q",tag ^ 0x100))
   observed.append({"observed_before":old,
    "memory_before_cas":struct.unpack("<Q",bytes(u.mem_read(PTR,8)))[0],
    "arg0":u.reg_read(UC_ARM64_REG_X0),
    "arg1":u.reg_read(UC_ARM64_REG_X1),
    "arg2":u.reg_read(UC_ARM64_REG_X2),
    "return_pc":u.reg_read(UC_ARM64_REG_X30)})
  if pc in (STOP,SLOW):
   end.update({"pc":hex(pc),
    "x0":u.reg_read(UC_ARM64_REG_X0),
    "x1":u.reg_read(UC_ARM64_REG_X1),
    "sp":u.reg_read(UC_ARM64_REG_SP)})
   u.emu_stop()
 vm.hook_add(UC_HOOK_CODE,hook)
 try:
  vm.emu_start(0x3bb4b0,SLOW+4,timeout=1000000,count=100)
 except Exception as exc:
  raise RuntimeError((name,tag,contended,lse,type(exc).__name__,[hex(x) for x in pcs[-30:]])) from exc
 eligible=tag&0x15==1
 desired=(tag-(0x100 if tag>=0x200 else 0x101))&MASK
 if eligible:
  assert len(observed)==1,(name,lse,observed)
  assert observed[0]["arg0"]==tag and observed[0]["arg1"]==desired,(name,lse,observed,hex(desired))
  assert observed[0]["arg2"]==PTR and observed[0]["return_pc"]==0x3bb4ec
  assert 0x3f7810 in pcs if lse else 0x3f781c in pcs,(name,lse,pcs)
 else:
  assert not observed,(name,lse,pcs)
 expected_mem=(tag^0x100 if contended else desired if eligible else tag)
 memory=struct.unpack("<Q",bytes(vm.mem_read(PTR,8)))[0]
 assert memory==expected_mem,(name,lse,hex(memory),hex(expected_mem))
 expected_exit=STOP if eligible and not contended else SLOW
 assert end["pc"]==hex(expected_exit),(name,lse,end,pcs)
 assert end["sp"]==0x250800,(name,lse,end)
 if expected_exit==SLOW:assert end["x0"]==PTR and end["x1"]==0,(name,end)
 return {"name":name,"synthetic_lse_feature":lse,
  "original_tag":tag,"synthetic_interference":contended,
  "original_cas_eligible":eligible,
  "original_target_value":desired if eligible else None,
  "original_cas_registers":observed,
  "original_final_lock_word":memory,
  "original_exit_pc":end["pc"],
  "original_unmodified_cas_executed":eligible,
  "original_wrapper_source_executed":True,
  "original_slowpath_executed":False,
  "original_trace_pcs":[hex(x) for x in pcs]}
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint323-native-fwrite-cas.json"))
 args=p.parse_args()
 blob=args.elf.read_bytes()
 assert hashlib.sha256(blob).hexdigest()==SHA
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 decoder=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,want in PINS.items():
  d=list(decoder.disasm(blob[pc:pc+4],pc))
  assert len(d)==1 and (d[0].mnemonic,d[0].op_str)==want,(hex(pc),want,d)
 fwrite=[run_fwrite(blob,c) for c in WRITES]
 cas=[run_atomic(blob,name,tag,race,0) for name,tag,race in FAST]
 report={"checkpoint":323,"original_elf_sha256":SHA,
  "original_fwrite_import":"fwrite",
  "original_fwrite_caller_entry":"0x3b81b8",
  "original_fwrite_tail_entry":"0x3b86fc",
  "original_atomic_fast_entry":"0x3bb4b0",
  "original_atomic_helper_entry":"0x3f7800",
  "original_atomic_slow_fallback":"0x3ba490",
  "original_exact_opcode_pins":len(PINS),
  "original_fwrite_argument_cases":len(fwrite),
  "original_atomic_cases":len(cas),
  "original_atomic_fastpath_cas_execution_count":sum(x["original_unmodified_cas_executed"] for x in cas),
  "original_fwrite_caller_source_executed":True,
  "original_actual_libc_fwrite_executed":False,
  "original_atomic_exclusive_ldxr_stlxr_source_executed":True,\n  "original_atomic_lse_casl_opcode_pinned_but_not_executed":True,\n  "original_emulator_does_not_support_casl":True,
  "original_mutex_slowpath_executed":False,
  "original_android_device_executed":False,
  "fwrite_cases":fwrite,"atomic_cases":cas}
 args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT323_ORIGINAL_FWRITE_CAS_PASS",len(fwrite),len(cas),report["original_atomic_fastpath_cas_execution_count"],len(PINS))
if __name__=="__main__":main()
