#!/usr/bin/env python3
"""Original patch crop, RGB boundary extension and controlled warp handoff.

The storage-only VM and hash-pinned ELF are inherited from checkpoint209.
0x323310 cases replace only the mapper virtual call with declared RGB bytes;
they establish clipping/view/extension, not actual camera reprojection.
"""
from pathlib import Path
import json, struct, sys
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'research/photosphere/checkpoint209'))
from native_canvas_output_fixtures import VM, SHA
from unicorn.arm64_const import *

REGS = [UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2,
        UC_ARM64_REG_X3, UC_ARM64_REG_X4, UC_ARM64_REG_X5,
        UC_ARM64_REG_X6, UC_ARM64_REG_X7]

def read_rect(vm, p):
    return list(struct.unpack('<iiii', vm.uc.mem_read(p,16)))

def rgb_plane(vm, w, h, pixels, padding=5):
    stride=w*3+padding; raw=bytearray([0xe3]*(stride*h))
    for y in range(h): raw[y*stride:y*stride+w*3]=bytes(pixels[y*w*3:(y+1)*w*3])
    p=vm.byte_plane(w,h,raw,stride)
    vm.uc.mem_write(vm.u64(p['wrap']+8)+16,struct.pack('<I',3))
    vm.uc.mem_write(vm.u64(p['wrap']+8)+24,struct.pack('<I',8))
    return p,bytes(raw)

def masks(vm,w,h,values,padding=3):
    stride=w+padding; raw=bytearray([0xd7]*(stride*h))
    for y in range(h): raw[y*stride:y*stride+w]=bytes(values[y*w:(y+1)*w])
    p=vm.byte_plane(w,h,raw,stride)
    vm.uc.mem_write(vm.u64(p['wrap']+8)+24,struct.pack('<I',8))
    return p,bytes(raw)

def extension_case(name,w,h,mask,pixels):
    vm=VM(); m,mraw=masks(vm,w,h,mask); p,praw=rgb_plane(vm,w,h,pixels)
    vm.call(0x3252b0,m['wrap'],p['wrap'])
    output=bytes(vm.uc.mem_read(p['data'],len(praw)))
    assert bytes(vm.uc.mem_read(m['data'],len(mraw)))==mraw
    assert all(output[y*p['stride']+w*3:(y+1)*p['stride']]==praw[y*p['stride']+w*3:(y+1)*p['stride']] for y in range(h))
    return dict(name=name,width=w,height=h,mask_stride=m['stride'],rgb_stride=p['stride'],mask=list(mraw),input=list(praw),output=list(output))

def crop_case(source_rect, crop_rect):
    vm=VM();w=source_rect[2]-source_rect[0]+1;h=source_rect[3]-source_rect[1]+1
    m,raw=masks(vm,w,h,[(x*37+y*59+13)&255 for y in range(h) for x in range(w)])
    rp=vm.alloc(32);out=vm.alloc(0x40)
    vm.uc.mem_write(rp,struct.pack('<iiiiiiii',*source_rect,*crop_rect))
    vm.uc.reg_write(UC_ARM64_REG_X8,out);vm.call(0x31fb10,m['wrap'],rp,rp+16)
    p=vm.plane(out)
    assert bytes(vm.uc.mem_read(m['data'],len(raw)))==raw
    return dict(source_rect=source_rect,crop_rect=crop_rect,width=w,height=h,stride=m['stride'],input=list(raw),output_width=p['width'],output_height=p['height'],output_stride=p['stride'],offset=p['data']-m['data'],output=list(vm.active(p)))

