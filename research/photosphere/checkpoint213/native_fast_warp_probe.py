#!/usr/bin/env python3
"""Execute actual FastPixelMapper construction, serial warp and RGB sampler.

Only the point-mapper virtual callback is controlled. Record callback inputs,
sample-coordinate bits and padded RGB output, without substituting interpolation.
"""
import json,struct
from pathlib import Path
from runtime import VM,SHA,REGS,fnv
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import *

def case(name,roi,sw,sh,spad,opad,mode,step=10):
    vm=VM();left,top,right,bottom=roi;w=right-left+1;h=bottom-top+1
    pixels=[(((x*73 ^ y*137 ^ c*29)+x*y*17)&255) if mode=='random' else
            ((x*37+y*59+c*41+13)%255)+1 for y in range(sh) for x in range(sw) for c in range(3)]
    src,sraw=vm.rgb(sw,sh,pixels,spad);out,oraw=vm.rgb(w,h,[0]*(w*h*3),opad)
    obj=vm.alloc(8);vt=vm.alloc(0x30);callback=vm.ns['RET']+0x200
    vm.uc.mem_write(obj,struct.pack('<Q',vt));vm.uc.mem_write(vt+0x10,struct.pack('<Q',callback))
    callbacks=[];samples=[]
    def point(v):
        r=[v.uc.reg_read(reg) for reg in REGS];xx,yy=struct.unpack('<ff',v.uc.mem_read(r[2],8))
        dx=xx-left;dy=yy-top
        valid=mode!='invalid' and (mode not in ('mixed','zero_border') or dx<w//2 or dy<3)
        px=.35+dx*.31+dy*.07+dx*dy*.009;py=.2+dy*.24+dx*.05+dx*dx*.006
        if mode=='zero_border':px-=.35
        raw=struct.pack('<ff',px,py);bits=struct.unpack('<II',raw)
        callbacks.append([int(xx),int(yy),int(valid),*bits])
        v.uc.mem_write(r[3],raw);v.ret(int(valid))
    vm.overrides[callback]=point
    def observe(uc,pc,size,user):
        if pc==0x116f7c:
            offset=uc.reg_read(UC_ARM64_REG_X1)-out['data'];y,x=divmod(offset,out['stride'])
            assert x%3==0 and 0<=x<w*3 and 0<=y<h
            samples.append([x//3,y,uc.reg_read(UC_ARM64_REG_S0),uc.reg_read(UC_ARM64_REG_S1)])
    vm.uc.hook_add(UC_HOOK_CODE,observe)
    fast=vm.call(0x33e930,obj);rp=vm.alloc(16);off=vm.alloc(8)
    vm.uc.mem_write(rp,struct.pack('<iiii',*roi));vm.uc.mem_write(off,bytes(8))
    vm.uc.reg_write(UC_ARM64_REG_X6,1);vm.uc.reg_write(UC_ARM64_REG_X7,out['wrap'])
    vm.call(0x33ea50,fast,step,17,rp,off,src['wrap'])
    raw=bytes(vm.uc.mem_read(out['data'],len(oraw)))
    assert bytes(vm.uc.mem_read(src['data'],len(sraw)))==sraw
    assert all(raw[y*out['stride']+w*3:(y+1)*out['stride']]==bytes([0xe3])*opad for y in range(h))
    return dict(name=name,roi=roi,source_size=[sw,sh],source_padding=spad,output_padding=opad,
                mode=mode,step=step,callback_points=callbacks,samples=samples,
                output=list(vm.active(out,3)),output_fnv64=fnv(vm.active(out,3)))

if __name__=='__main__':
    cases=[case(*c) for c in [
        ('full_valid_nonlinear',[0,0,16,12],11,9,5,7,'full'),
        ('mixed_negative_roi',[-4,-2,9,8],8,7,3,4,'mixed'),
        ('all_invalid',[3,-5,9,1],6,5,4,2,'invalid'),
        ('partial_edge_cells',[5,7,12,13],9,8,1,5,'full'),
        ('nonlinear_mixed_padded',[-7,4,7,15],10,8,6,3,'zero_border'),
        ('fractional_random_rgb',[-3,-4,20,13],17,13,7,5,'random'),
        ('duplicate_edge_nodes',[0,0,20,20],17,13,2,3,'full'),
        ('one_pixel',[2,-2,2,-2],3,3,2,3,'full')]]
    data=dict(elf_sha256=SHA,entries=['0x33e930','0x33ea50','0x33eda4','0x116f7c'],
              scope='Point callback and storage services controlled; actual grid/interpolation/RGB sampling execute, single thread.',cases=cases)
    Path(__file__).with_name('native-fast-warp-fixtures.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(dict(cases=len(cases),samples=sum(len(c['samples']) for c in cases))))
