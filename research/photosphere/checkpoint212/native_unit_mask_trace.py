#!/usr/bin/env python3
"""Compact original provider unit-mask and caller-option evidence."""
from pathlib import Path
import hashlib,json
from elftools.elf.elffile import ELFFile
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
ROOT=Path(__file__).resolve().parents[3];ELF=ROOT/'research/native/liblightcycle.so'
SHA='878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1'
assert hashlib.sha256(ELF.read_bytes()).hexdigest()==SHA
with ELF.open('rb') as f:
    e=ELFFile(f);segs=[(s['p_vaddr'],s.data()) for s in e.iter_segments() if s['p_type']=='PT_LOAD']
    reloc={r['r_offset']:r['r_addend'] for s in e.iter_sections() if s['sh_type']=='SHT_RELA' for r in s.iter_relocations() if r['r_info_type']==1027}
assert reloc[0x40ed58]==0x39ce64
assert reloc[0x40d620]==0x33262c and reloc[0x40d788]==0x334f20
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
selected={0x3373b8,0x3373c0,0x337550,0x33756c,0x337588,0x33759c,0x3375a0,0x337628,0x337678,0x3376a4,
    0x331f88,0x331fcc,0x333514,0x333518,0x31eb40,0x31eb48,0x31eb64,0x31eb6c,0x31eb74,0x31ecc4,0x31eccc,0x31ecd4,0x31ecd8,0x31ece8}
out={}
for a,size in [(0x33262c,0x7c),(0x334f20,0x98),(0x337378,0x120),(0x337498,0x2a0),(0x39ca90,0x3d4),(0x39ce64,0x140),
    (0x331f78,0x58),(0x33350c,0x14),(0x31eb38,0x44),(0x31ecb0,0x40),(0x320dec,0x20)]:
    for b,d in segs:
        if b<=a<b+len(d):
            ins=list(md.disasm(d[a-b:a-b+size],a))
            out[hex(a)]={'bounded_bytes':size,'calls':[{'pc':hex(i.address),'target':i.op_str} for i in ins if i.mnemonic in ('bl','blr')],
                'selected_operations':[{'pc':hex(i.address),'op':i.mnemonic,'args':i.op_str} for i in ins if i.address in selected]}
data=dict(elf_sha256=SHA,bounded_functions=out,provider_fields={'global':{'crop_flag':'+0x4c','padding':'+0x50'},'full':{'crop_flag':'+0x80','padding':'+0x8'}},
    facts={'unit_fill_byte':1,'graphcut_scratch_fill_byte_is_not_unit_weight':100,'empty_cropped_dimensions':[4,4],'leading_local_coordinates':'clamped nonnegative then rounded down to even',
        'provider_init_crop_flag':'w3 low bit','provider_init_padding':'w2','outer_init_crop_flag':1,'outer_padding_source':'processor virtual +0x38','multiband_virtual_38':'0x320dec: 1 << (max(N,3)-1), native W-register shift'},
    scope='Provider methods are dynamically executed from valid indexed state. Init option and outer handoff are statically traced; actual camera/seam initialization and pixel/timing equality remain open.')
Path(__file__).with_name('native-unit-mask-trace.json').write_text(json.dumps(data,indent=2)+'\n')
print(json.dumps({'functions':len(out),'fill_byte':1,'outer_crop_enabled':True}))
