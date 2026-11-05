#!/usr/bin/env python3
"""Checkpoint323 source-execute original GCam output tails under bounded stubs.

Android-tail wrapper original 0x3b86fc-0x3b870c executes unchanged to
an unexecuted PLT destination. Alternate output 0x3bb4b0-0x3bb510
executes source instructions; ONLY a callee at 0x3f7800 is replaced
with a synthetic RET. The tail destination 0x3ba490 is never entered.
No real Android logging or allocator calls are executed.
"""
import argparse,hashlib,json,struct
from pathlib import Path
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ANDROID=0x3b86fc
ANDROID_PLT=0x3fbdc0
ALT=0x3bb4b0
ALT_HELPER=0x3f7800
ALT_FALLBACK=0x3ba490
STOP=0x230300
OWNER=0x240800
SENTINEL=bytes.fromhex("c0035fd6")
MASK=(1<<64)-1
PINS={
0x3b86fc:("adrp","x8, #0x414000"),
0x3b8700:("mov","w2, #1"),
0x3b8704:("ldr","x8, [x8, #0x3b8]"),
0x3b8708:("ldr","x3, [x8]"),
0x3b870c:("b","#0x3fbdc0"),
0x3bb4b8:("ldr","x20, [x0]"),
0x3bb4c0:("mov","w8, #0x15"),
0x3bb4c4:("and","x8, x20, x8"),
0x3bb4c8:("cmp","x8, #1"),
0x3bb4cc:("b.ne","#0x3bb500"),
0x3bb4d0:("cmp","x20, #0x200"),
0x3bb4d4:("mov","x8, #-0x101"),
0x3bb4d8:("cinc","x8, x8, hs"),
0x3bb4dc:("mov","x0, x20"),
0x3bb4e0:("add","x1, x8, x20"),
0x3bb4e4:("mov","x2, x19"),
0x3bb4e8:("bl","#0x3f7800"),
0x3bb4ec:("cmp","x0, x20"),
0x3bb4f0:("b.ne","#0x3bb500"),
0x3bb4fc:("ret",""),
0x3bb500:("mov","x0, x19"),
0x3bb504:("mov","x1, xzr"),
0x3bb510:("b","#0x3ba490"),
}
ANDROID_CASES=[
("from_checkpoint322_message",0x247000,0x247011,0x244100,0x123456789a,0),
("severity_overwrite",0x240f00,0x240f09,0x244200,0x222233334444,17),
("empty_span",0x245000,0x245000,0x244300,0,0xFFFFFFFF),
]
ALT_CASES=[
("untagged_zero",0,False,False),
("untagged_two",2,False,False),
("untagged_masked_5",5,False,False),
("tag_1_match",1,True,True),
("tag_1_mismatch",1,True,False),
("tag_0x101_match",0x101,True,True),
("tag_0x101_mismatch",0x101,True,False),
("tag_0x201_match",0x201,True,True),
("tag_0x201_mismatch",0x201,True,False),
("tag_0x601_match",0x601,True,True),
("tag_0x801_match",0x801,True,True),
("tag_0x215_no",0x215,False,False),
]
def make_vm(blob):
 from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM
 u=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 for a,sz in [(0x3b8000,0x1000),(0x3bb000,0x1000),(0x3ba000,0x1000),
    (0x3f7000,0x1000),(0x3fb000,0x1000),(0x414000,0x1000),
    (0x230000,0x1000),(0x240000,0x9000),(0x250000,0x2000)]:
  u.mem_map(a,sz)
 for base,sz in [(0x3b8000,0x1000),(0x3bb000,0x1000),(0x3ba000,0x1000)]:
  u.mem_write(base,blob[base:base+sz])
 u.mem_write(STOP,SENTINEL)
 u.mem_write(ALT_HELPER,SENTINEL)
 return u
