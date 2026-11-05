#!/usr/bin/env python3
"""Checkpoint326 source-execute original FOV pair collector selection gates.

Execute unmodified original Google Camera 8.8.225 ARM64 instructions
inside 0x318770..0x318990, stopping before inner record construction
0x318834, diagnostic 0x318928, or at actual return to test caller.
This does NOT execute pair-record creation, allocation, or native
registration; only the matched-index and ordered-endpoint source gate.

Also execute the original registration producer's bit-zero return
epilogue 0xf206c..0xf2094 using synthetic saved ABI registers.
"""
from pathlib import Path
import argparse,hashlib,json,struct
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
COLLECT=0x318770
SELECT=0x318834
INVALID=0x318928
STOP=0x230300
INPUT=0x241000
RECORDS=0x243000
OUTPUT=0x245000
SP=0x250800
PRODUCER_RET=0xf206c
PINS={
0x31878c:("cbz","x3, #0x318968"),
0x318790:("ldp","x23, x24, [x3]"),
0x3187ac:("str","x23, [x19, #8]"),
0x3187b8:("lsr","x10, x9, #7"),
0x3187f8:("ldp","w9, w8, [x0, #0x44]"),
0x3187fc:("cmp","w9, w20"),
0x318800:("b.eq","#0x318810"),
0x318804:("cmp","w8, w20"),
0x31880c:("b.ne","#0x31889c"),
0x318814:("cmp","w8, w9"),
0x318830:("b.le","#0x318928"),
0x318834:("ldr","q0, [sp]"),
0x31889c:("cmp","x26, x24"),
0x3188a8:("add","x24, x24, #0x80"),
0x318924:("ret",""),
0x318928:("adrp","x2, #0x4e000"),
0xf206c:("and","w0, w22, #1"),
0xf2090:("ret",""),
}
COLLECT_CASES=[
("no_records",3,[],"return"),
("one_unmatched",9,[(2,3)],"return"),
("multiple_unmatched",8,[(0,1),(2,3),(5,6)],"return"),
("matching_first_index",1,[(1,3)],"selected"),
("matching_second_index",3,[(1,3)],"selected"),
("matched_after_unrelated",4,[(0,2),(2,6),(4,9)],"selected"),
("matching_second_after_unrelated",9,[(0,2),(4,9)],"selected"),
("reversed_first_index",3,[(3,1)],"invalid"),
("reversed_second_index",1,[(3,1)],"invalid"),
("identical_indices",2,[(2,2)],"invalid"),
("other_records_before_invalid",5,[(0,2),(5,4)],"invalid"),
("matched_then_unmatched",2,[(2,5),(1,4)],"selected"),
("negative_index_not_matching",0,[(-2,-1)],"return"),
("negative_matched_sorted",-2,[(-2,1)],"selected"),
]
def run_collector(binary,case):
 from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
 from unicorn.arm64_const import UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X3,UC_ARM64_REG_X30,UC_ARM64_REG_SP,UC_ARM64_REG_X24
 name,query,records,expect=case
 vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 vm.mem_map(0x318000,0x2000)
 vm.mem_write(0x318000,binary[0x318000:0x31a000])
 vm.mem_map(0x62000,0x1000)
 vm.mem_write(0x62000,binary[0x62000:0x63000])
 vm.mem_map(0x230000,0x1000)
 vm.mem_map(0x240000,0x8000)
 vm.mem_map(0x250000,0x2000)
 vm.mem_write(INPUT,struct.pack("<QQ",RECORDS,RECORDS+len(records)*128))
 vm.mem_write(OUTPUT,struct.pack("<QQQ",0,0,0))
 for i,(first,second) in enumerate(records):
  vm.mem_write(RECORDS+i*128+0x44,struct.pack("<ii",first,second))
 vm.reg_write(UC_ARM64_REG_SP,SP)
 vm.reg_write(UC_ARM64_REG_X0,INPUT)
 vm.reg_write(UC_ARM64_REG_X1,query & 0xffffffff)
 vm.reg_write(UC_ARM64_REG_X2,1)
 vm.reg_write(UC_ARM64_REG_X3,OUTPUT)
 vm.reg_write(UC_ARM64_REG_X30,STOP)
 pcs=[];boundary={}
 def hook(u,pc,size,_):
  pcs.append(pc)
  if pc in (SELECT,INVALID,STOP):
   boundary.update({
    "pc":hex(pc),
    "output_begin":struct.unpack("<Q",bytes(u.mem_read(OUTPUT,8)))[0],
    "output_end":struct.unpack("<Q",bytes(u.mem_read(OUTPUT+8,8)))[0],
    "record_index":u.reg_read(UC_ARM64_REG_X24)//128 if pc!=STOP else None,
    "source_x0":u.reg_read(UC_ARM64_REG_X0),
   })
   if pc==SELECT:
    boundary["selected_first"]=struct.unpack("<i",bytes(u.mem_read(u.reg_read(UC_ARM64_REG_SP)+0x54,4)))[0]
    boundary["selected_second"]=struct.unpack("<i",bytes(u.mem_read(u.reg_read(UC_ARM64_REG_SP)+0x58,4)))[0]
   if pc==INVALID:
    boundary["invalid_first"]=u.reg_read(UC_ARM64_REG_X0)
   u.emu_stop()
 vm.hook_add(UC_HOOK_CODE,hook)
 vm.emu_start(COLLECT,0x318990,timeout=1000000,count=250)
 expected_pc={"return":STOP,"selected":SELECT,"invalid":INVALID}[expect]
 assert pcs[-1]==expected_pc,(name,expect,[hex(x) for x in pcs[-30:]],boundary)
 assert boundary["output_begin"]==0 and boundary["output_end"]==0,(name,boundary)
 expected_match=next((i for i,(a,b) in enumerate(records) if a==query or b==query),None)
 if expect=="return":assert expected_match is None,(name,expected_match)
 else:
  assert expected_match is not None,(name,records)
  if expect=="selected":
   assert records[expected_match][1]>records[expected_match][0],(name,records)
   assert (boundary["selected_first"],boundary["selected_second"])==records[expected_match],(name,boundary,records)
  else:
   assert records[expected_match][1]<=records[expected_match][0],(name,records)
 return {"name":name,"synthetic_query_image_index":query,
   "synthetic_pair_endpoints":records,
   "expected_branch":expect,
   "original_source_exit_pc":hex(expected_pc),
   "original_matched_input_record_index":expected_match,
   "original_read_input_record_count":len(records),
   "original_boundary_memory":boundary,
   "original_source_instruction_pcs":[hex(x) for x in pcs]}
