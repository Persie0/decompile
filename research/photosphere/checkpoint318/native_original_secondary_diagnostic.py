#!/usr/bin/env python3
"""Checkpoint318 original diagnostic *provenance*, not full handler execution.

Source-disassemble 0x3142f0..0x31433c, read original callee
0x3148b8's unwind boundary, source-execute the pre-call argument
setup (up to first BL 0x3b69a4), and pin the post-handler loop edge.
No logging/diagnostic external helper is stubbed or assumed to return.
"""
import argparse,bisect,hashlib,json
from pathlib import Path
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
START,STOP=0x3142f0,0x314304
PINS={
 0x3142f0:("adrp","x1, #0x55000"),
 0x3142f4:("add","x0, sp, #0x178"),
 0x3142f8:("add","x1, x1, #0x4d9"),
 0x3142fc:("mov","w2, #0x1bd"),
 0x314300:("mov","w3, #1"),
 0x314304:("bl","#0x3b69a4"),
 0x31431c:("bl","#0x3b6e30"),
 0x314324:("mov","x1, x24"),
 0x314328:("bl","#0x3148b8"),
 0x314330:("bl","#0x3b6b58"),
 0x314334:("ldp","x0, x8, [sp, #0x1a0]"),
 0x314338:("b","#0x3142dc"),
}
def execute_prefix(data,stack):
 from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
 from unicorn.arm64_const import (UC_ARM64_REG_SP,UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_W2,UC_ARM64_REG_W3)
 u=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 u.mem_map(0x314000,0x2000)
 u.mem_write(0x314000,data[0x314000:0x316000])
 u.mem_map(0x250000,0x5000)
 u.reg_write(UC_ARM64_REG_SP,stack)
 pcs=[];obs={}
 def hook(emu,pc,size,_):
  pcs.append(pc)
  if pc==STOP:
   obs.update({"x0":emu.reg_read(UC_ARM64_REG_X0),"x1":emu.reg_read(UC_ARM64_REG_X1),
               "w2":emu.reg_read(UC_ARM64_REG_W2),"w3":emu.reg_read(UC_ARM64_REG_W3)})
   emu.emu_stop()
 u.hook_add(UC_HOOK_CODE,hook)
 u.emu_start(START,0x314400,timeout=1000000,count=30)
 assert pcs==[0x3142f0,0x3142f4,0x3142f8,0x3142fc,0x314300,0x314304],pcs
 assert obs=={"x0":stack+0x178,"x1":0x554d9,"w2":445,"w3":1},obs
 return {"initial_sp":stack,"source_trace_pcs":[hex(x) for x in pcs],
         "original_first_log_call_arguments":obs}
def main():
 a=argparse.ArgumentParser()
 a.add_argument("elf",type=Path)
 a.add_argument("--output",type=Path,default=Path("checkpoint318-original-diagnostic-provenance.json"))
 args=a.parse_args()
 data=args.elf.read_bytes()
 assert hashlib.sha256(data).hexdigest()==SHA
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 from elftools.elf.elffile import ELFFile
 from elftools.dwarf.callframe import FDE
 md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 for pc,want in PINS.items():
  ins=list(md.disasm(data[pc:pc+4],pc))
  assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==want,(hex(pc),ins,want)
 instr=list(md.disasm(data[0x3142f0:0x31433c],0x3142f0))
 assert len(instr)==19
 with args.elf.open("rb") as st:
  elf=ELFFile(st)
  fdes=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"])) for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
  starts=[x[0] for x in fdes]
  idx=bisect.bisect_right(starts,0x3148b8)-1
  owner=fdes[idx] if idx>=0 and fdes[idx][1]>0x3148b8 else None
  segments=[s for s in elf.iter_segments() if s["p_type"]=="PT_LOAD"]
  def original_bytes(va):
   for seg in segments:
    low=int(seg["p_vaddr"]);high=low+int(seg["p_filesz"])
    if low<=va<high:
     offset=int(seg["p_offset"])+va-low
     end=data.find(b"\x00",offset,min(offset+150,len(data)))
     if end>=0:
      return data[offset:end].decode("utf-8","replace")
   return None
  srcs={"0x554d9":original_bytes(0x554d9),"0x4acd3":original_bytes(0x4acd3)}
 callee=list(md.disasm(data[0x3148b8:0x3148b8+0x100],0x3148b8))
 rows=[execute_prefix(data,stack) for stack in [0x250400,0x250800,0x251000]]
 report={"checkpoint":318,"original_elf_sha256":SHA,
         "original_counter_diagnostic_target":"0x3142f0",
         "original_diagnostic_source_range":["0x3142f0","0x31433c"],
         "original_first_external_call_pc":"0x314304",
         "original_first_external_callee":"0x3b69a4",
         "original_second_external_callee":"0x3b6e30",
         "original_internal_formatter_callee":"0x3148b8",
         "original_last_external_callee":"0x3b6b58",
         "original_post_calls_branch_pc":"0x314338",
         "original_post_calls_branch_target":"0x3142dc",
         "original_exact_opcode_pins":len(PINS),
         "original_diagnostic_disassembled_instructions":len(instr),
         "original_internal_formatter_fde_owner":[hex(x) for x in owner] if owner else None,
         "original_source_rodata_strings":srcs,
         "original_diagnostic_instructions":[{"pc":hex(x.address),"ins":x.mnemonic+" "+x.op_str} for x in instr],
         "original_internal_formatter_first_instructions":[{"pc":hex(x.address),"ins":x.mnemonic+" "+x.op_str} for x in callee],
         "original_source_executed_prefixes":rows,
         "original_external_calls_or_handler_executed":False,
         "original_device_execution":False}
 args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT318_ORIGINAL_DIAGNOSTIC_PROVENANCE_PASS",len(instr),len(rows),len(PINS),report["original_internal_formatter_fde_owner"])
 for i in callee[:45]:print("FORMATTER_DISASM",hex(i.address),i.mnemonic,i.op_str)
 print("DIAGNOSTIC_STRINGS",json.dumps(srcs))
if __name__=="__main__":main()
