#!/usr/bin/env python3
"""Hash-guarded raw ffab0 sampler boundary probe; intentionally fails closed."""
import hashlib
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_PROT_ALL, UC_HOOK_CODE, UC_HOOK_MEM_INVALID
from unicorn.arm64_const import *

ELF='research/native/liblightcycle.so'
WANT='878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1'
PAGE=0x1000
blob=open(ELF,'rb').read(); got=hashlib.sha256(blob).hexdigest()
if got != WANT: raise SystemExit(f'ELF hash mismatch: {got}')
with open(ELF,'rb') as f:
    elf=ELFFile(f); loads=[s for s in elf.iter_segments() if s['p_type']=='PT_LOAD']
    lo=min(s['p_vaddr'] & -PAGE for s in loads)
    hi=max((s['p_vaddr']+s['p_memsz']+PAGE-1)&-PAGE for s in loads)
    if hi-lo > 0x800000: raise SystemExit(f'unexpected ELF span {hi-lo:#x}')
    mu=Uc(UC_ARCH_ARM64,UC_MODE_ARM); mu.mem_map(lo,hi-lo,UC_PROT_ALL)
    for s in loads:
        d=blob[s['p_offset']:s['p_offset']+s['p_filesz']]
        mu.mem_write(s['p_vaddr'],d)
        if s['p_memsz']>s['p_filesz']: mu.mem_write(s['p_vaddr']+s['p_filesz'],b'\0'*(s['p_memsz']-s['p_filesz']))

# Minimal descriptors make the target/source row counts zero. The purpose is to
# learn whether ffab0's image-sampler call can be entered without its owner ABI.
base=0x500000; mu.mem_map(base,0x20000,UC_PROT_ALL)
stack=0x700000; mu.mem_map(stack,0x10000,UC_PROT_ALL)
stop=0x710000; mu.mem_map(stop,0x1000,UC_PROT_ALL)
obj=base+0x1000; src_img=base+0x1200; dst_img=base+0x1400
# ffab0 reads sampler subobjects at this+0x48 and this+0xa8.
mu.mem_write(obj+0x48,src_img.to_bytes(8,'little'))
mu.mem_write(obj+0xa8,dst_img.to_bytes(8,'little'))
# Three-float projected rays, source coefficient rows, source intensities, and
# compact output vectors use ordinary pointer/size descriptors.
def q(addr, xs): mu.mem_write(addr,b''.join(int(x).to_bytes(8,'little') for x in xs))
points=base+0x2000; coeff=base+0x2100; it=base+0x2200; outp=base+0x2300; outit=base+0x2400
q(points,[0,3,0]); q(coeff,[0,3,2]); q(it,[0,1,0]); q(outp,[0,3,0]); q(outit,[0,1,0])
# f7dc's ninth argument is an image-view descriptor inherited from the caller.
# Leave it as an explicit zeroed record to establish the earliest boundary.
mu.mem_write(stack,b'\0'*0x1000); mu.mem_write(stop,b'\0'*0x1000)
fault=[]; pcs=[]; calls=[]
def code(uc,addr,size,user):
    if addr==stop: return
    pcs.append(addr)
    if addr in (0xff8b0,0xff8c8):
        calls.append((addr,uc.reg_read(UC_ARM64_REG_X21),uc.reg_read(UC_ARM64_REG_X8)))
    if not lo <= addr < hi:
        raise RuntimeError(f'out-of-image call {addr:#x}')
def invalid(uc,access,address,size,value,user):
    fault.append((access,address,size)); return False
mu.hook_add(UC_HOOK_CODE,code); mu.hook_add(UC_HOOK_MEM_INVALID,invalid)
mu.reg_write(UC_ARM64_REG_X0,obj); mu.reg_write(UC_ARM64_REG_X1,coeff)
mu.reg_write(UC_ARM64_REG_X2,points); mu.reg_write(UC_ARM64_REG_X3,it)
mu.reg_write(UC_ARM64_REG_X4,points); mu.reg_write(UC_ARM64_REG_X5,outp); mu.reg_write(UC_ARM64_REG_X6,outit)
mu.reg_write(UC_ARM64_REG_SP,stack+0x8000); mu.reg_write(UC_ARM64_REG_LR,stop)
try:
    mu.emu_start(0xffab0,stop,count=10000)
    outcome='returned'
except Exception as e:
    outcome=f'stopped: {e}'
pc=mu.reg_read(UC_ARM64_REG_PC)
print(f'ELF sha256={got}')
print('entry=ffab0; sample count=0; image-view ninth arg=zero record')
print('visited-tail=' + ','.join(f'{x:#x}' for x in pcs[-32:]))
print('sampler-vcalls=' + (','.join(f'{pc:#x}: receiver={receiver:#x}, target={target:#x}' for pc,receiver,target in calls) if calls else 'none'))
print(outcome)
print(f'fault-pc={pc:#x} x0={mu.reg_read(UC_ARM64_REG_X0):#x} x1={mu.reg_read(UC_ARM64_REG_X1):#x} x2={mu.reg_read(UC_ARM64_REG_X2):#x}')
print('invalid-memory=' + (','.join(f'access={a} addr={x:#x} size={n}' for a,x,n in fault) if fault else 'none'))
if outcome != 'returned':
    print('boundary: ffab0 -> ff7dc requires the owner-provided image-view descriptor and sampler subobject ABI; zero-sized feature buffers do not bypass sampling.')
