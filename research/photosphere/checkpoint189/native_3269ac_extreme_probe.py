#!/usr/bin/env python3
"""Probe the original full 0x3269ac residual expansion on signed-i16 extremes."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_INVALID, UC_PROT_ALL
from unicorn.arm64_const import *

ROOT=Path(__file__).resolve().parents[3]
ELF=ROOT/'research/native/liblightcycle.so'
SHA='878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1'
RET=0x70000000; STACK=0x71000000; CHILD=0x72000000; CDESC=0x72001000; CDATA=0x72100000
PARENT=0x73000000; PDESC=0x73001000; PDATA=0x73100000; VIEW=0x74000000
ARENA=0x78000000; CURSOR=ARENA

def desc(data,w,h,stride):
    b=bytearray(0x30); b[:8]=data.to_bytes(8,'little'); b[8:12]=w.to_bytes(4,'little'); b[12:16]=h.to_bytes(4,'little'); b[20:24]=stride.to_bytes(4,'little',signed=True); b[32:40]=(2).to_bytes(8,'little'); return bytes(b)

def q15(value): return wrap_i16((value+0x4000)>>15)
def wrap_i16(value): return ((value+0x8000)&0xffff)-0x8000
def reference_expand(src):
    h,w=len(src),len(src[0]); horizontal=[]
    for row in src:
        out=[q15(0x7333*row[0]+0x0ccd*row[1])]
        for x in range(w-1):
            out.append(wrap_i16((row[x]+row[x+1]+1)>>1))
            if x+1<w-1:
                c=x+1; out.append(q15(0x6666*row[c]+0x0ccd*(row[c-1]+row[c+1])))
        out.append(q15(0x7333*row[-1]+0x0ccd*row[-2])); horizontal.append(out)
    out=[[0]*(2*w-1) for _ in range(2*h-1)]
    for x in range(2*w-1):
        out[0][x]=q15(0x7333*horizontal[0][x]+0x0ccd*horizontal[1][x])
        for y in range(h-1):
            out[2*y+1][x]=wrap_i16((horizontal[y][x]+horizontal[y+1][x]+1)>>1)
            if y+1<h-1:
                c=y+1; out[2*c][x]=q15(0x6666*horizontal[c][x]+0x0ccd*(horizontal[c-1][x]+horizontal[c+1][x]))
        out[-1][x]=q15(0x7333*horizontal[-1][x]+0x0ccd*horizontal[-2][x])
    return out

def load(uc):
    with ELF.open('rb') as f:
        e=ELFFile(f); segs=[s for s in e.iter_segments() if s['p_type']=='PT_LOAD']; lo=min(s['p_vaddr'] for s in segs)&~0xfff; hi=(max(s['p_vaddr']+s['p_memsz'] for s in segs)+0xfff)&~0xfff
        uc.mem_map(lo,hi-lo,UC_PROT_ALL)
        for s in segs:
            if s['p_filesz']: uc.mem_write(s['p_vaddr'],s.data())

def run_case(name,src,pad=4,crop=(0,0)):
    global CURSOR
    h=len(src); w=len(src[0]); assert h>=2 and w>=2 and all(len(r)==w for r in src)
    stride=2*w+pad; ph=2*h-1-crop[1]; pw=2*w-1-crop[0]; pstride=2*pw+6
    uc=Uc(UC_ARCH_ARM64,UC_MODE_ARM); load(uc)
    for a,n in ((RET,0x1000),(STACK,0x10000),(CHILD,0x1000),(CDESC,0x1000),(CDATA,0x10000),(PARENT,0x1000),(PDESC,0x1000),(PDATA,0x20000),(VIEW,0x1000),(ARENA,0x100000)):
        uc.mem_map(a,n,UC_PROT_ALL)
    raw=bytearray([0xA5]*(stride*h))
    for y,row in enumerate(src):
        for x,v in enumerate(row): raw[y*stride+2*x:y*stride+2*x+2]=int(v).to_bytes(2,'little',signed=True)
    uc.mem_write(CDATA,bytes(raw)); uc.mem_write(CDESC,desc(CDATA,w,h,stride)); uc.mem_write(CHILD+8,CDESC.to_bytes(8,'little'))
    uc.mem_write(PDATA,bytes([0]*(pstride*ph))); uc.mem_write(PDESC,desc(PDATA,pw,ph,pstride)); uc.mem_write(PARENT+8,PDESC.to_bytes(8,'little'))
    calls=[]; bad=[]; cur=ARENA; hits=[]
    def hook(e,a,size,u):
        nonlocal cur
        if a in (0x3269ac,0x3a32a0,0x325c40): hits.append(hex(a))
        lr=e.reg_read(UC_ARM64_REG_X30)
        if a==0x3f1a98:
            e.reg_write(UC_ARM64_REG_PC,lr); return
        if a==0x3fbba0:
            p=e.reg_read(UC_ARM64_REG_X0); v=e.reg_read(UC_ARM64_REG_X1)&255; n=e.reg_read(UC_ARM64_REG_X2)
            if n:e.mem_write(p,bytes([v])*n)
            e.reg_write(UC_ARM64_REG_X0,p); e.reg_write(UC_ARM64_REG_PC,lr); calls.append(['memset',n,v]); return
        if a==0x3f19f4:
            n=e.reg_read(UC_ARM64_REG_X0); p=cur; cur+=(n+15)&~15
            e.reg_write(UC_ARM64_REG_X0,p); e.reg_write(UC_ARM64_REG_PC,lr); calls.append(['alloc',n,hex(p)]); return
        if a==0xf0b28:
            ow,oh,ch,bits,target=[e.reg_read(r) for r in (UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X3,UC_ARM64_REG_X4)]
            assert bits==0x80000010,(hex(bits),ow,oh)
            outst=ow*2; data=cur; cur+=max(outst*oh,1)+0x40; dp=cur; cur+=0x40
            e.mem_write(dp,desc(data,ow,oh,outst)); e.mem_write(data,bytes([0xA7])*(outst*oh)); e.mem_write(target,dp.to_bytes(8,'little'))
            e.reg_write(UC_ARM64_REG_X0,1); e.reg_write(UC_ARM64_REG_PC,lr); calls.append(['ctor',ow,oh,ch,hex(bits),hex(target),hex(dp)]); return
    uc.hook_add(UC_HOOK_CODE,hook)
    def invalid(e,access,address,size,value,u): bad.append({'access':access,'address':hex(address),'size':size,'pc':hex(e.reg_read(UC_ARM64_REG_PC)),'lr':hex(e.reg_read(UC_ARM64_REG_X30))}); return False
    uc.hook_add(UC_HOOK_MEM_INVALID,invalid)
    error=None
    try:
        # Make a native region-view wrapper over child, as the builder does.
        uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RET); uc.reg_write(UC_ARM64_REG_X0,VIEW); uc.reg_write(UC_ARM64_REG_X1,CHILD); uc.reg_write(UC_ARM64_REG_X2,0); uc.reg_write(UC_ARM64_REG_X3,0); uc.reg_write(UC_ARM64_REG_X4,w); uc.reg_write(UC_ARM64_REG_X5,h)
        uc.emu_start(0x325c40,RET,count=5_000_000)
        uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RET); uc.reg_write(UC_ARM64_REG_X0,16); uc.reg_write(UC_ARM64_REG_X1,VIEW); uc.reg_write(UC_ARM64_REG_X2,PARENT)
        uc.emu_start(0x3269ac,RET,count=10_000_000)
    except Exception as ex:
        error=f'{type(ex).__name__}: {ex}'
    viewdp=int.from_bytes(uc.mem_read(VIEW+8,8),'little')
    actual=[]
    for y in range(ph):
        row=[]
        for x in range(pw): row.append(int.from_bytes(uc.mem_read(PDATA+y*pstride+2*x,2),'little',signed=True))
        actual.append(row)
    # Parent began at zero, so the signed-i16 predictor is residual negated modulo 2^16.
    recovered=[[-(((v+0x8000)&0xffff)-0x8000) if v!=-32768 else -32768 for v in row] for row in actual]
    expected=[row[:pw] for row in reference_expand(src)[:ph]]
    return {'name':name,'child_shape':[w,h],'parent_shape':[pw,ph],'child_stride':stride,'parent_stride':pstride,'source_sha256_with_padding':hashlib.sha256(raw).hexdigest(),'source':src,'native_return_pc':hex(uc.reg_read(UC_ARM64_REG_PC)),'expected_return_pc':hex(RET),'entry_hits':hits.count('0x3269ac'),'helper_hits':hits.count('0x3a32a0'),'view_descriptor':hex(viewdp),'calls':calls,'invalid_memory':bad,'error':error,'residual_parent':actual,'recovered_predictor_i16':recovered,'reference_predictor_i16':expected,'exact_reference_match':recovered==expected}

def cases():
    edge=[-32768,-32767,-1,0,1,32766,32767]
    return [
      ('min-constant-2x2',[[-32768]*2 for _ in range(2)],0),
      ('alternating-extremes-3x3',[[(-32768 if (x+y)&1==0 else 32767) for x in range(3)] for y in range(3)],2),
      ('padded-edge-mix-7x5',[[edge[(3*x+5*y)%len(edge)] for x in range(7)] for y in range(5)],6),
    ]

def main():
    assert hashlib.sha256(ELF.read_bytes()).hexdigest()==SHA
    out=[run_case(n+f'-crop{cx}{cy}',d,p,(cx,cy))
         for n,d,p in cases() for cx,cy in ((0,0),(1,0),(0,1),(1,1))]
    for r in out:
        assert r['native_return_pc']==hex(RET),r
        assert r['entry_hits']==1 and r['helper_hits']>=1,r
        assert not r['invalid_memory'] and r['error'] is None,r
        assert r['exact_reference_match'],r
    print(json.dumps({'elf_sha256':SHA,'entry':'0x3269ac','interpretation':'full expansion/residual is the composed 0x3269ac path; 0x3a32a0 alone is a sparse horizontal intermediate','cases':out},indent=2))

if __name__=='__main__': main()
