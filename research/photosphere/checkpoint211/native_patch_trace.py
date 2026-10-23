#!/usr/bin/env python3
"""Compact addresses/call evidence for patch preparation; no function dumps."""
from pathlib import Path
import hashlib,json
from elftools.elf.elffile import ELFFile
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
ROOT=Path(__file__).resolve().parents[3]
ELF=ROOT/'research/native/liblightcycle.so'
SHA='878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1'
assert hashlib.sha256(ELF.read_bytes()).hexdigest()==SHA
with ELF.open('rb') as f:
    e=ELFFile(f);segments=[(s['p_vaddr'],s.data()) for s in e.iter_segments() if s['p_type']=='PT_LOAD']
    rel={r['r_offset']:r['r_addend'] for s in e.iter_sections() if s['sh_type']=='SHT_RELA' for r in s.iter_relocations() if r['r_info_type']==1027}
slots={hex(o):hex(rel[0x40da08+o]) for o in (0,8,16)}
assert slots=={'0x0':'0x33e970','0x8':'0x33e9e0','0x10':'0x33ea50'}
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
functions={}
selected={0x32334c,0x32336c,0x3233b8,0x323404,0x323418,0x3234cc,0x32351c,0x323520,0x3253d4,0x3253dc,0x3253e4,0x325834,0x325860,0x325868,0x325870,0x32126c,0x321270,0x321274,0x321278,0x321284,0x321288,0x32915c,0x329168,0x32920c,0x329258}
for a,size in [(0x31fb10,0xd4),(0x323310,0x380),(0x3252b0,0x4c0),(0x325808,0x170),(0x325770,0x98),(0x33e930,0x40),(0x33ea50,0x354),(0x32114c,0x550),(0x329064,0x28c)]:
    for b,d in segments:
        if b<=a<b+len(d):
            ins=list(md.disasm(d[a-b:a-b+size],a))
            functions[hex(a)]={'bounded_bytes':size,'calls':[{'pc':hex(i.address),'target':i.op_str} for i in ins if i.mnemonic in ('bl','blr')],
                'selected_operations':[{'pc':hex(i.address),'op':i.mnemonic,'args':i.op_str} for i in ins if i.address in selected]}
data=dict(elf_sha256=SHA,mapper_factory='0x33e930',mapper_vptr='0x40da08',mapper_slots=slots,functions=functions,
    mapper_consumer={'step':10,'context_storage':'+0x8','source_index':'original x1','source_rgb_wrapper':'original x2 passed as mapper x5','output_offset':[0,0],'thread_count':'parent+0x200, serial when <=1'},
    scope='The concrete FastPixelMapper entry is statically resolved. Runtime fixtures replace its virtual call, so camera mapping and threaded execution remain unproven.')
Path(__file__).with_name('native-patch-trace.json').write_text(json.dumps(data,indent=2)+'\n')
print(json.dumps({'functions':len(functions),'mapper_slots':slots}))
