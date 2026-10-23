#!/usr/bin/env python3
"""Compact original virtual dispatch/call evidence; no complete code dump."""
import hashlib,json
from pathlib import Path
from elftools.elf.elffile import ELFFile
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from native_canvas_output_fixtures import VM,SHA

ROOT=Path(__file__).resolve().parents[3]
path=ROOT/'research/native/liblightcycle.so'
assert hashlib.sha256(path.read_bytes()).hexdigest()==SHA
with path.open('rb') as f:
    elf=ELFFile(f)
    rel={r['r_offset']:r['r_addend'] for s in elf.iter_sections() if s['sh_type']=='SHT_RELA' for r in s.iter_relocations() if r['r_info_type']==1027}
    segments=[(s['p_vaddr'],s.data()) for s in elf.iter_segments() if s['p_type']=='PT_LOAD']
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
vtable={hex(i):hex(rel[0x40cff8+i]) for i in range(0,0x78,8)}
functions={}
for entry,size in [(0x31fcf0,0xdc),(0x320e0c,0x120),(0x32114c,0x550),(0x321c74,0xc),
    (0x322208,0x584),(0x32278c,0x870),(0x322ffc,0x310),(0x328ec0,0x1a4),
    (0x329064,0x590),(0x320998,0x454),(0x32cd58,0x428),(0x323bc4,0x368),
    (0x32a6a4,0x680),(0x321908,0x36c)]:
    for base,data in segments:
        if base<=entry<base+len(data):
            ins=list(md.disasm(data[entry-base:entry-base+size],entry))
            functions[hex(entry)]={'bounded_bytes':size,'calls':[{'at':hex(i.address),'op':i.mnemonic,'target':i.op_str} for i in ins if i.mnemonic in ('bl','blr')]}
vm=VM()
output={'elf_sha256':SHA,'vtable':'0x40cff8','dispatch':vtable,'channel_table_offsets':[vm.call(0x321c74,vm.parent,i) for i in range(3)],'functions':functions}
Path(__file__).with_name('native-canvas-output-trace.json').write_text(json.dumps(output,indent=2)+'\n')
print(json.dumps({'functions':len(functions),'channel_table_offsets':output['channel_table_offsets']}))
