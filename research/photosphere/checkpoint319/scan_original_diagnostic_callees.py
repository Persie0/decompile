#!/usr/bin/env python3
"""Checkpoint319: original GCam 8.8 diagnostic callee function-body provenance.

Disassemble entire original .eh_frame-owned function bodies reached from
line_finder.cc:445's unaccumulate diagnostic, pin static control flow and
direct call targets; do NOT infer runtime termination from a RET existing.
"""
import argparse,bisect,hashlib,json
from pathlib import Path
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TARGETS=(0x3b69a4,0x3b6a24,0x3b6674,0x3b6e30,0x3148b8,0x3b6b58,0x3b6ba0,0x3b6ce4,0x3b79bc,0x3b7840,0x3b7ad0)
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint319-original-diagnostic-callees.json"))
 args=ap.parse_args()
 blob=args.elf.read_bytes()
 assert hashlib.sha256(blob).hexdigest()==SHA
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 from elftools.elf.elffile import ELFFile
 from elftools.dwarf.callframe import FDE
 with args.elf.open("rb") as stream:
  elf=ELFFile(stream)
  txt=elf.get_section_by_name(".text")
  start,end=int(txt["sh_addr"]),int(txt["sh_addr"])+int(txt["sh_size"])
  frames=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"]))
                for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
  plt=elf.get_section_by_name(".plt");rela=elf.get_section_by_name(".rela.plt")
  syms=elf.get_section(int(rela["sh_link"]))
  imports={int(plt["sh_addr"])+0x20+i*0x10:syms.get_symbol(re["r_info_sym"]).name
           for i,re in enumerate(rela.iter_relocations())}
 starts=[pair[0] for pair in frames]
 dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 def owner(pc):
  index=bisect.bisect_right(starts,pc)-1
  return frames[index] if index>=0 and frames[index][1]>pc else None
 def direct(asm):
  if asm.mnemonic not in ("bl","b","b.eq","b.ne","b.lt","b.le","b.gt","b.ge","b.lo","b.hs","b.hi","b.ls"):
   return None
  if not asm.op_str.startswith("#0x"):return None
  try:return int(asm.op_str[1:],16)
  except ValueError:return None
 result=[]
 for target in TARGETS:
  bounds=owner(target)
  assert bounds is not None,(hex(target),"no unwind owner")
  assert bounds[0]==target,(hex(target),bounds)
  begin,stop=bounds
  assert stop-begin<0x25000 and begin>=start and stop<=end,(hex(target),bounds)
  instr=list(dis.disasm(blob[begin:stop],begin))
  assert len(instr)*4==stop-begin,(hex(target),len(instr),stop-begin)
  calls=[]
  exits=[]
  other=[]
  for x in instr:
   d=direct(x)
   if x.mnemonic in ("bl","blr"):
    calls.append({"pc":hex(x.address),"op":x.mnemonic+" "+x.op_str,
                  "target":hex(d) if d is not None else None,
                  "import":imports.get(d) if d is not None else None,
                  "target_fde_owner":[hex(z) for z in owner(d)] if d is not None and owner(d) else None})
   if x.mnemonic in ("ret","brk","svc","hlt"):
    exits.append({"pc":hex(x.address),"ins":x.mnemonic+" "+x.op_str})
   if x.mnemonic in ("br","blr"):
    other.append({"pc":hex(x.address),"ins":x.mnemonic+" "+x.op_str})
  item={"function":hex(target),"owner":[hex(begin),hex(stop)],
        "original_instruction_count":len(instr),"original_direct_and_indirect_calls":calls,
        "original_ret_brk_svc_hlt":exits,"original_indirect_branches":other,
        "original_entry_instructions":[{"pc":hex(x.address),"ins":x.mnemonic+" "+x.op_str} for x in instr[:100]],
        "original_tail_instructions":[{"pc":hex(x.address),"ins":x.mnemonic+" "+x.op_str} for x in instr[-90:]],
        "original_all_instructions":[{"pc":hex(x.address),"ins":x.mnemonic+" "+x.op_str} for x in instr] if len(instr)<=240 else None}
  result.append(item)
 report={"checkpoint":319,"original_elf_sha256":SHA,
         "original_unwind_fdes":len(frames),
         "original_text_bounds":[hex(start),hex(end)],
         "original_caller_diagnostic_pc":"0x3142f0",
         "original_callee_count":len(result),
         "original_diagnostic_callee_bodies_source_disassembled":True,
         "original_diagnostic_callee_bodies_executed":False,
         "runtime_return_or_abort_proven":False,
         "functions":result}
 args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT319_ORIGINAL_DIAGNOSTIC_CALLEES_SCANNED",len(result),sum(v["original_instruction_count"] for v in result))
 for f in result:
  print("FUNCTION",f["function"],"RANGE",f["owner"],"COUNT",f["original_instruction_count"],"CALLS",len(f["original_direct_and_indirect_calls"]))
  print("EXITS",json.dumps(f["original_ret_brk_svc_hlt"]))
  print("CALLS",json.dumps(f["original_direct_and_indirect_calls"]))
  for line in f["original_entry_instructions"][:45]:print("ENTRY",f["function"],line["pc"],line["ins"])
  for line in f["original_tail_instructions"][-35:]:print("TAIL",f["function"],line["pc"],line["ins"])
if __name__=="__main__":main()
