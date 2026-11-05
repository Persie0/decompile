#!/usr/bin/env python3
"""Checkpoint321 source-execute actual GCam 8.8.225 threshold and output dispatch.

The original 0x3b8794 STLR setter, 0x3b87f4 LDAR getter and 0x3b8144
output-helper receiver loop execute unmodified in Unicorn. Only receiver
virtual methods are 4-byte RET stubs; initialization, secondary logger
branches and system logging callees are NOT executed.
"""
import argparse,hashlib,json,struct
from pathlib import Path
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PAGE=0x42d000
ATOMIC=0x42d854
SETTER=0x3b8794
GETTER=0x3b87f4
OUTPUT=0x3b8144
CALLBACK=0x230100
STOP=0x230300
REGPTR=0x240100
MSGPTR=0x244000
OBJBASE=0x241100
VTBASE=0x242100
RET=bytes.fromhex("c0035fd6")
PINS={
 0x3b8794:("adrp","x8, #0x42d000"),
 0x3b8798:("add","x8, x8, #0x854"),
 0x3b879c:("stlr","w0, [x8]"),
 0x3b87a0:("ret",""),
 0x3b87f4:("adrp","x8, #0x42d000"),
 0x3b87f8:("add","x8, x8, #0x854"),
 0x3b87fc:("ldar","w0, [x8]"),
 0x3b8800:("ret",""),
 0x3b8158:("add","x8, x8, #0x818"),
 0x3b8168:("ldarb","w8, [x8]"),
 0x3b816c:("tbz","w8, #0, #0x3b8254"),
 0x3b8174:("cbz","x2, #0x3b8198"),
 0x3b8178:("lsl","x23, x2, #3"),
 0x3b817c:("ldr","x0, [x22], #8"),
 0x3b8184:("ldr","x8, [x0]"),
 0x3b8188:("ldr","x8, [x8, #0x10]"),
 0x3b818c:("blr","x8"),
 0x3b8190:("subs","x23, x23, #8"),
 0x3b8194:("b.ne","#0x3b817c"),
 0x3b8198:("tbz","w21, #0, #0x3b81ac"),
 0x3b81a8:("ret",""),
 0x3b8254:("adrp","x0, #0x42d000"),
}
VALUES=(-2147483648,-2,-1,0,1,2,3,4,2147483647)
DISPATCH_CASES=[
 ("no_listeners_skip",0,1,1),
 ("one_listener_skip",1,1,1),
 ("two_listeners_skip",2,1,1),
 ("four_listeners_skip",4,1,1),
 ("three_listeners_skip_extra_bits",3,3,1),
 ("no_listeners_secondary",0,0,1),
 ("one_listener_secondary",1,0,1),
 ("two_listeners_secondary",2,0,1),
 ("four_listeners_secondary",4,0,1),
 ("no_listeners_init_pending",0,1,0),
 ("two_listeners_init_pending",2,1,0),
]
def env(binary):
 from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM
 vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 vm.mem_map(0x3b8000,0x1000)
 vm.mem_write(0x3b8000,binary[0x3b8000:0x3b9000])
 vm.mem_map(PAGE,0x1000)  # .bss, zero initialized under ELF loader
 vm.mem_map(0x230000,0x1000)
 vm.mem_write(CALLBACK,RET);vm.mem_write(STOP,RET)
 vm.mem_map(0x240000,0x5000)
 vm.mem_map(0x250000,0x2000)
 return vm
def atomic_case(binary,value):
 from unicorn import UC_HOOK_CODE
 from unicorn.arm64_const import UC_ARM64_REG_X0,UC_ARM64_REG_X30
 vm=env(binary)
 assert bytes(vm.mem_read(ATOMIC,4))==b"\x00"*4
 vm.mem_write(ATOMIC-4,b"\x92\x18\x5d\x61")
 vm.mem_write(ATOMIC+4,b"\x3e\xb4\xaf\x2c")
 vm.reg_write(UC_ARM64_REG_X0,value&0xffffffff)
 vm.reg_write(UC_ARM64_REG_X30,STOP)
 trace=[]
 def hook(uc,pc,size,_):
  trace.append(pc)
  if pc==STOP:uc.emu_stop()
 vm.hook_add(UC_HOOK_CODE,hook)
 vm.emu_start(SETTER,STOP+4,timeout=1_000_000,count=16)
 assert trace==[SETTER,SETTER+4,SETTER+8,SETTER+12,STOP],(value,trace)
 encoded=struct.pack("<I",value&0xffffffff)
 assert bytes(vm.mem_read(ATOMIC,4))==encoded,(value,"native STLR")
 assert bytes(vm.mem_read(ATOMIC-4,4))==b"\x92\x18\x5d\x61"
 assert bytes(vm.mem_read(ATOMIC+4,4))==b"\x3e\xb4\xaf\x2c"
 trace.clear()
 vm.reg_write(UC_ARM64_REG_X0,0x12345678)
 vm.emu_start(GETTER,STOP+4,timeout=1_000_000,count=16)
 assert trace==[GETTER,GETTER+4,GETTER+8,GETTER+12,STOP],(value,trace)
 assert vm.reg_read(UC_ARM64_REG_X0)==(value&0xffffffff),(value,"native LDAR")
 return {"input_signed_i32":value,"native_stored_bytes":encoded.hex(),
         "native_read_unsigned_w0":vm.reg_read(UC_ARM64_REG_X0),
         "native_bss_initially_zero":True,
         "native_neighbor_bytes_preserved":True,
         "native_setter_pcs":[hex(x) for x in [SETTER,SETTER+4,SETTER+8,SETTER+12,STOP]],
         "native_getter_pcs":[hex(x) for x in trace]}
