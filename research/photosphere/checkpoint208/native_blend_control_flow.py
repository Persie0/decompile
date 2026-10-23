#!/usr/bin/env python3
"""Regenerate bounded original-instruction facts for the composed port."""
from pathlib import Path
import hashlib,json
from elftools.elf.elffile import ELFFile
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
ROOT=Path(__file__).resolve().parents[3]
p=ROOT/'research/native/liblightcycle.so'
sha=hashlib.sha256(p.read_bytes()).hexdigest()
assert sha=='878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1'
with p.open('rb') as f:
    e=ELFFile(f); loads=[(s['p_vaddr'],s.data()) for s in e.iter_segments() if s['p_type']=='PT_LOAD']
def instruction(address):
    start,raw=next((start,raw) for start,raw in loads if start<=address<start+len(raw))
    i=next(Cs(CS_ARCH_ARM64,CS_MODE_ARM).disasm(raw[address-start:address-start+4],address))
    return i.mnemonic+' '+i.op_str
expected={0x323f88:'b.ne #0x3251f0',0x323fa0:'b.ge #0x325234',
          0x3240b4:'b.le #0x324288',0x3242ac:'tbz w19, #0, #0x324690',
          0x3250b0:'cmp x10, #0x1ff',0x3250d0:'cmp x10, #0x1ff',
          0x3250e4:'fdiv s9, s0, s1',0x32510c:'fmov s0, #2.50000000',
          0x324550:'mov w4, #0xd70a',0x324558:'movk w4, #0x3d23, lsl #16',
          0x324e98:'mov w7, #0xd70a',0x324ea0:'movk w7, #0x3623, lsl #16',
          0x3248cc:'ldrsw x8, [sp, #0x1d0]',0x324908:'cbz w11, #0x324b40',
          0x328838:'ldrsh w11, [x0]',0x3216b8:'tbz w20, #0, #0x3216c8',
          0x3216c0:'bl #0x32cb18',0x3216c8:'bl #0x32b348',
          0x3216e0:'bl #0x32cb18',0x3216e8:'bl #0x32b348',
          0x321708:'b #0x32cb18',0x321714:'b #0x32b348'}
facts={hex(a):instruction(a) for a in expected}
assert all(facts[hex(a)]==value for a,value in expected.items())
result={'elf_sha256':sha,'verified_instructions':facts,
 'contrast':{'scan_interior_margin':3,'neighborhood_side':7,'perimeter_samples':24,
             'signed_middle_selection':True,'minimum_samples_per_vector':256,
             'gain_clamp':[1,2.5],'retry_until_established':True,
             'byte_epsilon_f32_bits':'0x3d23d70a','signed_epsilon_f32_bits':'0x3623d70a'},
 'collapse_dispatch':{'owners_at':['0x50','0xd8','0x160'],
                     'alternate_when':'blender byte+0xa is nonzero and caller flags bit0 is set',
                     'normal':'0x32b348','alternate':'0x32cb18'},
 'boundary':'Static facts plus whole arithmetic fixtures; production warp, seam-mask and final output consumers remain outside this call.'}
Path(__file__).with_name('native-blend-control-flow.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'verified_instruction_count':len(facts),'elf_sha256':sha}))
