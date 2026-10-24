#!/usr/bin/env python3
"""Original strip driver and projected mask-bound arithmetic with declared virtual inputs."""
import json,struct
from pathlib import Path
from runtime import VM,SHA,REGS
from unicorn import UC_PROT_ALL
from unicorn.arm64_const import *

def vector(vm,raw,stride):
    data=vm.alloc(max(len(raw),16));vm.uc.mem_write(data,raw)
    v=vm.alloc(24);vm.uc.mem_write(v,struct.pack('<QQQ',data,data+len(raw),data+len(raw)))
    return v,data

def blend(name,canvas,roi,will=True,worker_result=False):
    vm=VM();p=vm.parent;vt=vm.alloc(0x80);obj=vm.alloc(8);ovt=vm.alloc(0x50)
    vm.uc.mem_write(p,struct.pack('<Q',vt));vm.uc.mem_write(p+8,b'\x01\x01\x01')
    vm.uc.mem_write(p+0x14,struct.pack('<ii',*canvas));vm.uc.mem_write(obj,struct.pack('<Q',ovt))
    a=vm.ns['RET']+0x200;b=a+4;c=a+8
    vm.uc.mem_write(vt+0x18,struct.pack('<Q',a));vm.uc.mem_write(vt+0x50,struct.pack('<Q',b))
    vm.uc.mem_write(ovt+0x28,struct.pack('<Q',c))
    vm.overrides[a]=lambda v:v.ret(int(will));vm.overrides[c]=lambda v:v.ret(canvas[0]|canvas[1]<<32)
    l,t,r,bot=roi;w=r-l+1;h=bot-t+1;stride=w+5
    data=0x80000000;n=stride*h;vm.uc.mem_map(data,(n+0xfff)&~0xfff,UC_PROT_ALL)
    raw=(bytes([1])*w+bytes([0xd7])*5)*h;vm.uc.mem_write(data,raw)
    desc=vm.alloc(0x30);wrap=vm.alloc(0x20)
    vm.uc.mem_write(desc,vm.ns['desc'](data,w,h,stride));vm.uc.mem_write(desc+24,struct.pack('<I',8))
    vm.uc.mem_write(wrap+8,struct.pack('<Q',desc));rp=vm.alloc(16);vm.uc.mem_write(rp,struct.pack('<iiii',*roi))
    calls=[]
    def worker(v):
        regs=[v.uc.reg_read(reg) for reg in REGS];rect=list(struct.unpack('<iiii',v.uc.mem_read(regs[4],16)))
        m=v.plane(regs[5]);offset=m['data']-data;my,mx=divmod(offset,stride)
        first=bytes(v.uc.mem_read(m['data'],min(m['width'],3)))
        calls.append(dict(rect=rect,mask_offset=[mx,my],mask_size=[m['width'],m['height']],zero_left_columns=2 if first[:2]==b'\0\0' else 0))
        if first[:2]==b'\0\0':
            assert all(bytes(v.uc.mem_read(m['data']+y*m['stride'],2))==b'\0\0' for y in range(m['height']))
        v.ret(int(worker_result))
    vm.overrides[b]=worker
    returned=vm.call(0x320058,p,0x74100000,17,obj,rp,wrap)
    assert bytes(vm.uc.mem_read(data,n))==raw
    return dict(name=name,canvas=canvas,roi=roi,will_blend=will,worker_result=worker_result,returned=returned,calls=calls)

def bounds(name,rect,clip,padding,width,height,wrap):
    vm=VM();context=vm.alloc(8);vt=vm.alloc(0x68);mode=vm.alloc(8);mvt=vm.alloc(0x50)
    vm.uc.mem_write(context,struct.pack('<Q',vt));vm.uc.mem_write(mode,struct.pack('<Q',mvt))
    for slot,value in [(0x50,1),(0x28,width|height<<32),(0x60,mode)]:
        address=vm.ns['RET']+0x300+slot;vm.uc.mem_write(vt+slot,struct.pack('<Q',address))
        vm.overrides[address]=lambda v,value=value:v.ret(value)
    address=vm.ns['RET']+0x400;vm.uc.mem_write(mvt+0x48,struct.pack('<Q',address));vm.overrides[address]=lambda v:v.ret(int(wrap))
    source,_=vector(vm,struct.pack('<iiii',*rect),16);out,outdata=vector(vm,bytes(16),16);cl=vm.alloc(16);vm.uc.mem_write(cl,struct.pack('<iiii',*clip))
    vm.call(0x337ab8,context,source,cl,padding,out)
    return dict(name=name,rect=rect,clip=clip,padding=padding,width=width,height=height,wrap=wrap,output=list(struct.unpack('<iiii',vm.uc.mem_read(outdata,16))))

