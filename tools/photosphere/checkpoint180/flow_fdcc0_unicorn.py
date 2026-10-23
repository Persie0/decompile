#!/usr/bin/env python3
"""Execute original raw-VA fdcc0 on a single preallocated sample. No import stubs."""
import hashlib, struct, sys
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_PROT_ALL, UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3, UC_ARM64_REG_X4, UC_ARM64_REG_SP, UC_ARM64_REG_LR

ELF='research/native/liblightcycle.so'
WANT='878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1'
PAGE=0x1000

def f32(x): return struct.pack('<f',x)
def u64(x): return struct.pack('<Q',x)
def putf(mu,addr,vals): mu.mem_write(addr,b''.join(f32(v) for v in vals))
def putq(mu,addr,vals): mu.mem_write(addr,b''.join(u64(v) for v in vals))

blob=open(ELF,'rb').read(); got=hashlib.sha256(blob).hexdigest()
if got != WANT: raise SystemExit(f'ELF hash mismatch: {got}')
with open(ELF,'rb') as f:
    elf=ELFFile(f)
    loads=[s for s in elf.iter_segments() if s['p_type']=='PT_LOAD']
    lo=min(s['p_vaddr'] & -PAGE for s in loads)
    hi=max((s['p_vaddr']+s['p_memsz']+PAGE-1)&-PAGE for s in loads)
    if hi-lo > 0x800000: raise SystemExit(f'unexpected image span {hi-lo:#x}')
    mu=Uc(UC_ARCH_ARM64,UC_MODE_ARM); mu.mem_map(lo,hi-lo,UC_PROT_ALL)
    for s in loads:
        data=blob[s['p_offset']:s['p_offset']+s['p_filesz']]
        mu.mem_write(s['p_vaddr'],data)
        if s['p_memsz']>s['p_filesz']:
            mu.mem_write(s['p_vaddr']+s['p_filesz'],b'\0'*(s['p_memsz']-s['p_filesz']))

# Single-sample fixture: normalized ray (x,y,-1), source-fixed gradient pair,
# temporal residual target-source. Every native output buffer is pre-sized.
pts=0x500000; grads=0x500100; residual=0x500200
outA=0x500300; outb=0x500400; inp=0x500500; desc_r=0x500600; desc_A=0x500700; desc_b=0x500800
scratch=0x500000; stack=0x700000; stack_size=0x10000; stop=0x710000
mu.mem_map(scratch,0x10000,UC_PROT_ALL)
mu.mem_map(stack,stack_size,UC_PROT_ALL); mu.mem_map(stop,0x1000,UC_PROT_ALL)
mu.mem_write(stop,b'\x00'*0x1000)
# Nonzero x/y/gradient/residual exercise all residual-dependent row terms.
x,y,gx,gy,it = 0.37,-0.29,1.25,-0.65,0.22
putf(mu,pts,[x,y,-1.0]); putf(mu,grads,[gx,gy]); putf(mu,residual,[it])
# input record: points ptr, component count=3, sample count=1, gradients begin/end
putq(mu,inp,[pts,3,1,grads,grads+8,grads+8])
# residual vector pair; A has shape [n,3], b has shape [n,1]
putq(mu,desc_r,[residual,residual+4,residual+4])
putq(mu,desc_A,[outA,1,3]); putq(mu,desc_b,[outb,1,1])

calls=[]
def hook(uc,addr,size,user):
    if not (lo <= addr < hi) and addr != stop:
        calls.append(addr); raise RuntimeError(f'unresolved/out-of-image call at {addr:#x}')
mu.hook_add(UC_HOOK_CODE,hook)
mu.reg_write(UC_ARM64_REG_X0,0x500900) # this pointer; success path does not dereference it
mu.reg_write(UC_ARM64_REG_X1,inp); mu.reg_write(UC_ARM64_REG_X2,desc_r)
mu.reg_write(UC_ARM64_REG_X3,desc_A); mu.reg_write(UC_ARM64_REG_X4,desc_b)
mu.reg_write(UC_ARM64_REG_SP,stack+stack_size-0x100); mu.reg_write(UC_ARM64_REG_LR,stop)
try:
    mu.emu_start(0xfdcc0,stop,count=5000)
except Exception as exc:
    pc=mu.reg_read(UC_ARM64_REG_X0)
    raise SystemExit(f'FAIL CLOSED: fdcc0 execution stopped: {exc}; output untouched/partial, x0={pc:#x}')
if mu.reg_read(UC_ARM64_REG_SP) != stack+stack_size-0x100:
    raise SystemExit('FAIL CLOSED: stack did not return to caller boundary')
row=struct.unpack('<3f',mu.mem_read(outA,12)); rhs=struct.unpack('<f',mu.mem_read(outb,4))[0]
expected=(gy*(-1-y*y)+x*y*gx-y*it, gx*(1+x*x)-x*y*gy-x*it, y*gx+x*gy)
exp_rhs=-it
print(f'ELF sha256={got}')
print(f'input ray=({x},{y},-1), source_coeff=({gx},{gy}), It=target-source={it}')
print('native fdcc0 row =',*[f'{v:.9g}' for v in row])
print(f'native fdcc0 b = {rhs:.9g}')
print('formula expected =',*[f'{v:.9g}' for v in expected],f'b={exp_rhs:.9g}')
print('absolute row errors =',*[f'{abs(a-b):.3g}' for a,b in zip(row,expected)],f'b={abs(rhs-exp_rhs):.3g}')
