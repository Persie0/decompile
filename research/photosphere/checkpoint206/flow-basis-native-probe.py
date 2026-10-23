#!/usr/bin/env python3
"""Execute original CameraRotationModel Update then Project for a three-ray batch.

Pinned to original liblightcycle.so. Update and Project machine code run in
Unicorn; sincosf, allocation/free, memory-fill, and mutex imports are stubbed.
"""
from __future__ import annotations
import hashlib, json, math, struct
from pathlib import Path
import sys
sys.path.insert(0, "/tmp/gcam206-python")
from elftools.elf.elffile import ELFFile
from unicorn import UC_ARCH_ARM64, UC_HOOK_CODE, UC_MODE_ARM, Uc
from unicorn.arm64_const import *
ROOT=Path(__file__).resolve().parents[4]
ELF=ROOT/"decompile189/research/native/liblightcycle.so"
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
UPDATE=0xfd9ac; PROJECT=0xfd76c; SENTINEL=0x700100
MODEL=0x900000; DELTA=0x901000; MATRIX=0x902000; RAYS=0x903000; SCRATCH=0x904000; OUT=0x905000; STACK=0x800000

def desc(ptr, rows, cols): return struct.pack('<QQQ',ptr,rows,cols)
def f32s(ptr,n): return list(struct.unpack('<'+'f'*n,uc.mem_read(ptr,4*n)))
def map_elf(uc):
  with ELF.open('rb') as f:
    elf=ELFFile(f)
    for seg in elf.iter_segments():
      if seg['p_type']=='PT_LOAD' and seg['p_filesz']:
        st=seg['p_vaddr']&~0xfff; en=(seg['p_vaddr']+seg['p_memsz']+0xfff)&~0xfff
        try: uc.mem_map(st,en-st)
        except: pass
        f.seek(seg['p_offset']); uc.mem_write(seg['p_vaddr'],f.read(seg['p_filesz']))

