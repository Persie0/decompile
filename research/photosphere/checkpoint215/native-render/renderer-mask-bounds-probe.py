#!/usr/bin/env python3
"""Bounded original-ELF oracle for the mask bounds passed toward RGB workers.

The target routine 0x337ab8 executes unchanged. Only its mapper virtual
callbacks are replaced: canvas dimensions, source count, and horizontal-wrap
state are known inputs. Vectors and their storage are bounded fixed arenas.
"""
from __future__ import annotations
import hashlib, json, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_PROT_ALL, UC_HOOK_CODE
from unicorn.arm64_const import *

HERE=Path(__file__).resolve()
ROOT=HERE.parents[4]
ELF_CANDIDATES=(ROOT/'research/native/liblightcycle.so',ROOT.parent/'decompile189/research/native/liblightcycle.so')
ELF=next((p for p in ELF_CANDIDATES if p.is_file()),ELF_CANDIDATES[0])
SHA='878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1'
TARGET=0x337ab8; RETURN=0x70000000; STACK=0x71000000
MAPPER=0x72000000; MAPPER_VT=0x72001000
INPUT_VEC=0x72100000; OUTPUT_VEC=0x72200000; CLIP=0x72300000
DIM_OBJECT=0x72400000; DIM_VT=0x72401000
RET_CANVAS=0x73000000; RET_COUNT=0x73000004; RET_DIMS=0x73000008; RET_WRAP=0x7300000c

CASES=[
 {'name':'nonwrap-even-leading-and-vertical-clip','rects':[[2,3,7,8]],'clip':[0,1,99,20],'padding':2,'width':100,'height':50,'wrap':False},
 {'name':'nonwrap-left-canvas-clamp','rects':[[0,0,4,5]],'clip':[0,2,99,40],'padding':3,'width':100,'height':50,'wrap':False},
 {'name':'nonwrap-right-bottom-clamp','rects':[[94,44,99,49]],'clip':[0,0,99,47],'padding':8,'width':100,'height':50,'wrap':False},
 {'name':'wrap-negative-left-crossing','rects':[[0,20,3,25]],'clip':[0,0,99,49],'padding':2,'width':100,'height':50,'wrap':True},
 {'name':'wrap-right-crossing','rects':[[98,20,99,25]],'clip':[0,0,99,49],'padding':2,'width':100,'height':50,'wrap':True},
 {'name':'wrap-both-side-span','rects':[[2,20,98,25]],'clip':[0,0,99,49],'padding':2,'width':100,'height':50,'wrap':True},
 {'name':'ordered-two-source-rectangles','rects':[[8,9,13,17],[81,6,89,14]],'clip':[0,4,99,44],'padding':1,'width':100,'height':50,'wrap':False},
 {'name':'clip-horizontal-fields-are-not-applied','rects':[[8,9,13,17]],'clip':[40,4,60,44],'padding':1,'width':100,'height':50,'wrap':False},
 {'name':'wrap-distant-right-edge','rects':[[70,20,98,25]],'clip':[0,0,99,49],'padding':2,'width':100,'height':50,'wrap':True},
]

EXPECTED={
 'nonwrap-even-leading-and-vertical-clip':[[0,0,9,10]],
 'nonwrap-left-canvas-clamp':[[0,2,7,8]],
 'nonwrap-right-bottom-clamp':[[86,36,99,47]],
 'wrap-negative-left-crossing':[[-2,18,5,27]],
 'wrap-right-crossing':[[-4,18,1,27]],
 'wrap-both-side-span':[[0,18,99,27]],
 'ordered-two-source-rectangles':[[6,8,14,18],[80,4,90,15]],
 'clip-horizontal-fields-are-not-applied':[[6,8,14,18]],
 'wrap-distant-right-edge':[[-32,18,0,27]],
}