def dispatcher_case(binary,case):
 from unicorn import UC_HOOK_CODE
 from unicorn.arm64_const import (
   UC_ARM64_REG_SP,UC_ARM64_REG_X0,UC_ARM64_REG_X1,
   UC_ARM64_REG_X2,UC_ARM64_REG_W3,UC_ARM64_REG_X30,
 )
 name,count,flags,ready=case
 vm=env(binary)
 vm.mem_write(PAGE+0x818,bytes([ready]))
 vm.mem_write(PAGE+0x810,struct.pack("<Q",0x240800))
 vm.reg_write(UC_ARM64_REG_SP,0x250800)
 vm.reg_write(UC_ARM64_REG_X30,STOP)
 vm.reg_write(UC_ARM64_REG_X0,MSGPTR)
 vm.reg_write(UC_ARM64_REG_X1,REGPTR)
 vm.reg_write(UC_ARM64_REG_X2,count)
 vm.reg_write(UC_ARM64_REG_W3,flags)
 object_addresses=[]
 for i in range(count):
  obj=OBJBASE+i*0x40;vt=VTBASE+i*0x40
  vm.mem_write(obj,struct.pack("<Q",vt))
  vm.mem_write(vt+0x10,struct.pack("<Q",CALLBACK))
  object_addresses.append(obj)
 if count:vm.mem_write(REGPTR,struct.pack("<"+"Q"*count,*object_addresses))
 pcs=[];receiver_calls=[]
 def hook(uc,pc,size,_):
  pcs.append(pc)
  if pc==CALLBACK:
   receiver_calls.append({"receiver":uc.reg_read(UC_ARM64_REG_X0),
                          "message":uc.reg_read(UC_ARM64_REG_X1),
                          "return_pc":uc.reg_read(UC_ARM64_REG_X30)})
  if pc in (STOP,0x3b81ac,0x3b8254):uc.emu_stop()
 vm.hook_add(UC_HOOK_CODE,hook)
 vm.emu_start(OUTPUT,0x3b8300,timeout=1_000_000,count=300)
 expected_target=0x3b8254 if not ready else (STOP if flags&1 else 0x3b81ac)
 assert pcs[-1]==expected_target,(name,pcs[-15:])
 expect=object_addresses if ready else []
 assert [row["receiver"] for row in receiver_calls]==expect,(name,receiver_calls)
 assert all(row["message"]==MSGPTR and row["return_pc"]==0x3b8190 for row in receiver_calls),(name,receiver_calls)
 assert not ready or count==0 or pcs.count(0x3b818c)==count,(name,"original BLR count")
 assert 0x3b81b4 not in pcs and 0x3b825c not in pcs
 return {"name":name,"synthetic_receiver_count":count,
         "synthetic_flags_w3":flags,"synthetic_global_ready_flag":ready,
         "original_receiver_virtual_calls":receiver_calls,
         "original_source_exit_pc":hex(expected_target),
         "original_executed_early_ret":bool(ready and flags&1),
         "original_receiver_dispatch_executed":bool(ready),
         "original_init_entry_reached":not bool(ready),
         "original_secondary_logger_entry_reached":bool(ready and not(flags&1)),
         "original_original_instruction_pcs":[hex(pc) for pc in pcs]}
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint321-original-atomic-dispatch.json"))
 args=p.parse_args()
 binary=args.elf.read_bytes()
 assert hashlib.sha256(binary).hexdigest()==SHA
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 decoder=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,expected in PINS.items():
  ins=list(decoder.disasm(binary[pc:pc+4],pc))
  assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==expected,(hex(pc),expected,ins)
 atoms=[atomic_case(binary,v) for v in VALUES]
 dispatch=[dispatcher_case(binary,c) for c in DISPATCH_CASES]
 report={"checkpoint":321,"original_elf_sha256":SHA,
   "original_bss_threshold_address":hex(ATOMIC),
   "original_threshold_setter_pc":hex(SETTER),"original_threshold_getter_pc":hex(GETTER),
   "original_output_helper_pc":hex(OUTPUT),
   "original_opcode_pins":len(PINS),
   "original_threshold_case_count":len(atoms),
   "original_dispatch_case_count":len(dispatch),
   "original_virtual_callback_count":sum(len(x["original_receiver_virtual_calls"]) for x in dispatch),
   "original_real_atomic_setter_getter_executed":True,
   "original_real_output_dispatch_instructions_executed":True,
   "original_receiver_method_entries_ret_stubbed":True,
   "original_secondary_logger_and_initialization_executed":False,
   "original_device_execution":False,
   "original_end_to_end_logger_return_proven":False,
   "threshold_cases":atoms,"dispatch_cases":dispatch}
 args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT321_ORIGINAL_ATOMIC_AND_DISPATCH_PASS",len(atoms),len(dispatch),report["original_virtual_callback_count"],len(PINS))
if __name__=="__main__":main()
