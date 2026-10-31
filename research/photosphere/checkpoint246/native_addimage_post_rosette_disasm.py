#!/usr/bin/env python3
"""Checkpoint246: original AddImage post-rosette ARM64 static control-flow map.

Disassemble pinned liblightcycle.so directly through VM-backed ELF segments.
This produces binary-grounded branch and vcall locations, NOT executed
feature extraction. Do not conflate static calls with runtime observations.
"""
import sys,json
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'research/photosphere/checkpoint211'))
from native_worker_probe import VM,SHA
vm=VM()
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
blocks=[
 ("post_rosette_addimage",0x11d7b0,0x11da10),
 ("addimage_image_handoff",0x11db20,0x11de20),
 ("addimage_second_half",0x11de20,0x11e0b0),
 ("original_estimator_tail",0x11e170,0x11e2e0)
]
out=[]
for name,start,end in blocks:
    data=bytes(vm.uc.mem_read(start,end-start))
    ins=[{"pc":hex(i.address),"mnemonic":i.mnemonic,"operands":i.op_str}
         for i in md.disasm(data,start)]
    assert len(ins)>20,(name,len(ins))
    out.append({"block":name,"start":hex(start),"stop":hex(end),"instructions":ins})
    print("BLOCK",name,"COUNT",len(ins),flush=True)
print("CHECKPOINT246_ORIGINAL_DISASSEMBLY_BEGIN")
print(json.dumps({"elf_sha256":SHA,"entry":hex(0x11d570),
    "scope":"Static original ARM64 ELF instructions at and after checkpoint229 first-frame rosette boundary; not execution of image provider, feature extractor or tracker.",
    "blocks":out},separators=(',',':')))
print("CHECKPOINT246_ORIGINAL_DISASSEMBLY_END")
