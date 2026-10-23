#!/usr/bin/env python3
"""Compact native occupancy/worker control-flow evidence, without code dumps."""
import hashlib,json
from pathlib import Path
from elftools.elf.elffile import ELFFile
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
ROOT=Path(__file__).resolve().parents[3]
ELF=ROOT/'research/native/liblightcycle.so'
SHA='878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1'
assert hashlib.sha256(ELF.read_bytes()).hexdigest()==SHA
with ELF.open('rb') as f:
    e=ELFFile(f)
    segments=[(s['p_vaddr'],s.data()) for s in e.iter_segments() if s['p_type']=='PT_LOAD']
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
out={'elf_sha256':SHA,'bounded_functions':{}}
for a,size in [(0x323bc4,0x368),(0x32826c,0x13c),(0x32114c,0x550),(0x32a474,0x88),(0x325150,0x44),
    (0x32a4fc,0x1a8),(0x32d224,0x1b4),(0x323310,0x270)]:
    for b,d in segments:
        if b<=a<b+len(d):
            instructions=list(md.disasm(d[a-b:a-b+size],a))
            out['bounded_functions'][hex(a)]={'bytes':size,'calls':[{'pc':hex(i.address),'op':i.mnemonic,'target':i.op_str} for i in instructions if i.mnemonic in ('bl','blr')],
                'selected_control':[{'pc':hex(i.address),'op':i.mnemonic,'args':i.op_str} for i in instructions if i.address in (0x323d54,0x323d5c,0x323d68,0x323d70,0x323d74,0x323e48,0x323e4c,0x323e50,0x325150,0x325188)]}
out['source_worker_order']={'Y':['0x32a4fc','0x32a6a4','0x323bc4','0x323f2c'],'Cb/Cr':['0x32a6a4','0x323f2c'],'chroma_masks':'Y mask vector with first entry removed'}
out['diagnostic_only_bypass']={'from':'0x325150','to':'0x325188','reason':'One contrast level emits a nonfatal diagnostic using unresolved host errno/logging, then rejoins accumulation.'}
out['hash_table_scope']='Preallocated capacity: original lookup, insert and record arithmetic execute; growth/rehash not exercised.'
Path(__file__).with_name('native-occupancy-trace.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'functions':len(out['bounded_functions'])}))
