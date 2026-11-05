#!/usr/bin/env python3
"""Checkpoint320: source-execute original severity-1 logging finalizer and writer.

Unmodified original 0x3b6b58 finalizer + 0x3b6ba0 writer code executes
through real return instructions for synthetic message severity 0/1/2
with source constructor's flag [record+0x8a]==0. Four nested helper
entries (threshold, formatter/emitter, writer cleanup, errno, record
teardown) are replaced by explicit returning test shims. This proves
conditional return edges, NOT actual Android logger behavior.
"""
import argparse, hashlib, json, struct
from pathlib import Path

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
FINALIZER=0x3b6b58
WRITER=0x3b6ba0
THRESHOLD=0x3b87f4
THRESHOLD_ATOMIC_LOAD=0x3b87fc
THRESHOLD_STORAGE=0x42d854
WRITE_LOG=0x3b67cc
FLUSH=0x3b70b8
DESTROY=0x3b6ce4
ERRNO=0x3fc090
FINAL_RET=0x3b6b9c
WRITER_RET=0x3b6ce0
HALT=0x230200
OUTPUT=0x3b8144
META_DETACH=0x3d1270
FREE=0x3f1a98
SHIMS=(WRITE_LOG,OUTPUT,META_DETACH,FREE,ERRNO)
PINS={
 0x3b87f4:("adrp","x8, #0x42d000"),
 0x3b87f8:("add","x8, x8, #0x854"),
 0x3b87fc:("ldar","w0, [x8]"),
 0x3b8800:("ret",""),
 0x3b6b68:("ldr","x8, [x20, #8]!"),
 0x3b6b6c:("ldr","w8, [x8, #0x28]"),
 0x3b6b70:("cmp","w8, #1"),
 0x3b6b74:("b.lt","#0x3b6b80"),
 0x3b6b7c:("bl","#0x3b6ba0"),
 0x3b6b84:("bl","#0x3b6ce4"),
 0x3b6b8c:("bl","#0x3fc090"),
  0x3b6b9c:("ret",""),
 0x3b6bb4:("ldr","w20, [x8, #0x28]"),
 0x3b6bb8:("bl","#0x3b87f4"),
 0x3b6bbc:("cmp","w20, w0"),
 0x3b6bc0:("b.lt","#0x3b6cd4"),
 0x3b6bc8:("ldrb","w9, [x8, #0x8a]"),
 0x3b6bcc:("cbz","w9, #0x3b6c74"),
 0x3b6c74:("ldr","w8, [x8, #0x28]"),
 0x3b6c78:("cmp","w8, #3"),
 0x3b6c7c:("b.ne","#0x3b6cb0"),
 0x3b6cb4:("bl","#0x3b67cc"),
 0x3b6cd0:("bl","#0x3b70b8"),
 0x3b6ce0:("ret",""),
 0x3b70c8:("cmp","w8, #3"),
 0x3b70cc:("b.ne","#0x3b70e0"),
 0x3b7100:("bl","#0x3b8144"),
 0x3b710c:("cmp","w8, #3"),
 0x3b7110:("b.ne","#0x3b711c"),
 0x3b7120:("ret",""),
 0x3b6cec:("str","xzr, [x0]"),
 0x3b6cf8:("bl","#0x3d1270"),
 0x3b6d24:("b","#0x3f1a98"),
}
CASES=[
 ("below_min_severity_0",0,0),
 ("severity_1_threshold_0",1,0),
 ("severity_1_threshold_1",1,1),
 ("severity_1_threshold_2",1,2),
 ("severity_1_threshold_3",1,3),
 ("severity_2_threshold_1",2,1),
 ("severity_2_threshold_2",2,2),
 ("severity_2_threshold_3",2,3),
 ("severity_0_threshold_2",0,2),
]
def run(binary,case):
 from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
 from unicorn.arm64_const import UC_ARM64_REG_SP,UC_ARM64_REG_X0,UC_ARM64_REG_X30
 name,level,threshold=case
 vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 vm.mem_map(0x3b6000,0x3000)
 vm.mem_write(0x3b6000,binary[0x3b6000:0x3b9000])
 vm.mem_map(0x3d1000,0x1000)
 vm.mem_map(0x3f1000,0x1000)
 vm.mem_map(0x3fc000,0x1000)
 vm.mem_write(0x3fc000,binary[0x3fc000:0x3fd000])
 ret=b"\xc0\x03\x5f\xd6"
 for entry in SHIMS:vm.mem_write(entry,ret)
 vm.mem_map(0x230000,0x1000)
 vm.mem_write(HALT,ret)
 vm.mem_map(0x240000,0x9000)
 vm.mem_map(0x250000,0x2000)
 vm.mem_map(0x42d000,0x1000)
 vm.mem_write(THRESHOLD_STORAGE,struct.pack("<I",threshold))
 sp=0x250800
 outer=0x240100
 backing=0x241000
 errptr=0x247100
 previous_errno=71
 initial_errno=-99
 vm.mem_write(outer,struct.pack("<iIQQ",previous_errno,0,backing,0))
 vm.mem_write(backing+0x28,struct.pack("<i",level))
 vm.mem_write(backing+0x8a,b"\x00")
 vm.mem_write(backing+0x3c58,struct.pack("<Q",backing+0x1c0))
 vm.mem_write(errptr,struct.pack("<i",initial_errno))
 vm.reg_write(UC_ARM64_REG_SP,sp)
 vm.reg_write(UC_ARM64_REG_X0,outer)
 vm.reg_write(UC_ARM64_REG_X30,HALT)
 pcs=[]
 calls=[]
 def cb(uc,pc,size,ignored):
  pcs.append(pc)
  if pc in SHIMS:
   calls.append({"target":hex(pc),"return_to":hex(uc.reg_read(UC_ARM64_REG_X30))})

   if pc==ERRNO:uc.reg_write(UC_ARM64_REG_X0,errptr)
  if pc==HALT:uc.emu_stop()
 vm.hook_add(UC_HOOK_CODE,cb)
 vm.emu_start(FINALIZER,HALT+4,timeout=1000000,count=350)
 assert pcs and pcs[-1]==HALT,(name,[hex(pc) for pc in pcs[-30:]])
 writer_entered=WRITER in pcs
 writer_returned=WRITER_RET in pcs
 finalizer_returned=FINAL_RET in pcs
 expected_writer=level>=1
 expected_emit=expected_writer and level>=threshold
 assert writer_entered==expected_writer,(name,writer_entered)
 assert writer_returned==expected_writer,(name,writer_returned)
 assert finalizer_returned,(name,finalizer_returned)
 assert (WRITE_LOG in pcs)==expected_emit,(name,"writer",WRITE_LOG in pcs,expected_emit)
 assert (FLUSH in pcs)==expected_emit,(name,FLUSH in pcs,expected_emit)
 assert (OUTPUT in pcs)==expected_emit,(name,OUTPUT in pcs,expected_emit)
 assert (0x3b7120 in pcs)==expected_emit,(name,0x3b7120 in pcs,expected_emit)
 assert 0x3b70d0 not in pcs and 0x3b7114 not in pcs,(name,"special level-3 flush path")
 assert (THRESHOLD in pcs)==expected_writer,(name,THRESHOLD in pcs)
 assert (THRESHOLD_ATOMIC_LOAD in pcs)==expected_writer,(name,"original atomic threshold read")
 assert (DESTROY in pcs) and (ERRNO in pcs),(name,pcs[-20:])
 assert (META_DETACH in pcs) and (FREE in pcs),(name,"real destructor tail source")
 assert struct.unpack("<Q",bytes(vm.mem_read(outer+8,8)))[0]==0,(name,"original destructor clears owner pointer")
 assert 0x3b6c80 not in pcs and 0x3b8764 not in pcs,(name,"fatal branch")
 assert bytes(vm.mem_read(errptr,4))==struct.pack("<i",previous_errno),(name,"errno restoration")
 assert vm.reg_read(UC_ARM64_REG_SP)==sp,(name,"stack")
 return {"name":name,"initial_stored_severity":level,
   "synthetic_writer_threshold":threshold,
   "original_constructor_zero_content_flag":True,
   "initial_errno":initial_errno,
   "saved_errno":previous_errno,
   "final_errno":struct.unpack("<i",bytes(vm.mem_read(errptr,4)))[0],
   "original_threshold_load_address":hex(THRESHOLD_STORAGE),
   "original_threshold_ldar_pc":hex(THRESHOLD_ATOMIC_LOAD),
   "original_threshold_getter_executed":expected_writer,
   "original_writer_entered":writer_entered,
   "original_writer_ret_executed":writer_returned,
   "original_formatter_emitter_shims_entered":expected_emit,
   "original_flush_source_executed":expected_emit,
   "original_destructor_source_executed":True,
   "original_source_owner_pointer_after_destruct":struct.unpack("<Q",bytes(vm.mem_read(outer+8,8)))[0],
   "original_finalizer_ret_executed":finalizer_returned,
   "original_level_3_special_branch_entered":False,
   "original_function_helper_shim_calls":calls,
   "original_instruction_trace":[hex(pc) for pc in pcs]}
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint320-original-level1-logger.json"))
 args=p.parse_args()
 binary=args.elf.read_bytes()
 assert hashlib.sha256(binary).hexdigest()==SHA
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for addr,expected in PINS.items():
  dis=list(cs.disasm(binary[addr:addr+4],addr))
  assert len(dis)==1 and (dis[0].mnemonic,dis[0].op_str)==expected,(hex(addr),expected,dis)
 results=[run(binary,case) for case in CASES]
 report={"checkpoint":320,"original_elf_sha256":SHA,
   "original_finalizer_entry":"0x3b6b58",
   "original_writer_entry":"0x3b6ba0",
   "original_writer_return":"0x3b6ce0",
   "original_finalizer_return":"0x3b6b9c",
   "original_exact_opcode_pins":len(PINS),
   "original_synthetic_case_count":len(results),
   "original_returned_writer_case_count":sum(x["original_writer_ret_executed"] for x in results),
   "original_returned_finalizer_case_count":sum(x["original_finalizer_ret_executed"] for x in results),
   "original_original_logger_wrapper_instructions_executed":True,
   "original_atomic_threshold_getter_executed":True,
   "original_flush_and_destructor_original_source_executed":True,
   "original_nested_helper_entries_shimmed_with_ret":True,
   "original_all_nested_helpers_executed":False,
   "original_android_device_execution":False,
   "original_actual_logger_always_returns_proven":False,
   "cases":results}
 args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT320_ORIGINAL_LOGGER_RETURN_PASS",len(results),
       report["original_returned_writer_case_count"],
       report["original_returned_finalizer_case_count"],len(PINS))
if __name__=="__main__":main()
