#!/usr/bin/env python3
"""Checkpoint324 inspect original GCam 8.8.225 FOV retry machine code.

Disassemble source-original 0x000f1458..0x000f14b8 from exact
liblightcycle.so checksum and emit case-independent opcode/source
references. The JNI numeric solver is NOT reimplemented here.
"""
import argparse,bisect,hashlib,json
from pathlib import Path
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
START=0xf1458
END=0xf14c0
def main():
 p=argparse.ArgumentParser()
 p.add_argument("elf",type=Path)
 p.add_argument("--output",type=Path,default=Path("checkpoint324-original-fov-source.json"))
 args=p.parse_args()
 data=args.elf.read_bytes()
 assert hashlib.sha256(data).hexdigest()==SHA
 from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
 from elftools.elf.elffile import ELFFile
 from elftools.dwarf.callframe import FDE
 cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
 source=list(cs.disasm(data[START:END],START))
 assert len(source)==(END-START)//4
 with args.elf.open("rb") as f:
  elf=ELFFile(f)
  frames=sorted((int(e["initial_location"]),int(e["initial_location"])+int(e["address_range"])) for e in elf.get_dwarf_info().EH_CFI_entries() if isinstance(e,FDE))
 starts=[e[0] for e in frames]
 def owner(pc):
  i=bisect.bisect_right(starts,pc)-1
  return frames[i] if i>=0 and frames[i][1]>pc else None
 expected={0xf1460:("mov","w8, #0x425c0000"),
           0xf1478:("mov","w8, #0x42820000"),
           0xf14ac:("mov","w8, #0x42340000")}
 pinned={}
 for pc,want in expected.items():
  i=next((x for x in source if x.address==pc),None)
  assert i and (i.mnemonic,i.op_str)==want,(hex(pc),i,want)
  pinned[hex(pc)]={"instruction":i.mnemonic+" "+i.op_str,
       "expected_seed_degrees":{0xf1460:55,0xf1478:65,0xf14ac:45}[pc],
       "original_opcode_bytes":data[pc:pc+4].hex()}
 result={"checkpoint":324,"original_elf_sha256":SHA,
    "original_fov_entry":hex(START),
    "original_fov_source_instructions":len(source),
    "original_source_unwind_owner":[hex(v) for v in owner(START)] if owner(START) else None,
    "original_seed_order_degrees":[55,65,45],
    "original_f32_bit_seed_opcodes":pinned,
    "original_attempt_callee":"0xf0fc8",
    "original_full_fov_optimizer_executed":False,
    "original_fov_retry_source_disassembled":True,
    "original_instructions":[{"pc":hex(i.address),"ins":i.mnemonic+" "+i.op_str,"opcode":data[i.address:i.address+4].hex()} for i in source]}
 args.output.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
 print("CHECKPOINT324_ORIGINAL_FOV_SOURCE_PASS",len(source),len(pinned),len(frames))
 for i in source: print("SOURCE",hex(i.address),i.mnemonic,i.op_str)
if __name__=="__main__":main()
