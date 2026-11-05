#!/usr/bin/env python3
"""Checkpoint322: source-execute original GCam logger output init / secondary paths.

Executes untouched ARM64 0x3b8144..0x3b8298 (source ELF 8.8.225)
under controlled memory. Replaces ONLY lower-level calls:
 - lazy init lock/allocator/object-constructor/unlock
 - TLS byte getter / output preparation
 - receiver vtable methods
with RET-only test stubs. Stops before original 0x3b86fc or
0x3bb4b0 tail callees; therefore does not claim real logger execution.
"""
import argparse,hashlib,json,struct
from pathlib import Path
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PAGE=0x42d000
OUTPUT=0x3b8144
STOP=0x230300
CALLBACK=0x230100
TLS_GET=0x3f73a8
INIT_LOCK=0x3f45dc
INIT_ALLOC=0x3f19f4
INIT_CONSTRUCT=0x3b8514
INIT_UNLOCK=0x3f4734
PREP_OUTPUT=0x3b9f84
SOURCE_INIT_ENTRY=0x3b8254
SOURCE_ANDROID_TAIL=0x3b86fc
SOURCE_SECONDARY_TAIL=0x3bb4b0
SOURCE_RETURN=0x3b81a8
GLOBAL_PTR=0x240800
RECEIVER_LIST=0x243000
MSG=0x244000
TLS_BYTE=0x248000
ALLOC_RETURN=0x246800
BASIC_RET=bytes.fromhex("c0035fd6")
PINS={
 0x3b8168:("ldarb","w8, [x8]"),
 0x3b816c:("tbz","w8, #0, #0x3b8254"),
 0x3b8170:("ldr","x20, [x20, #0x810]"),
 0x3b8198:("tbz","w21, #0, #0x3b81ac"),
 0x3b81a8:("ret",""),
 0x3b81ac:("adrp","x0, #0x416000"),
 0x3b81b4:("bl","#0x3f73a8"),
 0x3b81b8:("ldrb","w8, [x0]"),
 0x3b81c0:("b.ne","#0x3b81e0"),
 0x3b81d8:("ldp","x30, x23, [sp], #0x30"),
 0x3b81dc:("b","#0x3b86fc"),
 0x3b81e4:("bl","#0x3b9f84"),
 0x3b81f0:("bl","#0x3f73a8"),
 0x3b81f4:("ldp","x21, x8, [x20, #8]"),
 0x3b8204:("b.eq","#0x3b822c"),
 0x3b8220:("blr","x8"),
 0x3b8224:("subs","x22, x22, #8"),
 0x3b8234:("bl","#0x3f73a8"),
 0x3b8248:("strb","wzr, [x8]"),
 0x3b8250:("b","#0x3bb4b0"),
 0x3b8254:("adrp","x0, #0x42d000"),
 0x3b825c:("add","x0, x0, #0x818"),
 0x3b8260:("bl","#0x3f45dc"),
 0x3b8268:("cbz","w0, #0x3b8170"),
 0x3b8270:("bl","#0x3f19f4"),
 0x3b8278:("bl","#0x3b8514"),
 0x3b8288:("str","x20, [x8, #0x810]"),
 0x3b8290:("bl","#0x3f4734"),
 0x3b8298:("b","#0x3b8170"),
}
CASES=[
 ("init_locked_elsewhere",0,1,0,0,0),
 ("init_acquired_new",0,1,1,0,0),
 ("init_acquired_two_requests",0,3,1,0,0),
 ("secondary_android_empty",1,0,0,1,0),
 ("secondary_android_nonempty",1,2,0,1,0),
 ("secondary_general_empty",1,0,0,0,0),
 ("secondary_general_one",1,0,0,0,1),
 ("secondary_general_two",1,0,0,0,2),
 ("secondary_general_three",1,0,0,0,3),
]
def run_case(binary,case):
 from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
 from unicorn.arm64_const import (UC_ARM64_REG_SP,UC_ARM64_REG_X0,UC_ARM64_REG_X1,
   UC_ARM64_REG_X2,UC_ARM64_REG_W2,UC_ARM64_REG_W3,UC_ARM64_REG_X8,
   UC_ARM64_REG_X30,UC_ARM64_REG_X19,UC_ARM64_REG_X20)
 name,ready,flags,lock_success,tls_byte,secondary_count=case
 vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 for base,size in ((0x3b8000,0x3000),(0x3bb000,0x1000),(0x3f1000,0x1000),(0x3f4000,0x1000),
                   (0x3f7000,0x1000),(PAGE,0x1000),(0x230000,0x1000),
                   (0x240000,0x9000),(0x250000,0x2000)):
  vm.mem_map(base,size)
 vm.mem_write(0x3b8000,binary[0x3b8000:0x3bb000])
 for pc in (CALLBACK,STOP,TLS_GET,INIT_LOCK,INIT_ALLOC,INIT_CONSTRUCT,INIT_UNLOCK,PREP_OUTPUT):
  vm.mem_write(pc,BASIC_RET)
 vm.mem_write(PAGE+0x818,bytes([ready]))
 vm.mem_write(PAGE+0x810,struct.pack("<Q",GLOBAL_PTR if ready else 0))
 vm.mem_write(TLS_BYTE,bytes([tls_byte]))
 vm.mem_write(MSG+0x28,struct.pack("<I",1))
 vm.mem_write(MSG+0x48,struct.pack("<QQ",0x247000,0x247012))
 vm.mem_write(GLOBAL_PTR+8,struct.pack("<QQ",RECEIVER_LIST,
                                       RECEIVER_LIST+secondary_count*8))
 recv=[]
 for idx in range(secondary_count):
  obj=0x241000+idx*0x40
  vt=0x242000+idx*0x40
  vm.mem_write(obj,struct.pack("<Q",vt))
  vm.mem_write(vt+0x10,struct.pack("<Q",CALLBACK))
  recv.append(obj)
 if recv:
  vm.mem_write(RECEIVER_LIST,struct.pack("<"+"Q"*len(recv),*recv))
 sp=0x250800
 vm.reg_write(UC_ARM64_REG_SP,sp)
 vm.reg_write(UC_ARM64_REG_X30,STOP)
 vm.reg_write(UC_ARM64_REG_X0,MSG)
 vm.reg_write(UC_ARM64_REG_X1,0x243800)
 vm.reg_write(UC_ARM64_REG_X2,0)
 vm.reg_write(UC_ARM64_REG_W3,flags)
 pcs=[];stubs=[];callback_records=[];boundary_regs={}
 def hook(uc,pc,size,_):
  pcs.append(pc)
  if pc in (STOP,SOURCE_ANDROID_TAIL,SOURCE_SECONDARY_TAIL):
   boundary_regs.update({"x0":uc.reg_read(UC_ARM64_REG_X0),
    "x1":uc.reg_read(UC_ARM64_REG_X1),"w2":uc.reg_read(UC_ARM64_REG_W2),
    "sp":uc.reg_read(UC_ARM64_REG_SP)})
   uc.emu_stop()
   return
  if pc in (TLS_GET,INIT_LOCK,INIT_ALLOC,INIT_CONSTRUCT,INIT_UNLOCK,PREP_OUTPUT,CALLBACK):
   stubs.append({"pc":hex(pc),"return_to":hex(uc.reg_read(UC_ARM64_REG_X30))})
   if pc==TLS_GET:uc.reg_write(UC_ARM64_REG_X0,TLS_BYTE)
   elif pc==INIT_LOCK:uc.reg_write(UC_ARM64_REG_X0,lock_success)
   elif pc==INIT_ALLOC:uc.reg_write(UC_ARM64_REG_X0,ALLOC_RETURN)
   elif pc==CALLBACK:
    callback_records.append({"receiver":uc.reg_read(UC_ARM64_REG_X0),
                             "message":uc.reg_read(UC_ARM64_REG_X1),
                             "return_to":hex(uc.reg_read(UC_ARM64_REG_X30))})
 vm.hook_add(UC_HOOK_CODE,hook)
 try:
  vm.emu_start(OUTPUT,0x3b9000,timeout=1_000_000,count=500)
 except Exception as err:
  raise RuntimeError((name, type(err).__name__, [hex(pc) for pc in pcs[-35:]])) from err
 expected_exit=(STOP if ready==0 or flags&1 else
                SOURCE_ANDROID_TAIL if tls_byte==1 else SOURCE_SECONDARY_TAIL)
 assert pcs[-1]==expected_exit,(name,[hex(x) for x in pcs[-25:]],hex(expected_exit))
 assert boundary_regs["sp"]==sp,(name,boundary_regs)
 init_calls=[s["pc"] for s in stubs if s["pc"] in [hex(x) for x in (INIT_LOCK,INIT_ALLOC,INIT_CONSTRUCT,INIT_UNLOCK)]]
 if not ready:
  expect=[hex(INIT_LOCK)] + ([hex(x) for x in (INIT_ALLOC,INIT_CONSTRUCT,INIT_UNLOCK)] if lock_success else [])
  assert init_calls==expect,(name,init_calls,expect)
  assert struct.unpack("<Q",bytes(vm.mem_read(PAGE+0x810,8)))[0]==(ALLOC_RETURN if lock_success else 0),(name,"global initialization")
  assert not callback_records,(name,"no virtual calls on pending init")
 else:
  assert not init_calls,(name,init_calls)
 expected_callbacks=[] if ready==0 or tls_byte==1 else recv
 assert [r["receiver"] for r in callback_records]==expected_callbacks,(name,callback_records,expected_callbacks)
 assert all(r["message"]==MSG and r["return_to"]=="0x3b8224" for r in callback_records),(name,callback_records)
 final_tls=bytes(vm.mem_read(TLS_BYTE,1))[0]
 if ready and not flags&1 and tls_byte==0:
  assert final_tls==0,(name,"source resets recursion byte")
  assert pcs.count(0x3b8220)==secondary_count,(name,"secondary virtual receiver loop")
 if ready and not flags&1 and tls_byte==1:
  assert boundary_regs["x0"]==0x247000
  assert boundary_regs["x1"]==0x247011
  assert boundary_regs["w2"]==1
 if ready and not flags&1 and tls_byte==0:
  assert boundary_regs["x0"]==GLOBAL_PTR
 return {"name":name,"synthetic_initialized":ready,"synthetic_flags_w3":flags,
   "synthetic_lock_acquired":lock_success,"synthetic_tls_byte":tls_byte,
   "synthetic_secondary_receiver_count":secondary_count,
   "original_init_calls":init_calls,
   "original_source_helper_calls":stubs,
   "original_secondary_receiver_virtual_calls":callback_records,
   "original_final_global_receiver_owner":struct.unpack("<Q",bytes(vm.mem_read(PAGE+0x810,8)))[0],
   "original_final_tls_byte":final_tls,
   "original_exit_pc":hex(expected_exit),
   "original_exit_registers":boundary_regs,
   "original_trace_pcs":[hex(x) for x in pcs]}
