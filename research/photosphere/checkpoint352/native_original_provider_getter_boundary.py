#!/usr/bin/env python3
"""Checkpoint352 execute ORIGINAL GCam ARM64 provider getter 0x3448d0.

Native original provider constructor at 0x343e74 installs vptr 0x40dc10.
ELF R_AARCH64_RELATIVE at 0x40dc38 -> 0x3448d0.
The real getter accepts (X0=provider, W1=signed image index) and
returns child pointer from provider+0x28 std::vector of 8-byte elements.

This executes all original success instructions, or the ORIGINAL
negative / out-of-range branch to its FIRST diagnostic PC (no
Android exception backend executed). Synthetic pointer table only.
"""
from __future__ import annotations
import argparse,hashlib,json,struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm64_const import UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X30,UC_ARM64_REG_SP
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0x3448d0
GETTER_LAST=0x344900
NEGATIVE_DIAGNOSTIC=0x344904
OUT_OF_RANGE_DIAGNOSTIC=0x34493c
PROVIDER=0x230100
CHILD_POINTERS=0x230300
CHILD_BASE=0x230800
CHILD_STRIDE=0x38
STACK=0x231c00
RET=0x233000
PINS={
 0x3448d0:("sub","sp, sp, #0x40"),
 0x3448d4:("str","x30, [sp, #0x30]"),
 0x3448d8:("tbnz","w1, #0x1f, #0x344904"),
 0x3448dc:("ldp","x8, x9, [x0, #0x28]"),
 0x3448e0:("mov","w0, w1"),
 0x3448e4:("sub","x9, x9, x8"),
 0x3448e8:("lsr","x10, x9, #3"),
 0x3448ec:("cmp","w10, w1"),
 0x3448f0:("b.le","#0x34493c"),
 0x3448f4:("ldr","x0, [x8, x0, lsl #3]"),
 0x3448f8:("ldr","x30, [sp, #0x30]"),
 0x3448fc:("add","sp, sp, #0x40"),
 0x344900:("ret",""),
}
LENGTHS=[0,1,2,3,5,20]
def one(raw, count, signed_index):
 vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 vm.mem_map(0x340000,0x10000)
 vm.mem_write(0x340000,raw[0x340000:0x350000])
 vm.mem_map(0x230000,0x4000)
 vm.mem_write(RET,bytes.fromhex("c0035fd6"))
 vm.mem_write(PROVIDER+0x28,struct.pack("<QQQ",
    CHILD_POINTERS,CHILD_POINTERS+count*8,CHILD_POINTERS+count*8))
 ptrs=[CHILD_BASE+CHILD_STRIDE*i for i in range(count)]
 for i,child in enumerate(ptrs):
  vm.mem_write(CHILD_POINTERS+8*i,struct.pack("<Q",child))
 original_provider_header=bytes(vm.mem_read(PROVIDER+0x28,24))
 original_ptrs=bytes(vm.mem_read(CHILD_POINTERS,8*count))
 vm.reg_write(UC_ARM64_REG_SP,STACK)
 vm.reg_write(UC_ARM64_REG_X0,PROVIDER)
 vm.reg_write(UC_ARM64_REG_X1,signed_index&0xffffffff)
 vm.reg_write(UC_ARM64_REG_X30,RET)
 pcs=[];writes=[]
 stop=RET if 0<=signed_index<count else (
  NEGATIVE_DIAGNOSTIC if signed_index<0 else OUT_OF_RANGE_DIAGNOSTIC)
 def code(u,pc,size,_):
  pcs.append(pc)
  if pc in (RET,NEGATIVE_DIAGNOSTIC,OUT_OF_RANGE_DIAGNOSTIC):
   u.emu_stop()
 def write(u,access,addr,size,value,_):
  if PROVIDER<=addr<PROVIDER+0x40 or CHILD_POINTERS<=addr<CHILD_POINTERS+count*8:
   writes.append([hex(addr),size])
 vm.hook_add(UC_HOOK_CODE,code)
 vm.hook_add(UC_HOOK_MEM_WRITE,write)
 vm.emu_start(ENTRY,stop+4,timeout=1_000_000,count=80)
 assert pcs and pcs[-1]==stop,(count,signed_index,[hex(p) for p in pcs])
 if stop==RET:
  expected=list(range(ENTRY,GETTER_LAST+4,4))+[RET]
  assert pcs==expected,(count,signed_index,pcs)
  assert vm.reg_read(UC_ARM64_REG_X0)==ptrs[signed_index],(count,signed_index,"wrong native selected pointer")
 elif stop==NEGATIVE_DIAGNOSTIC:
  assert pcs==[ENTRY,ENTRY+4,ENTRY+8,NEGATIVE_DIAGNOSTIC],(count,signed_index,pcs)
 else:
  assert pcs==list(range(ENTRY,0x3448f0+4,4))+[OUT_OF_RANGE_DIAGNOSTIC],(count,signed_index,pcs)
 assert not writes,(count,signed_index,writes)
 assert bytes(vm.mem_read(PROVIDER+0x28,24))==original_provider_header
 assert bytes(vm.mem_read(CHILD_POINTERS,8*count))==original_ptrs
 return {
  "count":count,"signed_index":signed_index,
  "original_getter_success":stop==RET,
  "original_getter_pc_stop":hex(stop),
  "source_original_executed_pc_count_including_stop":len(pcs),
  "original_getter_native_returned_pointer":hex(ptrs[signed_index]) if stop==RET else None,
  "original_child_pointer_vector_unchanged":True,
  "original_provider_vector_header_unchanged":True,
  "original_diagnostic_handler_executed":False,
 }
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint352-getter-boundary.json"))
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,expected in PINS.items():
  got=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(got)==1 and (got[0].mnemonic,got[0].op_str)==expected,(hex(pc),expected,got)
 cases=[]
 for count in LENGTHS:
  indexes=sorted(set([-2147483648,-5,-1,0,1,2,3,4,count-1,count,count+1,19,20,2147483647]))
  for index in indexes:
   cases.append(one(raw,count,index))
 good=sum(c["original_getter_success"] for c in cases)
 bad=len(cases)-good
 assert good>0 and bad>0 and len(cases)>65,(good,bad)
 report={
  "checkpoint":352,"original_elf_sha256":SHA,
  "source_original_getter_entry_pc":hex(ENTRY),
  "source_original_provider_vtable_va":"0x40dc10",
  "source_original_provider_getter_slot_va":"0x40dc38",
  "source_original_getter_source_opcode_pins":len(PINS),
  "source_original_native_arm64_getter_executed":True,
  "source_original_negative_input_diagnostic_pc":hex(NEGATIVE_DIAGNOSTIC),
  "source_original_nonnegative_out_of_range_diagnostic_pc":hex(OUT_OF_RANGE_DIAGNOSTIC),
  "source_original_diagnostic_handlers_executed":False,
  "source_original_child_data_test_supplied":True,
  "source_original_getter_vector_modified":False,
  "source_original_model_real_child_vtables_proven":False,
  "case_count":len(cases),"valid_count":good,"invalid_count":bad,
  "cases":cases,
 }
 args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 for x in cases:
  print("CHECKPOINT352_BOUNDARY_CASE_PASS",x["count"],x["signed_index"],
        x["original_getter_pc_stop"],x["original_getter_native_returned_pointer"])
 print("CHECKPOINT352_BOUNDARY_GETTER_SOURCE_PASS",len(cases),good,bad,len(PINS))
if __name__=="__main__":
 main()
