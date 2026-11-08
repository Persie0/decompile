#!/usr/bin/env python3
"""Checkpoint355 original ARM64 wrapper vtable+0x28 dispatch to AddImage.

Source-original wrapper at 0x11bed8..0x11bef4 reads
receiver owner+0x48, X3 owner+0x58, X4=X19+0x18,
and dynamically BLR through original estimator vptr+0x28.
Run actual GCam ARM64 bytes with ORIGINAL ELF
R_AARCH64_RELATIVE vptr slot 0x3fdcc8 -> 0x11d570,
using synthetic wrapper owner and estimator/model pointers.

Stop BEFORE original AddImage entry 0x11d570 executes.
This proves exact ABI at vtable boundary, not actual
constructor, model source implementation, full AddImage
execution or real-camera pixel parity.
"""
from __future__ import annotations
import argparse,hashlib,json,struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm64_const import (UC_ARM64_REG_X0,UC_ARM64_REG_X1,
 UC_ARM64_REG_X2,UC_ARM64_REG_X3,UC_ARM64_REG_X4,
 UC_ARM64_REG_X19,UC_ARM64_REG_X20,UC_ARM64_REG_SP)
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
START=0x11bed8
ADDIMAGE=0x11d570
VPTR=0x3fdca0
SLOT=0x3fdcc8
BASE=0x21200000
OWNER=BASE+0x1000
ESTIMATOR=BASE+0x2000
MODEL_SOURCE=BASE+0x3000
IMAGE_DATA=BASE+0x4000
STACK=BASE+0x1f000
PINS={
 0x11bed8:("ldr","x0, [x20, #0x48]"),
 0x11bedc:("add","x4, x19, #0x18"),
 0x11bee0:("ldr","x3, [x20, #0x58]"),
 0x11bee4:("mov","x1, sp"),
 0x11bee8:("mov","x2, x19"),
 0x11beec:("ldr","x8, [x0]"),
 0x11bef0:("ldr","x8, [x8, #0x28]"),
 0x11bef4:("blr","x8"),
}
def run_case(raw,index):
 vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 lo=0x10000
 vm.mem_map(lo,((len(raw)-lo+4095)//4096)*4096)
 vm.mem_write(lo,raw[lo:])
 vm.mem_map(BASE,0x30000)
 owner=OWNER+index*0x100
 est=ESTIMATOR+index*0x100
 model=MODEL_SOURCE+index*0x100
 inp=IMAGE_DATA+index*0x100
 vm.mem_write(owner+0x48,struct.pack("<Q",est))
 vm.mem_write(owner+0x58,struct.pack("<Q",model))
 vm.mem_write(est,struct.pack("<Q",VPTR))
 vm.mem_write(SLOT,struct.pack("<Q",ADDIMAGE))
 metadata=bytes((i*11+index*23+7)&0xff for i in range(36))
 vm.mem_write(inp+0x18,metadata)
 snap_owner=bytes(vm.mem_read(owner+0x48,24))
 snap_metadata=bytes(vm.mem_read(inp+0x18,36))
 vm.reg_write(UC_ARM64_REG_X19,inp)
 vm.reg_write(UC_ARM64_REG_X20,owner)
 vm.reg_write(UC_ARM64_REG_SP,STACK)
 vm.reg_write(UC_ARM64_REG_X0,0)
 vm.reg_write(UC_ARM64_REG_X1,0)
 vm.reg_write(UC_ARM64_REG_X2,0)
 vm.reg_write(UC_ARM64_REG_X3,0)
 vm.reg_write(UC_ARM64_REG_X4,0)
 pcs=[];writes=[]
 def on_code(u,pc,size,_):
  pcs.append(pc)
  if pc==ADDIMAGE:u.emu_stop()
 def on_write(u,access,addr,size,value,_):
  writes.append([hex(addr),size])
 vm.hook_add(UC_HOOK_CODE,on_code)
 vm.hook_add(UC_HOOK_MEM_WRITE,on_write)
 vm.emu_start(START,ADDIMAGE+4,timeout=1_000_000,count=48)
 assert pcs==list(range(START,START+len(PINS)*4,4))+[ADDIMAGE],(index,[hex(x) for x in pcs])
 assert (vm.reg_read(UC_ARM64_REG_X0),vm.reg_read(UC_ARM64_REG_X1),
         vm.reg_read(UC_ARM64_REG_X2),vm.reg_read(UC_ARM64_REG_X3),
         vm.reg_read(UC_ARM64_REG_X4))==(est,STACK,inp,model,inp+0x18),(index,"native ABI mismatch")
 assert not writes,(index,writes)
 assert bytes(vm.mem_read(owner+0x48,24))==snap_owner
 assert bytes(vm.mem_read(inp+0x18,36))==snap_metadata
 assert struct.unpack("<Q",bytes(vm.mem_read(est,8)))[0]==VPTR
 return {
  "case":index,
  "original_wrapper_owner":hex(owner),
  "original_estimator_receiver_x0":hex(est),
  "original_source_stack_x1":hex(STACK),
  "original_source_image_record_x2":hex(inp),
  "original_model_source_x3":hex(model),
  "original_36byte_metadata_x4":hex(inp+0x18),
  "original_metadata_bytes_exact":metadata.hex(),
  "source_original_addimage_target_pc":hex(ADDIMAGE),
  "source_original_caller_8_instructions_executed":True,
  "source_original_addimage_entry_stop_hook_only":True,
  "source_original_pc_count_including_stop":len(pcs),
  "source_original_memory_unchanged":True,
  "source_original_real_model_source_vtable_unproven":True,
 }
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint355-native-wrapper-addimage.json"))
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,pin in PINS.items():
  ins=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==pin,(hex(pc),pin,ins)
 with args.elf.open("rb") as fd:
  elf=ELFFile(fd)
  reloc=[]
  for sec in elf.iter_sections():
   if not isinstance(sec,RelocationSection):continue
   for x in sec.iter_relocations():
    if int(x["r_offset"])==SLOT:
     reloc.append((int(x["r_info_type"]),
                   int(x["r_addend"]) if x.is_RELA() else None))
  assert reloc==[(1027,ADDIMAGE)],reloc
 cases=[run_case(raw,i) for i in range(7)]
 result={
  "checkpoint":355,"original_elf_sha256":SHA,
  "source_original_exact_opcode_pins":len(PINS),
  "source_original_native_wrapper_caller_pc":hex(START),
  "source_original_estimator_concrete_vptr":hex(VPTR),
  "source_original_estimator_addimage_vtable_slot":hex(SLOT),
  "source_original_addimage_method_pc":hex(ADDIMAGE),
  "source_original_source_executed_callsite_instruction_count":len(PINS),
  "source_original_original_AddImage_body_executed":False,
  "source_original_wrapper_constructor_body_executed":False,
  "source_original_real_model_source_virtual_methods_executed":False,
  "source_original_virtual_dispatch_target_verified_via_ELF_relocation":True,
  "source_original_abi_case_count":len(cases),
  "source_original_cases":cases,
 }
 args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
 for case in cases:
  print("CHECKPOINT355_NATIVE_WRAPPER_ABI_CASE_PASS",case["case"],
        case["original_estimator_receiver_x0"],case["original_model_source_x3"])
 print("CHECKPOINT355_ORIGINAL_WRAPPER_TO_ADDIMAGE_SOURCE_PASS",
       len(PINS),len(cases),hex(ADDIMAGE))
if __name__=="__main__":
 main()