def main():
 a=argparse.ArgumentParser()
 a.add_argument("elf",type=Path)
 a.add_argument("--output",type=Path,default=Path("checkpoint322-original-output-branches.json"))
 args=a.parse_args()
 binary=args.elf.read_bytes()
 assert hashlib.sha256(binary).hexdigest()==SHA
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 decoder=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,want in PINS.items():
  ins=list(decoder.disasm(binary[pc:pc+4],pc))
  assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==want,(hex(pc),want,ins)
 rows=[run_case(binary,c) for c in CASES]
 report={"checkpoint":322,"original_elf_sha256":SHA,
   "original_output_entry":"0x3b8144",
   "original_lazy_init_branch_entry":"0x3b8254",
   "original_secondary_output_branch_entry":"0x3b81ac",
   "original_android_tail_entry":hex(SOURCE_ANDROID_TAIL),
   "original_secondary_tail_entry":hex(SOURCE_SECONDARY_TAIL),
   "original_opcode_pins":len(PINS),
   "original_case_count":len(rows),
   "original_secondary_receiver_calls":sum(len(x["original_secondary_receiver_virtual_calls"]) for x in rows),
   "original_output_branch_source_executed":True,
   "original_init_helper_entries_shimmed":True,
   "original_tls_and_prep_entries_shimmed":True,
   "original_secondary_receiver_method_entries_ret_shimmed":True,
   "original_android_or_secondary_tail_executed":False,
   "original_device_execution":False,
   "cases":rows}
 args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT322_ORIGINAL_OUTPUT_BRANCH_PASS",len(rows),report["original_secondary_receiver_calls"],len(PINS))
if __name__=="__main__":main()