def handoff_case(name,canvas,roi,values):
    vm=VM();w=roi[2]-roi[0]+1;h=roi[3]-roi[1]+1
    mask,raw=masks(vm,w,h,values);rp=vm.alloc(16);clipped=vm.alloc(16);out=vm.alloc(0x40)
    vm.uc.mem_write(rp,struct.pack('<iiii',*roi));vm.uc.mem_write(vm.parent+0x1c,struct.pack('<iiii',*canvas))
    vm.uc.mem_write(vm.parent+0x200,struct.pack('<i',1))
    captured={}
    def mapper(v):
        r=[v.uc.reg_read(reg) for reg in REGS]
        p=v.plane(r[7]);before=v.active(p,3)
        assert not any(before)
        pixels=[0 if (x+y)%4==0 else (x*37+y*59+c*41+13)%255+1 for y in range(p['height']) for x in range(p['width']) for c in range(3)]
        for y in range(p['height']): v.uc.mem_write(p['data']+y*p['stride'],bytes(pixels[y*p['width']*3:(y+1)*p['width']*3]))
        captured.update(step=r[1],source_index=r[2],roi=read_rect(v,r[3]),offset=list(struct.unpack('<ii',v.uc.mem_read(r[4],8))),source_handle_matches=r[5]==0x74100000,threads=r[6],width=p['width'],height=p['height'],mapped_rgb=pixels)
        v.ret()
    vm.overrides[0x33ea50]=mapper
    # Nonfatal degenerate-ROI logging rejoins the original return predicates.
    vm.overrides[0x323560]=lambda v:v.uc.reg_write(UC_ARM64_REG_PC,0x323548)
    vm.uc.reg_write(UC_ARM64_REG_X6,out);vm.uc.reg_write(UC_ARM64_REG_X7,clipped)
    result=vm.call(0x323310,vm.parent,17,0x74100000,0x74000000,rp,mask['wrap'])
    assert bytes(vm.uc.mem_read(mask['data'],len(raw)))==raw
    output=list(vm.active(vm.plane(out),3)) if captured else []
    return dict(name=name,canvas=canvas,roi=roi,mask=values,mask_stride=mask['stride'],returned=result,clipped=read_rect(vm,clipped),mapper=captured,output=output)

def main():
    cases=[]
    def make(name,w,h,mask,seeds):
        p=[0]*(w*h*3)
        for x,y,color in seeds:p[(y*w+x)*3:(y*w+x+1)*3]=color
        cases.append(extension_case(name,w,h,mask,p))
    make('one_center',7,5,[int(2<=x<=4 and 1<=y<=3) for y in range(5) for x in range(7)],[(3,2,[20,40,60])])
    make('competing_fronts',9,5,[0]*45,[(1,2,[11,31,51]),(7,2,[121,141,161])])
    make('channel_zero_is_not_seed',5,4,[0]*20,[(1,1,[0,40,60]),(3,2,[20,0,60]),(4,3,[20,40,0])])
    make('replace_partial_outside',7,3,[int(x==0) for y in range(3) for x in range(7)],[(0,1,[11,22,33]),(4,1,[0,44,55])])
    make('protect_partial_inside',7,3,[int(x in (0,4)) for y in range(3) for x in range(7)],[(0,1,[11,22,33]),(4,1,[0,44,55])])
    make('nonbinary_mask',7,3,[100 if x==3 else 0 for y in range(3) for x in range(7)],[(0,0,[11,22,33]),(6,2,[99,88,77])])
    make('all_masked',5,3,[1]*15,[(2,1,[11,22,33])])
    make('one_column',1,7,[0]*7,[(0,3,[11,22,33])])
    make('one_row',7,1,[0]*7,[(3,0,[11,22,33])])
    make('one_pixel',1,1,[0],[(0,0,[11,22,33])])
    crops=[crop_case(*c) for c in [([0,0,8,6],[2,1,7,5]),([-6,4,2,10],[-4,6,2,10]),([2,-6,10,0],[2,-6,10,0]),([-9,-7,-1,-1],[-1,-1,-1,-1])]]
    handoffs=[handoff_case(name,canvas,roi,[int((x+y)%3!=0) for y in range(roi[3]-roi[1]+1) for x in range(roi[2]-roi[0]+1)]) for name,canvas,roi in [
        ('contained',[0,0,16,12],[2,2,10,8]),('clipped_all_sides',[0,0,8,6],[-2,-4,12,10]),('negative_origin',[-8,-6,8,6],[-10,-4,2,8]),('disjoint',[0,0,8,6],[10,2,14,6]),('touch_column',[0,0,8,6],[8,0,12,6]),('touch_row',[0,0,8,6],[0,6,8,10])]]
    data=dict(elf_sha256=SHA,entries=dict(crop='0x31fb10',extension='0x3252b0',handoff='0x323310'),scope='Controlled 0x33ea50 mapper supplies declared RGB bytes. No camera reprojection or threads are claimed.',extension=cases,crop=crops,handoff=handoffs)
    Path(__file__).with_name('native-patch-fixtures.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(dict(extension=len(cases),crop=len(crops),handoff=len(handoffs))))

if __name__=='__main__':main()