def projected(points):
    vm=VM();ctx=vm.alloc(8);vt=vm.alloc(0x60);vm.uc.mem_write(ctx,struct.pack('<Q',vt))
    for slot,value in [(0x50,len(points)),(0x38,360|180<<32)]:
        a=vm.ns['RET']+0x500+slot;vm.uc.mem_write(vt+slot,struct.pack('<Q',a));vm.overrides[a]=lambda v,value=value:v.ret(value)
    a=vm.ns['RET']+0x600;vm.uc.mem_write(vt+0x18,struct.pack('<Q',a))
    def project(v):
        index=v.uc.reg_read(UC_ARM64_REG_X1);dst=v.uc.reg_read(UC_ARM64_REG_X3)
        v.uc.mem_write(dst,struct.pack('<ff',*points[index]));v.ret(1)
    vm.overrides[a]=project
    one,d1=vector(vm,bytes(len(points)*8),8);two,d2=vector(vm,bytes(len(points)*8),8)
    vm.call(0x337f4c,ctx,one,two)
    return dict(points=points,first=list(struct.unpack('<'+'i'*len(points)*2,vm.uc.mem_read(d1,len(points)*8))),second=list(struct.unpack('<'+'i'*len(points)*2,vm.uc.mem_read(d2,len(points)*8))))

if __name__=='__main__':
    cases=[blend(*v) for v in [
        ('small',[10000,10000],[2,4,1001,203]),
        ('split',[10000,10000],[0,0,2999,1999]),
        ('threshold_ten_million',[20000,10000],[0,0,5999,999]),
        ('five_overlapping_strips',[20000,20000],[-4000,0,17999,999]),
        ('will_false',[100,100],[2,4,51,43],False),
        ('worker_false',[100,100],[2,4,51,43],True,False),
        ('worker_true',[100,100],[2,4,51,43],True,True)]]
    rects=[bounds(name,r,cl,p,8,6,wrap) for name,r,cl,p,wrap in [
        ('inside',[2,1,5,4],[0,0,7,5],1,False),
        ('right_wrap',[7,1,8,4],[0,0,7,5],1,True),
        ('left_cross',[0,1,2,4],[0,0,7,5],1,True),
        ('full_span',[-2,1,7,4],[0,0,7,5],1,True),
        ('vertical_clip',[2,-2,5,7],[0,2,6,4],0,False),
        ('horizontal_clip_ignored',[2,1,5,4],[4,0,4,5],0,False),
        ('zero_padding',[2,2,5,4],[0,0,7,5],0,True),
        ('odd_negative_alignment',[-1,1,2,4],[0,0,7,5],0,True)]]
    rounding=[projected(p) for p in [
        [[-.5,-1.5],[-2.5,359.5],[.49999,.5],[1.5,-.50001]],
        [[12.25,40.75],[359.5,179.5],[-3.6,-4.4],[0,0]],
        [[-1.0001,1.0001],[100.5,-100.5],[16777214.0,-16777214.0]]]]
    Path(__file__).with_name('native-blend-bounds-fixtures.json').write_text(json.dumps(dict(elf_sha256=SHA,scope='Driver WillItBlend/worker and geometry virtual methods controlled; original strip/crop and mask-bound arithmetic execute.',blend=cases,bounds=rects,rounding=rounding),indent=2)+'\n')
    print(json.dumps(dict(blend=len(cases),worker_calls=sum(len(c['calls']) for c in cases),bounds=len(rects),projection_pairs=sum(len(c['points']) for c in rounding))))
