#!/usr/bin/env python3
"""Execute original full serial Blend driver, actual worker and final RGB.

Only camera context callbacks and storage/logging services are supplied.
No worker, mapper, color, mask, accumulation or synchronization replacement.
No-wrap finalization uses the already measured normalize/fill/collapse/export.
"""
from pathlib import Path
import json,struct,sys
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'research/photosphere/checkpoint216'))
from native_source_worker_probe import VM,REGS,SHA,fnv,bits,rgb_plane,masks,tables,snapshot,owner_snapshot,read_rect
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import *

def case(name, rois, size=(16,16), mode='full'):
    width,height=size;levels,contrast=4,2
    vm=VM();parent=vm.call(0x31f140,1,levels,0,contrast);vm.parent=parent
    rect=vm.alloc(16);vm.uc.mem_write(rect,struct.pack('<4i',0,0,width-1,height-1))
    vm.call(0x31fcf0,parent,rect);base=tables(vm,levels,511)
    vm.overrides[0x323560]=lambda v:v.uc.reg_write(UC_ARM64_REG_PC,0x323548)
    context=vm.alloc(0x80);vtable=vm.alloc(0x80);wrap=vm.alloc(0x40);wvtable=vm.alloc(0x80)
    stubs=[vm.ns['RET']+x for x in (0x100,0x104,0x108,0x10c)]
    vm.uc.mem_write(context,struct.pack('<Q',vtable));vm.uc.mem_write(wrap,struct.pack('<Q',wvtable))
    for off,stub in zip((0x28,0x60,0x10),(stubs[0],stubs[1],stubs[3])):vm.uc.mem_write(vtable+off,struct.pack('<Q',stub))
    vm.uc.mem_write(wvtable+0x48,struct.pack('<Q',stubs[2]))
    vm.overrides[stubs[0]]=lambda v:v.ret((height<<32)|width)
    vm.overrides[stubs[1]]=lambda v:v.ret(wrap)
    vm.overrides[stubs[2]]=lambda v:v.ret(0)
    current={};active={};calls=[]
    def point(v):
        x,y=struct.unpack('<ff',v.uc.mem_read(v.uc.reg_read(REGS[2]),8))
        dx=(x-current['roi'][0])%width;dy=y-current['roi'][1]
        valid=mode!='invalid' and (mode!='mixed' or dx<current['mask_width']//2 or dy<3)
        px,py=bits(.35+dx*.31+dy*.07+dx*dy*.009),bits(.2+dy*.24+dx*.05+dx*dx*.006)
        active['callbacks'].append([int(x),int(y),valid,px,py])
        v.uc.mem_write(v.uc.reg_read(REGS[3]),struct.pack('<II',px,py));v.ret(int(valid))
    vm.overrides[stubs[3]]=point
    def owners():return [owner_snapshot(vm,parent+0x50+c*0x88,levels-(c!=0)) for c in range(3)]
    def observe(uc,pc,n,user):
        if pc==0x32114c:
            active.clear();active.update(roi=read_rect(vm,uc.reg_read(REGS[4])),return_pc=uc.reg_read(UC_ARM64_REG_X30),callbacks=[],samples=[],built_sources=[],mapped_rgb=None,clipped=None)
        elif active and pc==active.get('return_pc'):
            calls.append({k:v for k,v in active.items() if k not in ('return_pc','warp_view')}|dict(canvas=owners(),occupancy=snapshot(vm,base,levels)))
            active.clear()
        elif pc==0x33ea50:
            assert uc.reg_read(REGS[6])==1
            p=vm.plane(uc.reg_read(REGS[7]));assert not any(vm.active(p,3))
            active.update(clipped=read_rect(vm,uc.reg_read(REGS[3])),warp_view=p)
        elif pc==0x116f7c:
            p=active['warp_view'];offset=uc.reg_read(REGS[1])-p['data'];y,row=divmod(offset,p['stride']);assert row%3==0
            active['samples'].append([row//3,y,uc.reg_read(UC_ARM64_REG_S0),uc.reg_read(UC_ARM64_REG_S1)])
        elif pc==0x3234ec:active['mapped_rgb']=list(vm.active(active['warp_view'],3))
        elif pc==0x32a6a4:
            obj=uc.reg_read(REGS[0]);count=(vm.u64(obj+0x18)-vm.u64(obj+0x10))//8
            active['built_sources'].append(owner_snapshot(vm,obj,count))
    vm.uc.hook_add(UC_HOOK_CODE,observe)
    sources=[]
    for index,roi in enumerate(rois):
        sw,sh=12,12;mw,mh=roi[2]-roi[0]+1,roi[3]-roi[1]+1
        pixels=[(37*x+59*y+41*c+13+index*17)%255+1 for y in range(sh) for x in range(sw) for c in range(3)]
        values=[int((x+index)%3!=0) for y in range(mh) for x in range(mw)]
        image,raw=rgb_plane(vm,sw,sh,pixels);mask,mraw=masks(vm,mw,mh,values)
        rp=vm.alloc(16);vm.uc.mem_write(rp,struct.pack('<4i',*roi));current.update(roi=roi,mask_width=mw)
        before=len(calls);vm.call(0x320058,parent,image['wrap'],index,context,rp,mask['wrap'])
        assert len(calls)-before==3
        assert bytes(vm.uc.mem_read(image['data'],len(raw)))==raw and bytes(vm.uc.mem_read(mask['data'],len(mraw)))==mraw
        sources.append(dict(roi=roi,source_size=[sw,sh],source_pixels=pixels,source_padding=5,mask_padding=3,mask=values,calls=calls[before:],canvas=owners(),occupancy=snapshot(vm,base,levels)))
    vm.call(0x322208,parent)
    for c in range(3):
        ps=vm.owner_planes(parent+0x50+c*0x88,levels-(c!=0));vm.call(0x32278c,ps[-1]['wrap']);vm.call(0x32b348,parent+0x50+c*0x88,1)
    crop=[0,0,width-1,height-1];vm.uc.mem_write(parent+0x3c,struct.pack('<4i',*crop));target=vm.alloc(0x40);vm.call(0x329064,parent,target);rgb=vm.active(vm.plane(target),3)
    return dict(name=name,canvas_size=size,canvas_origin=[0,0],levels=levels,contrast_levels=contrast,crop=crop,mode=mode,sources=sources,rgb=list(rgb),rgb_hash=fnv(rgb))

if __name__=='__main__':
    cases=[case(name,[roi]) for name,roi in [
        ('interior',[2,2,13,13]),('left_crossing',[-2,2,9,13]),('left_edge',[0,2,11,13]),
        ('top_crossing',[2,-2,13,9]),('bottom_crossing',[2,6,13,17]),('corner_crossing',[-2,-2,9,9]),
        ('three_columns',[0,2,2,13]),('three_rows',[2,0,13,2]),('three_square',[0,0,2,2]),
    ]]
    cases += [case('two_sources',[[-2,2,9,13],[2,0,13,2]],mode='mixed'),case('invalid_map',[[-2,2,9,13]],mode='invalid')]
    data=dict(elf_sha256=SHA,entry='0x320058',threads=1,scope='Actual unsplit driver and all serial worker calls; controlled camera callbacks; zero-origin even canvas, no-wrap finish, N4 C2. Split-driver planning remains separately measured.',cases=cases)
    Path(__file__).with_name('native-blend-worker-fixtures.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(dict(cases=len(cases),sources=sum(len(c['sources']) for c in cases),worker_calls=sum(len(s['calls']) for c in cases for s in c['sources']),hashes=[c['rgb_hash'] for c in cases])))
