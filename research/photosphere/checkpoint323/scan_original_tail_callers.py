#!/usr/bin/env python3
"""Checkpoint323: cross-check original fwrite caller and alternate tail helper.

Small source-original code windows; no runtime effects inferred from static
instruction sequences. Inspect 0x3b81bc message argument formation,
alternate fallback 0x3ba490 and direct helper 0x3f7800.
"""
import argparse,hashlib,json,bisect
from pathlib import Path
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS=[("fwrite_caller",0x3b81b8,0x3b81e0),
 ("android_writer",0x3b86fc,0x3b8710),
 ("alternate_tail",0x3bb4b0,0x3bb514),
 ("alternate_fallback",0x3ba490,0x3ba570),
 ("alternate_helper",0x3f7800,0x3f7834)]
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint323-original-caller-context.json"))
 args=p.parse_args()
 data=args.elf.read_bytes()
 assert hashlib.sha256(data).hexdigest()==SHA
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 from elftools.elf.elffile import ELFFile
 from elftools.dwarf.callframe import FDE
 with args.elf.open("rb") as stream:
  elf=ELFFile(stream)
  frames=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"])) for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
  dyn=elf.get_section_by_name(".dynsym")
  symbols=[{"name":sym.name,"value":hex(int(sym["st_value"])),"size":int(sym["st_size"])}
    for sym in dyn.iter_symbols() if int(sym["st_value"]) and any(abs(int(sym["st_value"])-s)<0x200 for _,s,_ in WINDOWS)]
 starts=[f[0] for f in frames]
 def owner(pc):
  i=bisect.bisect_right(starts,pc)-1
  return frames[i] if i>=0 and frames[i][1]>pc else None
 decoder=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 entries=[]
 for name,start,end in WINDOWS:
  dis=list(decoder.disasm(data[start:end],start))
  assert len(dis)*4==end-start,(name,len(dis))
  entries.append({"name":name,"start":hex(start),"end":hex(end),
   "original_fde_owner":[hex(x) for x in owner(start)] if owner(start) else None,
   "instructions":[{"pc":hex(x.address),"ins":x.mnemonic+" "+x.op_str} for x in dis]})
 result={"checkpoint":323,"original_elf_sha256":SHA,
   "original_context_windows":entries,"original_nearby_dynsym":symbols,
   "original_source_disassembled":True,
   "original_context_executed":False}
 args.output.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT323_ORIGINAL_CALLER_CONTEXT",len(entries),sum(len(v["instructions"]) for v in entries))
 for row in entries:
  print("WINDOW",row["name"],row["original_fde_owner"])
  for ins in row["instructions"]:print("INSTR",row["name"],ins["pc"],ins["ins"])
 print("DYNAMIC_SYMBOLS",json.dumps(symbols))
if __name__=="__main__":main()