def run(delta, ray):
  global uc
  uc=Uc(UC_ARCH_ARM64,UC_MODE_ARM); uc.mem_map(0x700000,0x10000); uc.mem_map(STACK,0x10000); uc.mem_map(0x900000,0x10000); map_elf(uc)
  # CameraRotationModel stores projected rays as its +8 3xN matrix descriptor.
  uc.mem_write(MODEL+8,desc(SCRATCH,3,3))
  uc.mem_write(DELTA,struct.pack('<3f',*delta)); uc.mem_write(0x906000,desc(DELTA,3,1)); uc.mem_write(0x906100,desc(MATRIX,3,3))
  rays=[ray,(.4,-.1,-1.0),(-.15,.25,-1.0)]; uc.mem_write(RAYS,struct.pack('<9f',*(v for r in rays for v in r))); uc.mem_write(SCRATCH,bytes(36)); uc.mem_write(OUT,bytes(24))
  uc.mem_write(0x906200,desc(RAYS,3,3)); uc.mem_write(0x906300,desc(SCRATCH,3,3)); uc.mem_write(0x906400,struct.pack('<3Q',OUT,OUT+24,OUT+24))
  sp=STACK+0x8000; uc.reg_write(UC_ARM64_REG_SP,sp)
  calls=[]; alloc=[0x907000]; recent=[]
  def hook(m,a,size,data):
    recent.append(a)
    if len(recent)>20: recent.pop(0)
    if a==SENTINEL: m.emu_stop(); return
    if a in (0x3fc6a0,0x3fbb00): # pthread lock / unresolved imported no-op on single-threaded fixture
      m.reg_write(UC_ARM64_REG_X0,0); m.reg_write(UC_ARM64_REG_PC,m.reg_read(UC_ARM64_REG_X30)); calls.append(('stub',hex(a))); return
    if a==0x3fbc00: # malloc/new
      n=max(16,m.reg_read(UC_ARM64_REG_X0)); p=(alloc[0]+15)&~15; alloc[0]=p+n+32; m.reg_write(UC_ARM64_REG_X0,p); m.reg_write(UC_ARM64_REG_PC,m.reg_read(UC_ARM64_REG_X30)); calls.append(('alloc',n,p)); return
    if a==0x3fbbf0: # free
      m.reg_write(UC_ARM64_REG_PC,m.reg_read(UC_ARM64_REG_X30)); return
    if a==0x3fbba0: # memset
      p=m.reg_read(UC_ARM64_REG_X0); v=m.reg_read(UC_ARM64_REG_X1)&255; n=m.reg_read(UC_ARM64_REG_X2); m.mem_write(p,bytes([v])*min(n,0x10000)); m.reg_write(UC_ARM64_REG_X0,p); m.reg_write(UC_ARM64_REG_PC,m.reg_read(UC_ARM64_REG_X30)); return
    if a==0x3fbbc0: # sincosf(float, float *sin, float *cos)
      angle=struct.unpack('<f',struct.pack('<I',m.reg_read(UC_ARM64_REG_S0)&0xffffffff))[0]
      p_s=m.reg_read(UC_ARM64_REG_X0); p_c=m.reg_read(UC_ARM64_REG_X1)
      m.mem_write(p_s,struct.pack('<f',math.sin(angle))); m.mem_write(p_c,struct.pack('<f',math.cos(angle)))
      m.reg_write(UC_ARM64_REG_PC,m.reg_read(UC_ARM64_REG_X30)); calls.append(angle)
  uc.hook_add(UC_HOOK_CODE,hook)
  def call(addr, regs):
    for reg,val in regs.items(): uc.reg_write(reg,val)
    uc.reg_write(UC_ARM64_REG_SP,sp); uc.reg_write(UC_ARM64_REG_X30,SENTINEL); uc.reg_write(UC_ARM64_REG_PC,addr)
    try: uc.emu_start(addr,SENTINEL+4,count=300000)
    except Exception as e: raise RuntimeError(f'fault at {uc.reg_read(UC_ARM64_REG_PC):#x}; callbacks={calls}; recent={[hex(v) for v in recent]}') from e
  call(UPDATE,{UC_ARM64_REG_X0:MODEL,UC_ARM64_REG_X1:0x906000,UC_ARM64_REG_X2:0x906100})
  matrix=f32s(MATRIX,9)
  call(PROJECT,{UC_ARM64_REG_X0:MODEL,UC_ARM64_REG_X1:0x906100,UC_ARM64_REG_X2:0x906200,UC_ARM64_REG_X3:0x906400})
  out=f32s(OUT,6); transformed=f32s(SCRATCH,9)
  return {'delta':delta,'ray':rays,'update_matrix_rowmajor':matrix,'transformed_native_rays_3x3':transformed,'projected_xy':out,'post_desc_model':[hex(x) for x in struct.unpack('<3Q',uc.mem_read(MODEL+8,24))],'post_desc_scratch':[hex(x) for x in struct.unpack('<3Q',uc.mem_read(0x906300,24))],'post_desc_out':[hex(x) for x in struct.unpack('<3Q',uc.mem_read(0x906400,24))],'import_calls':calls}

def main():
  digest=hashlib.sha256(ELF.read_bytes()).hexdigest(); assert digest==SHA,digest
  cases=[run([.01,.02,.03],[.2,.3,-1.0]),run([0,0,.03],[.2,.3,-1.0])]
  for case in cases:
    m=case['update_matrix_rowmajor']; rays=case['ray']; transformed=case['transformed_native_rays_3x3']; projected=case['projected_xy']
    for j,ray in enumerate(rays):
      expected=[sum(m[3*k+i]*ray[k] for k in range(3)) for i in range(3)]
      actual=transformed[3*j:3*j+3]
      assert max(abs(a-b) for a,b in zip(expected,actual))<2e-6,(expected,actual)
      projected_expected=[actual[0]/-actual[2],actual[1]/actual[2]]
      projected_actual=projected[2*j:2*j+2]
      assert max(abs(a-b) for a,b in zip(projected_expected,projected_actual))<2e-6,(projected_expected,projected_actual)
  print(json.dumps({'elf_sha256':digest,'execution':'original Update (+0x20) then Project (+0x10), 3x3 ray batch; sincosf, allocator/free, memory-fill, and mutex imports stubbed','assertions':'Project transformed each native ray by transpose(Update matrix), then applied x/-z and y/z projection','cases':cases},indent=2))
if __name__=='__main__': main()