def android_case(blob,c):
 from unicorn import UC_HOOK_CODE
 from unicorn.arm64_const import (UC_ARM64_REG_SP,UC_ARM64_REG_X0,UC_ARM64_REG_X1,
      UC_ARM64_REG_X2,UC_ARM64_REG_X3,UC_ARM64_REG_X30)
 name,msg_begin,msg_end,global_cell,global_val,initial_x2=c
 u=make_vm(blob)
 u.mem_write(0x4143b8,struct.pack("<Q",global_cell))
 u.mem_write(global_cell,struct.pack("<Q",global_val))
 u.reg_write(UC_ARM64_REG_SP,0x250800)
 u.reg_write(UC_ARM64_REG_X0,msg_begin)
 u.reg_write(UC_ARM64_REG_X1,msg_end)
 u.reg_write(UC_ARM64_REG_X2,initial_x2)
 u.reg_write(UC_ARM64_REG_X3,0xfedcba)
 u.reg_write(UC_ARM64_REG_X30,STOP)
 pcs=[];entry={}
 def hook(uc,pc,size,_):
  pcs.append(pc)
  if pc==ANDROID_PLT:
   entry.update({"x0":uc.reg_read(UC_ARM64_REG_X0),
     "x1":uc.reg_read(UC_ARM64_REG_X1),"x2":uc.reg_read(UC_ARM64_REG_X2),
     "x3":uc.reg_read(UC_ARM64_REG_X3),"lr":uc.reg_read(UC_ARM64_REG_X30)})
   uc.emu_stop()
 u.hook_add(UC_HOOK_CODE,hook)
 u.emu_start(ANDROID,ANDROID_PLT+4,timeout=1000000,count=20)
 assert pcs==[ANDROID,ANDROID+4,ANDROID+8,ANDROID+12,ANDROID+16,ANDROID_PLT],(name,pcs)
 assert entry=={"x0":msg_begin,"x1":msg_end,"x2":1,"x3":global_val,"lr":STOP},(name,entry)
 return {"name":name,"original_input":[msg_begin,msg_end,initial_x2],
    "synthetic_global_cell":global_cell,"synthetic_global_value":global_val,
    "original_tail_pltsite":hex(ANDROID_PLT),
    "original_plt_entry_registers":entry,
    "original_trace_pcs":[hex(x) for x in pcs]}
