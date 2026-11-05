#!/usr/bin/env python3
"""Checkpoint323: inspect original ARM64 logger Android/secondary tail destinations.

Uses unmodified SHA-pinned GCam 8.8.225 liblightcycle.so. For each target,
read real ELF .eh_frame owner and source instruction bodies; enumerate
direct/indirect calls and exits. No source-execution/return claims.
"""
import argparse, bisect, hashlib, json
from pathlib import Path
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TARGETS=[0x3b86fc,0x3bb4b0]
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint323-original-tail-scan.json"))
 args=p.parse_args()
 blob=args.elf.read_bytes()
 assert hashlib.sha256(blob).hexdigest()==SHA
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 from elftools.elf.elffile import ELFFile
 from elftools.dwarf.callframe import FDE
 with args.elf.open("rb") as f:
  elf=ELFFile(f)
  section=elf.get_section_by_name(".text")
  textlo=int(section["sh_addr"]);texthi=textlo+int(section["sh_size"])
  frames=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"]))
             for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
  plt=elf.get_section_by_name(".plt");rela=elf.get_section_by_name(".rela.plt")
  symbols=elf.get_section(int(rela["sh_link"]))
  imported={int(plt["sh_addr"])+0x20+i*0x10:symbols.get_symbol(e["r_info_sym"]).name
          for i,e in enumerate(rela.iter_relocations())}
 starts=[v[0] for v in frames]
 def owner(pc):
  i=bisect.bisect_right(starts,pc)-1
  return frames[i] if i>=0 and frames[i][1]>pc else None
 decoder=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 result=[]
 for target in TARGETS:
  bounds=owner(target)
  if bounds is None:
   # No unwind range: record only a bounded source window, not function ownership.
   a,b=target,target+0x220
  else:
   a,b=bounds
  assert textlo<=a<texthi and b<=texthi and b-a<0x20000,(hex(target),bounds)
  code=list(decoder.disasm(blob[a:b],a))
  assert len(code)*4==b-a,(target,bounds,len(code))
  calls=[];edges=[];terminators=[]
  for ins in code:
   if ins.mnemonic in ("bl","blr"):
    dest=int(ins.op_str[1:],16) if ins.op_str.startswith("#0x") else None
    calls.append({"pc":hex(ins.address),"op":ins.mnemonic+" "+ins.op_str,
                  "target":hex(dest) if dest is not None else None,
                  "import":imported.get(dest),"callee_owner":[hex(x) for x in owner(dest)] if dest is not None and owner(dest) else None})
   if ins.mnemonic.startswith(("b.","cb","tb")) or ins.mnemonic in ("b","br"):
    edges.append({"pc":hex(ins.address),"ins":ins.mnemonic+" "+ins.op_str})
   if ins.mnemonic in ("ret","brk","hlt","svc","br"):
    terminators.append({"pc":hex(ins.address),"ins":ins.mnemonic+" "+ins.op_str})
  result.append({"target":hex(target),"fde_owner":[hex(x) for x in bounds] if bounds else None,
       "original_instruction_count":len(code),
       "original_calls":calls,
       "original_branch_edges":edges,
       "original_return_brk_svc_indirect_exits":terminators,
       "original_all_instructions":[{"pc":hex(x.address),"ins":x.mnemonic+" "+x.op_str} for x in code]})
 report={"checkpoint":323,"original_elf_sha256":SHA,
   "original_text_instructions":int(section["sh_size"])//4,
   "original_unwind_fde_count":len(frames),
   "original_caller_branch_android":"0x3b81dc",
   "original_caller_branch_secondary":"0x3b8250",
   "original_tail_targets":result,
   "original_source_disassembled":True,
   "original_tail_functions_source_executed":False,
   "original_android_device_executed":False}
 args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT323_ORIGINAL_TAIL_SCAN",len(result),sum(x["original_instruction_count"] for x in result))
 for f in result:
  print("TAIL",f["target"],"FDE",f["fde_owner"],"INSTRUCTIONS",f["original_instruction_count"])
  for item in f["original_all_instructions"][:130]:
   print("ASM",f["target"],item["pc"],item["ins"])
  print("CALLS",json.dumps(f["original_calls"]))
  print("TERMINATORS",json.dumps(f["original_return_brk_svc_indirect_exits"]))
if __name__=="__main__":main()