def run_producer_return(binary,status):
 from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
 from unicorn.arm64_const import UC_ARM64_REG_X0,UC_ARM64_REG_X22,UC_ARM64_REG_X30,UC_ARM64_REG_SP
 vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 vm.mem_map(0xf0000,0x3000)
 vm.mem_write(0xf0000,binary[0xf0000:0xf3000])
 vm.mem_map(0x230000,0x1000)
 vm.mem_map(0x250000,0x2000)
 vm.reg_write(UC_ARM64_REG_SP,SP)
 vm.reg_write(UC_ARM64_REG_X22,status)
 vm.reg_write(UC_ARM64_REG_X30,STOP)
 vm.mem_write(SP+0x88,struct.pack("<Q",STOP))
 pcs=[]
 def hook(u,pc,size,_):
  pcs.append(pc)
  if pc==STOP:u.emu_stop()
 vm.hook_add(UC_HOOK_CODE,hook)
 vm.emu_start(PRODUCER_RET,STOP+4,timeout=1000000,count=24)
 got=vm.reg_read(UC_ARM64_REG_X0)&0xffffffff
 assert pcs[0]==PRODUCER_RET and pcs[-1]==STOP,(status,pcs)
 assert got==(status&1),(status,got)
 return {"synthetic_internal_status":status,
  "original_return_w0":got,
  "original_exit_pc":hex(STOP),
  "original_instruction_pcs":[hex(x) for x in pcs]}
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint326-original-selection.json"))
 args=p.parse_args()
 binary=args.elf.read_bytes()
 assert hashlib.sha256(binary).hexdigest()==SHA
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,expected in PINS.items():
  ins=list(cs.disasm(binary[pc:pc+4],pc))
  assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==expected,(hex(pc),expected,ins)
 selected=[run_collector(binary,c) for c in COLLECT_CASES]
 statuses=[0,1,2,3,4,5,0x7fffffff,0xffffffff]
 returns=[run_producer_return(binary,s) for s in statuses]
 report={"checkpoint":326,"original_elf_sha256":SHA,
   "original_registration_producer_pc":"0xf1d48",
   "original_pair_collector_pc":"0x318770",
   "original_pair_indices_offsets":[0x44,0x48],
   "original_pair_record_size_bytes":128,
   "original_opcode_pins":len(PINS),
   "original_collector_case_count":len(selected),
   "original_producer_return_case_count":len(returns),
   "original_collector_selection_source_executed":True,
   "original_producer_return_source_executed":True,
   "original_inner_pair_constructor_executed":False,
   "original_native_registration_executed":False,
   "original_device_execution":False,
   "collector_cases":selected,"return_cases":returns}
 args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT326_ORIGINAL_SELECTION_PASS",len(selected),len(returns),len(PINS))
if __name__=="__main__":main()
