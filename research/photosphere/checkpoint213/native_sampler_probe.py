#!/usr/bin/env python3
"""Find binary32 half-byte boundaries, then execute the original RGB sampler.

The binary64/FMA baseline comparison reproduces the former live sampler. Its
result is diagnostic only; saved expected bytes always come from original code.
"""
import ctypes,json,random,struct
from pathlib import Path
from runtime import VM,SHA
from unicorn.arm64_const import *
def f32(v):return struct.unpack('<f',struct.pack('<f',v))[0]
def bits(v):return struct.unpack('<I',struct.pack('<f',v))[0]
fma=ctypes.CDLL(None).fma;fma.argtypes=[ctypes.c_double]*3;fma.restype=ctypes.c_double
def old(p,x,y):
    top=fma(p[1]-p[0],x,p[0]);bottom=fma(p[3]-p[2],x,p[2])
    return int(fma(bottom-top,y,top)+.5)
def single(p,x,y):
    top=f32(p[0]+f32(x*(p[1]-p[0])));bottom=f32(p[2]+f32(x*(p[3]-p[2])))
    return int(f32(f32(top+f32(y*f32(bottom-top)))+.5))
def main():
    rng=random.Random(213);vm=VM();src,original=vm.rgb(2,2,[0]*12,5);out=vm.alloc(3);cases=[];trials=0
    while len(cases)<12 and trials<500_000:
        trials+=1;p=[rng.randrange(256) for _ in range(4)];x=f32(rng.random())
        top=p[0]+x*(p[1]-p[0]);bottom=p[2]+x*(p[3]-p[2])
        if bottom==top:continue
        target=rng.randrange(min(p),max(p)+1)+.5;y=f32((target-top)/(bottom-top))
        if not 0<y<1 or old(p,x,y)==single(p,x,y):continue
        for row in range(2):vm.uc.mem_write(src['data']+row*src['stride'],bytes(c for value in p[row*2:row*2+2] for c in [value]*3))
        vm.uc.reg_write(UC_ARM64_REG_S0,bits(x));vm.uc.reg_write(UC_ARM64_REG_S1,bits(y))
        assert vm.call(0x116f7c,src['wrap'],out)==1
        output=list(vm.uc.mem_read(out,3));assert output==[single(p,x,y)]*3
        cases.append(dict(pixels=p,xy_bits=[bits(x),bits(y)],output=output,former_output=[old(p,x,y)]*3))
    assert len(cases)==12
    Path(__file__).with_name('native-sampler-fixtures.json').write_text(json.dumps(dict(elf_sha256=SHA,entry='0x116f7c',seed=213,candidate_trials=trials,cases=cases),indent=2)+'\n')
    print(json.dumps(dict(cases=len(cases),former_sampler_mismatches=len(cases),trials=trials)))
if __name__=='__main__':main()
