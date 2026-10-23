#!/usr/bin/env python3
"""Original dense ingestion -> provider +0x28 -> binary unit-mask fixtures."""
from pathlib import Path
import json,struct,sys
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'research/photosphere/checkpoint211'))
from native_worker_probe import VM,owner_snapshot
from native_patch_probe import SHA,masks,read_rect
sys.path.insert(0,str(ROOT/'research/photosphere/checkpoint210'))
from native_occupancy_probe import tables,snapshot
from native_canvas_output_fixtures import fnv
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import *

def run(name,w,h,origin,values,padding,provider_kind):
    vm=VM();mask,raw=masks(vm,w,h,values,padding=5)
    rle=vm.call(0x39c5d8);vm.call(0x39ca90,rle,mask['wrap'])
    count=3;index=1;ptrs=vm.alloc(count*8);rects=vm.alloc(count*16)
    vm.uc.mem_write(ptrs+index*8,struct.pack('<Q',rle))
    rect=[origin[0],origin[1],origin[0]+w-1,origin[1]+h-1]
    vm.uc.mem_write(rects+index*16,struct.pack('<iiii',*rect))
    provider=vm.alloc(0xc0);outputs=vm.alloc(0x40);outrect=vm.alloc(16)
    def vector(off,base,stride):vm.uc.mem_write(provider+off,struct.pack('<QQQ',base,base+count*stride,base+count*stride))
    if provider_kind=='global':
        vm.uc.mem_write(provider,struct.pack('<Q',0x40d5f8));vector(0x18,rects,16);vector(0x88,ptrs,8);vector(0x58,ptrs,8)
        vm.uc.mem_write(provider+0x4c,bytes([padding is not None]));vm.uc.mem_write(provider+0x50,struct.pack('<i',padding or 0));entry=0x33262c
    else:
        vm.uc.mem_write(provider,struct.pack('<Q',0x40d760));vector(0x30,rects,16);vector(0x60,ptrs,8)
        vm.uc.mem_write(provider+0x80,bytes([padding is not None]));vm.uc.mem_write(provider+8,struct.pack('<i',padding or 0));entry=0x334f20
    calls=[]
    def observe(uc,pc,size,user):
        if pc==0x39ce64:calls.append({'entry':hex(pc),'fill_byte':uc.reg_read(UC_ARM64_REG_X2)&255})
    vm.uc.hook_add(UC_HOOK_CODE,observe)
    vm.call(entry,provider,index,outputs,outrect)
    p=vm.plane(outputs)
    assert bytes(vm.uc.mem_read(mask['data'],len(raw)))==raw
    assert all(c['fill_byte']==1 for c in calls)
    rows_ptr=vm.u64(rle+8);runs=[]
    for y in range(h):
        begin,end,_=struct.unpack('<QQQ',vm.uc.mem_read(rows_ptr+y*24,24))
        runs.append([list(struct.unpack('<ii',vm.uc.mem_read(i,8))) for i in range(begin,end,8)])
    unit=list(vm.active(p));unit_rect=read_rect(vm,outrect)
    worker=None
    if name=='unwindowed_nonbinary' or (name=='windowed_sparse' and padding in (0,2)):
        levels=3;contrast=1;canvas_origin=(-16,-16);canvas_size=(64,64)
        canvases=vm.init_canvas(*canvas_size,levels,contrast,canvas_origin);base=tables(vm,levels,511)
        rgb=[(x*37+y*59+c*41+13)%255+1 for y in range(p['height']) for x in range(p['width']) for c in range(3)]
        def mapper(v):
            target=v.plane(v.uc.reg_read(UC_ARM64_REG_X7))
            assert (target['width'],target['height'])==(p['width'],p['height'])
            for y in range(p['height']):v.uc.mem_write(target['data']+y*target['stride'],bytes(rgb[y*p['width']*3:(y+1)*p['width']*3]))
            v.ret()
        vm.overrides[0x33ea50]=mapper
        vm.call(0x32114c,vm.parent,1,0x74100000,0x74000000,outrect,outputs)
        before=[owner_snapshot(vm,vm.parent+0x50+c*0x88,levels-(c!=0)) for c in range(3)]
        occupancy=snapshot(vm,base,levels)
        vm.call(0x322208,vm.parent)
        for c,ps in enumerate(canvases):
            vm.call(0x32278c,ps[-1]['wrap']);vm.call(0x32b348,vm.parent+0x50+c*0x88,1)
        target=vm.alloc(0x40);vm.call(0x329064,vm.parent,target)
        worker=dict(levels=levels,contrast_levels=contrast,canvas_origin=canvas_origin,canvas_size=canvas_size,rgb=rgb,canvas=before,occupancy=occupancy,rgb_hash=fnv(vm.active(vm.plane(target),3)))
        assert list(vm.active(p))==unit
        assert bytes(vm.uc.mem_read(mask['data'],len(raw)))==raw
    return dict(name=name,width=w,height=h,stride=mask['stride'],source=rect,input=list(raw),padding=padding,provider=provider_kind,runs=runs,fill_calls=calls,output_rect=unit_rect,output_width=p['width'],output_height=p['height'],output=unit,worker=worker)

if __name__=='__main__':
    cases=[]
    for provider in ('global','full'):
        cases.append(run('unwindowed_nonbinary',9,7,(-6,2),[0 if (x+y)%3==0 else (1,2,100,255)[x%4] for y in range(7) for x in range(9)],None,provider))
        for padding in (0,1,2,20):
            cases.append(run('windowed_sparse',17,13,(2,-6),[100 if 5<=x<=9 and 3<=y<=8 else 0 for y in range(13) for x in range(17)],padding,provider))
        cases.append(run('edge_and_holes',11,9,(-8,-8),[255 if (x in (0,10) or y in (0,8)) and (x+y)%3 else 0 for y in range(9) for x in range(11)],0,provider))
        cases.append(run('empty',7,5,(4,8),[0]*35,0,provider))
        cases.append(run('empty_unwindowed',7,5,(4,8),[0]*35,None,provider))
        cases.append(run('odd_world',9,7,(1,-3),[2 if 3<=x<=5 and 1<=y<=4 else 0 for y in range(7) for x in range(9)],1,provider))
        cases.append(run('single_pixel',1,1,(-2,6),[100],0,provider))
        cases.append(run('single_column',1,7,(0,0),[100 if y==3 else 0 for y in range(7)],0,provider))
    Path(__file__).with_name('native-unit-mask-fixtures.json').write_text(json.dumps({'elf_sha256':SHA,'entries':{'dense_ingestion':'0x39ca90','global_provider':'0x33262c','full_provider':'0x334f20'},'scope':'Valid in-memory indexed provider state; original dense ingestion/RLE crop/fill execute. No seam solver/camera initialization is claimed.','cases':cases},indent=2)+'\n')
    print(json.dumps({'cases':len(cases),'outputs':[[c['provider'],c['padding'],c['output_rect'],c['output_width'],c['output_height']] for c in cases]}))