def run(case):
 raw=ELF.read_bytes(); digest=hashlib.sha256(raw).hexdigest(); assert digest==SHA,digest
 with ELF.open('rb') as f:
  elf=ELFFile(f); segs=[(s['p_vaddr'],s['p_memsz'],s.data()) for s in elf.iter_segments() if s['p_type']=='PT_LOAD']
 uc=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
 lo=min(va for va,ms,data in segs)&~0xfff; hi=(max(va+ms for va,ms,data in segs)+0xfff)&~0xfff
 uc.mem_map(lo,hi-lo,UC_PROT_ALL)
 for va,ms,data in segs: uc.mem_write(va,data)
 for a,n in [(RETURN,0x1000),(STACK,0x10000),(MAPPER,0x1000),(MAPPER_VT,0x1000),(INPUT_VEC,0x1000),(OUTPUT_VEC,0x1000),(CLIP,0x1000),(DIM_OBJECT,0x1000),(DIM_VT,0x1000),(RET_CANVAS,0x1000)]: uc.mem_map(a,n,UC_PROT_ALL)
 rects=case['rects']; n=len(rects); width=case['width']; height=case['height']; wrap=int(case['wrap'])
 uc.mem_write(MAPPER_VT+0x28,RET_CANVAS.to_bytes(8,'little'))
 uc.mem_write(MAPPER_VT+0x50,RET_COUNT.to_bytes(8,'little'))
 uc.mem_write(MAPPER_VT+0x60,RET_DIMS.to_bytes(8,'little'))
 uc.mem_write(MAPPER,MAPPER_VT.to_bytes(8,'little'))
 uc.mem_write(DIM_VT+0x48,RET_WRAP.to_bytes(8,'little')); uc.mem_write(DIM_OBJECT,DIM_VT.to_bytes(8,'little'))
 uc.mem_write(INPUT_VEC,struct.pack('<QQQ',INPUT_VEC+0x100,INPUT_VEC+0x100+16*n,INPUT_VEC+0x100+16*n))
 uc.mem_write(OUTPUT_VEC,struct.pack('<QQQ',OUTPUT_VEC+0x100,OUTPUT_VEC+0x100,OUTPUT_VEC+0x100+16*n))
 for i,r in enumerate(rects): uc.mem_write(INPUT_VEC+0x100+16*i,struct.pack('<4i',*r))
 uc.mem_write(CLIP,struct.pack('<4i',*case['clip']))
 hits=[]; cb=[]
 def hook(e,a,size,user):
  if TARGET <= a < 0x337cbc: hits.append(a)
  if a==RET_CANVAS:
   cb.append({'slot':'+0x28','return':[width,height]}); e.reg_write(UC_ARM64_REG_X0,((height&0xffffffff)<<32)|(width&0xffffffff)); e.reg_write(UC_ARM64_REG_PC,e.reg_read(UC_ARM64_REG_X30))
  elif a==RET_COUNT:
   cb.append({'slot':'+0x50','return':n}); e.reg_write(UC_ARM64_REG_X0,n); e.reg_write(UC_ARM64_REG_PC,e.reg_read(UC_ARM64_REG_X30))
  elif a==RET_DIMS:
   cb.append({'slot':'+0x60','return':'dimension-state'}); e.reg_write(UC_ARM64_REG_X0,DIM_OBJECT); e.reg_write(UC_ARM64_REG_PC,e.reg_read(UC_ARM64_REG_X30))
  elif a==RET_WRAP:
   cb.append({'slot':'+0x48','return':bool(wrap)}); e.reg_write(UC_ARM64_REG_X0,wrap); e.reg_write(UC_ARM64_REG_PC,e.reg_read(UC_ARM64_REG_X30))
 uc.hook_add(UC_HOOK_CODE,hook)
 uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RETURN)
 for reg,val in [(UC_ARM64_REG_X0,MAPPER),(UC_ARM64_REG_X1,INPUT_VEC),(UC_ARM64_REG_X2,CLIP),(UC_ARM64_REG_X3,case['padding']),(UC_ARM64_REG_X4,OUTPUT_VEC)]: uc.reg_write(reg,val)
 uc.emu_start(TARGET,RETURN,count=1000000)
 begin,end,capacity=struct.unpack('<QQQ',uc.mem_read(OUTPUT_VEC,24))
 out=[struct.unpack('<4i',uc.mem_read(p,16)) for p in range(begin,end,16)]
 assert len(out)==n, (case['name'],out,n)
 assert [list(r) for r in out]==EXPECTED[case['name']], (case['name'],out,EXPECTED[case['name']])
 assert len(hits)>40, (case['name'],len(hits))
 return {'name':case['name'],'inputs':{'rectangles':rects,'clip':case['clip'],'padding':case['padding'],'canvas':[width,height],'wrap':bool(wrap)},'expected_output':EXPECTED[case['name']],'native_output':[list(r) for r in out],'callbacks':cb,'executed_native_instructions':len(hits),'target_return_x0':hex(uc.reg_read(UC_ARM64_REG_X0))}

if __name__=='__main__':
 result={'elf_sha256':SHA,'target':'0x337ab8','interpretation':'Per-source projected coverage rectangles expanded by padding, clipped/wrapped to the panorama canvas, vertically intersected with the output clip, then left/top rounded down to even coordinates.','execution_scope':'Original target and rectangle loop execute in Unicorn. Only mapper callbacks at virtual slots +0x28/+0x50/+0x60/+0x48 are stubbed.','cases':[run(c) for c in CASES]}
 output=HERE.with_suffix('.json'); output.write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({'ok':True,'cases':len(result['cases']),'output':str(output),'first':result['cases'][0]['native_output'],'wrap_right':result['cases'][4]['native_output']},indent=2))