def alternate_case(blob,c):
 from unicorn import UC_HOOK_CODE
 from unicorn.arm64_const import (UC_ARM64_REG_SP,UC_ARM64_REG_X0,UC_ARM64_REG_X1,
      UC_ARM64_REG_X2,UC_ARM64_REG_X30)
 name,tag,eligible,helper_match=c
 expected_eligible=(tag&0x15)==1
 assert eligible==expected_eligible,(name,tag,eligible,expected_eligible)
 u=make_vm(blob)
 u.mem_write(OWNER,struct.pack("<Q",tag))
 u.reg_write(UC_ARM64_REG_X0,OWNER)
 u.reg_write(UC_ARM64_REG_X1,0x123456)
 u.reg_write(UC_ARM64_REG_X2,0x876543)
 u.reg_write(UC_ARM64_REG_SP,0x250800)
 u.reg_write(UC_ARM64_REG_X30,STOP)
 pcs=[];helper_args=[];boundary={}
 def hook(uc,pc,size,_):
  pcs.append(pc)
  if pc==ALT_HELPER:
   helper_args.append({"x0":uc.reg_read(UC_ARM64_REG_X0),
    "x1":uc.reg_read(UC_ARM64_REG_X1),"x2":uc.reg_read(UC_ARM64_REG_X2),
    "lr":uc.reg_read(UC_ARM64_REG_X30)})
   uc.reg_write(UC_ARM64_REG_X0,tag if helper_match else tag^0x100)
  if pc in (STOP,ALT_FALLBACK):
   boundary.update({"x0":uc.reg_read(UC_ARM64_REG_X0),
    "x1":uc.reg_read(UC_ARM64_REG_X1),
    "sp":uc.reg_read(UC_ARM64_REG_SP),"lr":uc.reg_read(UC_ARM64_REG_X30)})
   uc.emu_stop()
 u.hook_add(UC_HOOK_CODE,hook)
 u.emu_start(ALT,ALT_FALLBACK+4,timeout=1000000,count=60)
 expect_exit=STOP if eligible and helper_match else ALT_FALLBACK
 assert pcs[-1]==expect_exit,(name,pcs)
 assert boundary["sp"]==0x250800,(name,boundary)
 assert len(helper_args)==int(eligible),(name,helper_args)
 if eligible:
  expected_x1=(tag-(0x100 if tag>=0x200 else 0x101))&MASK
  assert helper_args[0]=={"x0":tag,"x1":expected_x1,"x2":OWNER,"lr":0x3bb4ec},(name,helper_args)
 if expect_exit==ALT_FALLBACK:
  assert boundary["x0"]==OWNER and boundary["x1"]==0,(name,boundary)
 else:
  assert 0x3bb4fc in pcs,(name,pcs)
 return {"name":name,"original_tag_value":tag,
    "synthetic_eligible":eligible,"synthetic_helper_returns_same_tag":helper_match,
    "original_helper_args":helper_args,
    "original_exit_pc":hex(expect_exit),
    "original_exit_registers":boundary,
    "original_return_instruction_executed":bool(0x3bb4fc in pcs),
    "original_trace_pcs":[hex(x) for x in pcs]}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint323-native-tails.json"))
 args=ap.parse_args()
 blob=args.elf.read_bytes()
 assert hashlib.sha256(blob).hexdigest()==SHA
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 from elftools.elf.elffile import ELFFile
 dec=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,want in PINS.items():
  ins=list(dec.disasm(blob[pc:pc+4],pc))
  assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==want,(hex(pc),want,ins)
 with args.elf.open("rb") as f:
  elf=ELFFile(f)
  plt=elf.get_section_by_name(".plt")
  rela=elf.get_section_by_name(".rela.plt")
  symtab=elf.get_section(int(rela["sh_link"]))
  mapping={int(plt["sh_addr"])+0x20+i*0x10:symtab.get_symbol(e["r_info_sym"]).name
   for i,e in enumerate(rela.iter_relocations())}
  matched=mapping.get(ANDROID_PLT)
  pltstart=int(plt["sh_addr"]);pltend=pltstart+int(plt["sh_size"])
 assert pltstart<=ANDROID_PLT<pltend,(hex(ANDROID_PLT),hex(pltstart),hex(pltend))
 cases_android=[android_case(blob,c) for c in ANDROID_CASES]
 cases_alt=[alternate_case(blob,c) for c in ALT_CASES]
 report={"checkpoint":323,"original_elf_sha256":SHA,
  "original_android_wrapper_pc":hex(ANDROID),"original_plt_destination_pc":hex(ANDROID_PLT),
  "original_plt_import_symbol":matched,
  "original_alternate_output_entry":hex(ALT),"original_alternate_helper_pc":hex(ALT_HELPER),
  "original_alternate_fallback_pc":hex(ALT_FALLBACK),
  "original_opcode_pins":len(PINS),
  "original_android_wrapper_case_count":len(cases_android),
  "original_alternate_branch_case_count":len(cases_alt),
  "original_alternate_helper_call_count":sum(len(x["original_helper_args"]) for x in cases_alt),
  "original_wrapper_and_alternate_source_executed":True,
  "original_plt_target_executed":False,
  "original_alternate_helper_ret_stubbed":True,
  "original_alternate_fallback_executed":False,
  "original_device_execution":False,
  "android_wrapper_cases":cases_android,"alternate_cases":cases_alt}
 args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT323_ORIGINAL_TAIL_SOURCE_PASS",len(cases_android),len(cases_alt),report["original_alternate_helper_call_count"],len(PINS))
 print("CHECKPOINT323_ANDROID_PLT_IMPORT",matched)
if __name__=="__main__":main()
