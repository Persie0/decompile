#!/usr/bin/env python3
"""Checkpoint354: source AddImage X3->X28 plus source provider child append.

Google Camera 8.8.225 source liblightcycle.so SHA-pinned.
The provider's original ELF R_AARCH64_RELATIVE vptr 0x40dc10
+0x60 slot 0x40dc70 resolves to 0x3450dc (186 original ARM64
instructions). This function appends an 8-byte child ptr (obtained
from caller-supplied source vptr+0x10) and a matching 36-byte
metadata row (source X2), then checks original provider-config count.

The upstream AddImage X3.vtable+0x10 and downstream X28.vtable+0x10
callees are explicitly test-only, as is the provider configuration
count callback. Original caller instructions are source-native.

The two model-specific virtual callees are explicitly test-only
RET stubs. Provider storage is preallocated so the native growth
malloc path and real child constructor are NOT claimed executed.
"""
from __future__ import annotations
import argparse,hashlib,json,struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE,UC_HOOK_MEM_WRITE,UC_HOOK_MEM_INVALID
from unicorn.arm64_const import (UC_ARM64_REG_X0,UC_ARM64_REG_X1,
 UC_ARM64_REG_X2,UC_ARM64_REG_X30,UC_ARM64_REG_SP,
 UC_ARM64_REG_X20,UC_ARM64_REG_X28,UC_ARM64_REG_X25,
 UC_ARM64_REG_X19)

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0x3450dc
FIRST_MODEL_SOURCE_CALLER=0x11d5b4
FIRST_MODEL_SOURCE_STOP=0x11d5d0
ESTIMATOR_CONCRETE_VPTR=0x3fdca0
ESTIMATOR_ADDIMAGE_VTABLE_SLOT=0x3fdcc8
ADDIMAGE_CALLER=0x11d794
ADDIMAGE_CALLER_STOP=0x11d7ac
ORIGINAL_RETURN=0x34532c
ORIGINAL_VPTR=0x40dc10
ORIGINAL_VTABLE_SLOT=ORIGINAL_VPTR+0x60
BASE=0x21000000
ESTIMATOR=BASE+0x4000
PROVIDER=BASE+0x10000
SOURCE=BASE+0x11000
UPSTREAM=BASE+0x1a000
UPSTREAM_VT=BASE+0x1b000
UPSTREAM_SOURCE_STUB=BASE+0x1c000
SOURCE_VT=BASE+0x12000
CONFIG=BASE+0x13000
CONFIG_VT=BASE+0x14000
CHILD_ROWS=BASE+0x15000
META_ROWS=BASE+0x16000
META_INPUT=BASE+0x17000
CHILD_SOURCE_STUB=BASE+0x18000
COUNT_STUB=BASE+0x19000
CHILD_FAKE_BASE=BASE+0x20000
STACK=BASE+0x28000
RET=BASE+0x29000
MAX_CAPACITY=5
PINS={
 0x11c8d0:("adrp","x8, #0x3fd000"),
 0x11c8d4:("add","x8, x8, #0xca0"),
 0x11c8e0:("str","x8, [x0]"),
 0x11d5b4:("ldr","x8, [x19]"),
 0x11d5b8:("mov","w21, w0"),
 0x11d5bc:("mov","x0, x19"),
 0x11d5c0:("ldr","x8, [x8, #0x10]"),
 0x11d5c4:("blr","x8"),
 0x11d5c8:("ldr","w8, [x20, #0x88]"),
 0x11d5cc:("mov","x28, x0"),
 0x11d5d0:("cbz","w8, #0x11d5f0"),
 0x11d794:("ldr","x0, [x20, #0x70]"),
 0x11d798:("mov","x1, x28"),
 0x11d79c:("mov","x2, x25"),
 0x11d7a0:("ldr","x8, [x0]"),
 0x11d7a4:("ldr","x8, [x8, #0x60]"),
 0x11d7a8:("blr","x8"),
 0x3450dc:("sub","sp, sp, #0x80"),
 0x3450f4:("ldr","x8, [x1]"),
 0x345100:("mov","x20, x2"),
 0x345104:("ldr","x8, [x8, #0x10]"),
 0x345108:("blr","x8"),
 0x34510c:("ldp","x25, x8, [x19, #0x30]"),
 0x34511c:("str","x21, [x25], #8"),
 0x345120:("str","x25, [x19, #0x30]"),
 0x3451bc:("stur","x21, [x25, #-8]"),
 0x3451c0:("ldp","x8, x9, [x19, #0x18]"),
 0x3451cc:("ldp","q1, q0, [x20]"),
 0x3451d0:("add","x23, x8, #0x24"),
 0x3451d4:("ldr","w9, [x20, #0x20]"),
 0x3451d8:("stp","q1, q0, [x8]"),
 0x3451dc:("str","w9, [x8, #0x20]"),
 0x3451e0:("str","x23, [x19, #0x18]"),
 0x3452c4:("ldr","x8, [x19, #0x10]"),
 0x3452c8:("mov","x11, #0x8e39"),
 0x3452ec:("asr","x20, x9, #3"),
 0x3452f0:("cmp","x20, x1"),
 0x3452f4:("b.ne","#0x345330"),
 0x3452f8:("ldr","x0, [x19, #8]"),
 0x345300:("ldr","x8, [x8, #0x20]"),
 0x345304:("blr","x8"),
 0x345308:("sxtw","x1, w0"),
 0x34530c:("cmp","x20, x1"),
 0x345310:("b.ne","#0x34536c"),
 0x34532c:("ret",""),
}
def original_case(raw,count):
 vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 lo=0x10000
 mapped=((len(raw)-lo+0xfff)//0x1000)*0x1000
 vm.mem_map(lo,mapped)
 vm.mem_write(lo,raw[lo:])
 vm.mem_map(BASE,0x30000)
 vm.mem_write(RET,bytes.fromhex("c0035fd6"))
 vm.mem_write(CHILD_SOURCE_STUB,bytes.fromhex("c0035fd6"))
 vm.mem_write(COUNT_STUB,bytes.fromhex("c0035fd6"))
 vm.mem_write(UPSTREAM_SOURCE_STUB,bytes.fromhex("c0035fd6"))
 vm.mem_write(UPSTREAM,struct.pack("<Q",UPSTREAM_VT))
 vm.mem_write(UPSTREAM_VT+0x10,struct.pack("<Q",UPSTREAM_SOURCE_STUB))
 vm.mem_write(ESTIMATOR,struct.pack("<Q",ESTIMATOR_CONCRETE_VPTR))
 vm.mem_write(ESTIMATOR+0x70,struct.pack("<Q",PROVIDER))
 vm.mem_write(PROVIDER,struct.pack("<Q",ORIGINAL_VPTR))
 # Explicitly source-resolve only the provider+0x60 target. Other
 # vtable slots are irrelevant for this bounded native call.
 vm.mem_write(ORIGINAL_VTABLE_SLOT,struct.pack("<Q",ENTRY))
 vm.mem_write(PROVIDER+8,struct.pack("<Q",CONFIG))
 vm.mem_write(PROVIDER+0x10,struct.pack("<QQQ",
     META_ROWS,META_ROWS,META_ROWS+36*MAX_CAPACITY))
 vm.mem_write(PROVIDER+0x28,struct.pack("<QQQ",
     CHILD_ROWS,CHILD_ROWS,CHILD_ROWS+8*MAX_CAPACITY))
 vm.mem_write(SOURCE,struct.pack("<Q",SOURCE_VT))
 vm.mem_write(SOURCE_VT+0x10,struct.pack("<Q",CHILD_SOURCE_STUB))
 vm.mem_write(CONFIG,struct.pack("<Q",CONFIG_VT))
 vm.mem_write(CONFIG_VT+0x20,struct.pack("<Q",COUNT_STUB))
 pointers=[];rows=[];steps=[]
 original_pc_hits=[];wrote=[];invalid=[]
 expected=0
 def on_code(u,pc,size,_):
  original_pc_hits.append(pc)
  if pc in (RET,ADDIMAGE_CALLER_STOP,FIRST_MODEL_SOURCE_STOP):
   u.emu_stop()
   return
  if pc==UPSTREAM_SOURCE_STUB:
   u.reg_write(UC_ARM64_REG_X0,SOURCE)
  if pc==CHILD_SOURCE_STUB:
   u.reg_write(UC_ARM64_REG_X0,CHILD_FAKE_BASE+0x68*expected)
  if pc==COUNT_STUB:
   u.reg_write(UC_ARM64_REG_X0,expected+1)
 def on_write(u,access,addr,size,value,_):
  if (CHILD_ROWS<=addr<CHILD_ROWS+8*MAX_CAPACITY or
      META_ROWS<=addr<META_ROWS+36*MAX_CAPACITY):
   wrote.append([hex(addr),size])
 def on_invalid(u,access,addr,size,value,_):
  invalid.append([access,hex(addr),size])
  return False
 vm.hook_add(UC_HOOK_CODE,on_code)
 vm.hook_add(UC_HOOK_MEM_WRITE,on_write)
 vm.hook_add(UC_HOOK_MEM_INVALID,on_invalid)
 for i in range(count):
  expected=i
  original_pc_hits.clear()
  wrote.clear()
  child=CHILD_FAKE_BASE+0x68*i
  meta=bytes((j*13+i*7+19)&0xff for j in range(36))
  vm.mem_write(META_INPUT,meta)
  vm.reg_write(UC_ARM64_REG_SP,STACK)
  vm.reg_write(UC_ARM64_REG_X30,RET)
  vm.reg_write(UC_ARM64_REG_X20,ESTIMATOR)
  vm.reg_write(UC_ARM64_REG_X28,0)
  vm.reg_write(UC_ARM64_REG_X19,UPSTREAM)
  vm.reg_write(UC_ARM64_REG_X25,META_INPUT)
  vm.reg_write(UC_ARM64_REG_X0,PROVIDER)
  vm.reg_write(UC_ARM64_REG_X1,SOURCE)
  vm.reg_write(UC_ARM64_REG_X2,META_INPUT)
  # Bounded original AddImage call on X3.vtable+0x10,
  # followed by original 0x11d5cc MOV X28,X0.
  # Synthetic upstream object supplies vtable method (TEST RET STUB).
  try:
   vm.emu_start(FIRST_MODEL_SOURCE_CALLER,FIRST_MODEL_SOURCE_STOP+4,
                timeout=2_000_000,count=40)
  except Exception:
   print("CHECKPOINT354_FIRST_MODEL_SOURCE_DIAGNOSTIC",count,i,
         [hex(pc) for pc in original_pc_hits],invalid[-5:])
   raise
  expected_first_pcs=[0x11d5b4,0x11d5b8,0x11d5bc,0x11d5c0,
                       0x11d5c4,UPSTREAM_SOURCE_STUB,
                       0x11d5c8,0x11d5cc,0x11d5d0]
  assert original_pc_hits==expected_first_pcs,(count,i,original_pc_hits)
  assert vm.reg_read(UC_ARM64_REG_X28)==SOURCE,(count,i,"original first +0x10 supplied X28")
  first_stage_pc_hooks=len(original_pc_hits)
  original_pc_hits.clear()
  try:
   vm.emu_start(ADDIMAGE_CALLER,ADDIMAGE_CALLER_STOP+4,
                timeout=2_000_000,count=500)
  except Exception:
   print("CHECKPOINT353_NATIVE_APPEND_DIAGNOSTIC",count,i,
         [hex(pc) for pc in original_pc_hits[-50:]],invalid[-5:])
   raise
  assert original_pc_hits[0]==ADDIMAGE_CALLER and original_pc_hits[-1]==ADDIMAGE_CALLER_STOP,(count,i,original_pc_hits)
  assert original_pc_hits.count(ADDIMAGE_CALLER+0x14)==1,(count,i,"original AddImage +0x60 BLR")
  assert original_pc_hits.count(ENTRY)==1,(count,i,"source original provider append vtable target")
  assert vm.reg_read(UC_ARM64_REG_X20)==ESTIMATOR,(count,i,"AddImage estimator receiver preserved")
  assert vm.reg_read(UC_ARM64_REG_X28)==SOURCE,(count,i,"AddImage source receiver preserved")
  assert vm.reg_read(UC_ARM64_REG_X25)==META_INPUT,(count,i,"AddImage metadata receiver preserved")
  assert struct.unpack("<Q",bytes(vm.mem_read(ESTIMATOR,8)))[0]==ESTIMATOR_CONCRETE_VPTR,(count,i,"source original concrete estimator vptr preserved")
  assert struct.unpack("<Q",bytes(vm.mem_read(ESTIMATOR+0x70,8)))[0]==PROVIDER,(count,i,"source original estimator provider owner preserved")
  assert original_pc_hits.count(CHILD_SOURCE_STUB)==1,(count,i,"child virtual stub count")
  assert original_pc_hits.count(COUNT_STUB)==1,(count,i,"config count virtual stub count")
  assert original_pc_hits.count(0x34511c)==1,(count,i,"append pointer original instruction")
  assert original_pc_hits.count(0x3451dc)==1,(count,i,"write metadata original instruction")
  assert original_pc_hits.count(ORIGINAL_RETURN)==1,(count,i,"source original return")
  assert not invalid,(count,i,invalid)
  ptrhdr=struct.unpack("<QQQ",bytes(vm.mem_read(PROVIDER+0x28,24)))
  mthdr=struct.unpack("<QQQ",bytes(vm.mem_read(PROVIDER+0x10,24)))
  assert ptrhdr==(CHILD_ROWS,CHILD_ROWS+8*(i+1),
                  CHILD_ROWS+8*MAX_CAPACITY),(count,i,"native child vector")
  assert mthdr==(META_ROWS,META_ROWS+36*(i+1),
                 META_ROWS+36*MAX_CAPACITY),(count,i,"native 36-byte metadata vector")
  actual=struct.unpack("<Q",bytes(vm.mem_read(CHILD_ROWS+i*8,8)))[0]
  observed=bytes(vm.mem_read(META_ROWS+i*36,36))
  assert actual==child,(count,i,hex(actual),hex(child))
  assert observed==meta,(count,i,"native exact 36-byte metadata")
  pointers.append(child)
  rows.append(meta.hex())
  assert list(struct.unpack("<"+"Q"*(i+1),bytes(vm.mem_read(CHILD_ROWS,8*(i+1)))))==pointers
  assert bytes(vm.mem_read(META_ROWS,36*(i+1))).hex()=="".join(rows)
  steps.append({
   "append_index":i,
   "original_addimage_first_source_virtual_call_pc":"0x11d5c4",
   "original_addimage_first_source_stage_pc_hooks_including_stop":first_stage_pc_hooks,
   "original_addimage_first_source_stage_real_caller_executed":True,
   "original_addimage_first_source_vtable_callee_test_stubbed":True,
   "original_addimage_first_source_returned_x28":hex(SOURCE),
   "source_original_estimator_concrete_vptr":hex(ESTIMATOR_CONCRETE_VPTR),
   "source_original_addimage_caller_entry_pc":hex(ADDIMAGE_CALLER),
   "source_original_addimage_original_blr_pc":"0x11d7a8",
   "source_original_addimage_resume_stop_pc":hex(ADDIMAGE_CALLER_STOP),
   "source_original_addimage_estimator_plus_0x70_provider":True,
   "source_original_method_entry_pc":hex(ENTRY),
   "source_original_method_return_pc":hex(ORIGINAL_RETURN),
   "source_original_pointer_appended":hex(child),
   "original_provider_pointer_vector_length":i+1,
   "original_provider_metadata_36_byte_vector_length":i+1,
   "source_original_metadata_36_bytes_hex":meta.hex(),
   "source_original_child_virtual_plus_0x10_test_stub":True,
   "source_original_config_virtual_plus_0x20_test_stub":True,
   "source_original_child_data_test_supplied":True,
   "source_original_pointer_and_metadata_bytes_exact":True,
   "source_original_full_method_source_executed":True,
   "source_original_original_vm_instruction_hooks_including_synthetic_return":len(original_pc_hits),
  })
 return {
  "requested_count":count,
  "source_original_addimage_first_source_virtual_caller_original_ARM64_executed":True,
  "source_original_two_model_source_virtual_plus10_callees_test_stubbed":True,
  "source_original_addimage_real_estimator_plus70_blr_executed":True,
  "source_original_full_provider_append_0x3450dc_executed":True,
  "original_appends":steps,
  "source_original_final_child_pointer_values":[hex(p) for p in pointers],
  "source_original_final_metadata_36_bytes_rows":rows,
  "source_original_provider_child_pointer_array_grew":False,
  "source_original_provider_metadata_array_grew":False,
  "source_original_method_real_child_constructors_executed":False,
 }
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint353-native-provider-append.json"))
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,expected in PINS.items():
  ins=list(cs.disasm(raw[pc:pc+4],pc))
  assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==expected,(hex(pc),expected,ins)
 cases=[original_case(raw,n) for n in (0,1,2,3,5)]
 assert sum(len(c["original_appends"]) for c in cases)==11
 report={
  "checkpoint":354,"original_elf_sha256":SHA,
  "source_original_opcode_pins":len(PINS),
  "source_original_estimator_vptr_va":hex(ESTIMATOR_CONCRETE_VPTR),
  "source_original_estimator_addimage_vtable_slot_va":hex(ESTIMATOR_ADDIMAGE_VTABLE_SLOT),
  "source_original_estimator_addimage_slot_target_pc":"0x11d570",
  "source_original_first_source_virtual_method_callee_test_stubbed":True,
  "source_original_real_model_source_concrete_vtable_proven":False,
  "source_original_provider_vptr_va":hex(ORIGINAL_VPTR),
  "source_original_provider_append_slot_va":hex(ORIGINAL_VTABLE_SLOT),
  "source_original_provider_append_method_pc":hex(ENTRY),
  "source_original_provider_child_vector_offset_bytes":40,
  "source_original_provider_metadata_vector_offset_bytes":16,
  "source_original_pointer_stride_bytes":8,
  "source_original_metadata_stride_bytes":36,
  "source_original_virtual_child_constructor_still_stubbed":True,
  "source_original_virtual_config_count_still_stubbed":True,
  "source_original_getter_rust_executed":False,
  "source_original_real_children_vtable_proven":False,
  "source_original_nonpreallocated_growth_executed":False,
  "source_original_0x3450dc_entire_normal_return_path_executed":True,
  "source_original_original_upstream_source_virtual_call_pc":"0x11d5c4",
  "source_original_original_addimage_x28_pc":"0x11d5cc",
  "source_original_original_provider_source_virtual_call_pc":"0x345108",
  "source_original_addimage_concrete_provider_dispatch_executed":True,
  "source_original_full_addimage_body_executed":False,
  "source_original_case_count":len(cases),
  "source_original_total_appends":11,
  "cases":cases,
 }
 args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 for c in cases:
  print("CHECKPOINT354_NATIVE_SOURCE_CHAIN_CASE_PASS",c["requested_count"],
        len(c["original_appends"]))
 print("CHECKPOINT354_ORIGINAL_TWO_STAGE_ADDIMAGE_SOURCE_PASS",
       len(PINS),len(cases),sum(len(c["original_appends"]) for c in cases))
if __name__=="__main__":main()
