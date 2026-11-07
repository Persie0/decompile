#!/usr/bin/env python3
"""Checkpoint345: exact direct ARM64 BL/B callers of original graph and FOV.

Static disassembly only. Enumerates executable .text, not arbitrary data,
checks immediate operand decoding and assigns caller FDE ownership from
original ELF EH_CFI data. Does NOT invent a dynamic call path: direct
absence cannot exclude BLR/BR/vtable dispatch or other libraries.
"""
from __future__ import annotations
import argparse, bisect, hashlib, json, struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.dwarf.callframe import FDE
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TARGETS={
 "full_graph":0x3172a4,
 "graph_builder":0x317b28,
 "graph_topology_builder":0x318354,
 "graph_scorer":0x318084,
 "addimage_constructor":0x316e24,
 "addimage_pair_append":0x3171cc,
 "fov_pair_copy":0x124098,
 "fov_collector":0x318770,
 "registration_entry":0xf1d48,
 "finalizer":0x11e87c,
 "camera_update":0x11ec84,
}
def decode_direct(w,pc):
 major=w&0xfc000000
 if major not in (0x94000000,0x14000000):
  return None
 imm=(w&0x03ffffff)
 if imm&(1<<25):imm-=1<<26
 return "BL" if major==0x94000000 else "B",pc+imm*4

def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("elf",type=Path)
 ap.add_argument("--output",type=Path,default=Path("checkpoint345-native-direct-caller-map.json"))
 args=ap.parse_args()
 raw=args.elf.read_bytes()
 assert hashlib.sha256(raw).hexdigest()==SHA
 with args.elf.open("rb") as fd:
  elf=ELFFile(fd)
  text=elf.get_section_by_name(".text")
  assert text and text["sh_size"]>100000
  vaddr=int(text["sh_addr"]);off=int(text["sh_offset"]);length=int(text["sh_size"])
  segment=raw[off:off+length]
  assert len(segment)==length
  fdes=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"]))
             for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
  bases=[x[0] for x in fdes]
 def owner(pc):
  i=bisect.bisect_right(bases,pc)-1
  return [hex(fdes[i][0]),hex(fdes[i][1])] if i>=0 and pc<fdes[i][1] else None
 dec=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 found={name:[] for name in TARGETS}
 for i in range(0,len(segment)-3,4):
  pc=vaddr+i
  w=struct.unpack_from("<I",segment,i)[0]
  decoded=decode_direct(w,pc)
  if decoded is None:continue
  kind,target=decoded
  for name,t in TARGETS.items():
   if target!=t:continue
   left=max(0,i-32)
   right=min(len(segment),i+36)
   context=[{"pc":hex(ins.address),"op":ins.mnemonic,"args":ins.op_str}
            for ins in dec.disasm(segment[left:right],vaddr+left)]
   assert any(ins["pc"]==hex(pc) for ins in context)
   row={"pc":hex(pc),"kind":kind,"target":hex(target),
        "owner_fde":owner(pc),"original_opcode_word":hex(w),
        "source_context":context}
   found[name].append(row)
 # Source-original finalizer prologue, including actual X22 provenance.
 finalizer_begin=0x11e87c
 finalizer_end=0x11e950
 assert off<=finalizer_begin and (finalizer_end-finalizer_begin)%4==0
 static_finalizer=[{"pc":hex(ins.address),"op":ins.mnemonic,"args":ins.op_str,
                    "original_opcode_word":raw[ins.address:ins.address+4].hex()}
                   for ins in dec.disasm(raw[finalizer_begin:finalizer_end],finalizer_begin)]
 assert len(static_finalizer)==(finalizer_end-finalizer_begin)//4
 for row in static_finalizer:
  print("CHECKPOINT345_FINALIZER_SOURCE",row["pc"],row["op"],row["args"])
 for name,rows in found.items():
  assert len(rows)<=256,(name,len(rows))
  print("CHECKPOINT345_DIRECT_CALLS",name,"target",hex(TARGETS[name]),"count",len(rows))
  for r in rows:
   print("CHECKPOINT345_DIRECT_CALL",name,r["pc"],r["kind"],"owner",r["owner_fde"])
   for ins in r["source_context"]:
    if abs(int(ins["pc"],16)-int(r["pc"],16))<=12:
     print("CHECKPOINT345_NEAR_INSN",name,ins["pc"],ins["op"],ins["args"])
 report={
  "checkpoint":345,
  "original_elf_sha256":SHA,
  "source_direct_arm64_call_scan_only":True,
  "indirect_blr_calls_excluded":True,
  "original_function_path_dynamic_execution_proven":False,
  "elf_text_virtual_start":hex(vaddr),
  "elf_text_file_offset":hex(off),
  "elf_text_byte_size":length,
  "source_exact_direct_call_or_branch_sites":found,
  "original_finalizer_pre_graph_instructions":static_finalizer,
 }
 args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
 print("CHECKPOINT345_DIRECT_CALL_SOURCE_SCAN_PASS",len(TARGETS),sum(len(v) for v in found.values()))
if __name__=="__main__":main()
