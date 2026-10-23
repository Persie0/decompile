#!/usr/bin/env python3
"""Original 0x323bc4 aggregation with valid bounded preallocated hash tables.

Native lookup, insertion, record allocation and integer arithmetic execute
from the hash-pinned ELF. Table capacity is supplied, so growth is not tested.
"""
from pathlib import Path
import json,struct,sys
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'research/photosphere/checkpoint209'))
from native_canvas_output_fixtures import VM,SHA,fnv
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_PC,UC_ARM64_REG_X30,UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_SP,UC_ARM64_REG_X19

def owner(vm,w,h,levels,origin):
    obj=vm.alloc(0x88)
    for off,stride in ((0x10,8),(0x28,8),(0x40,8),(0x58,8),(0x70,24)):
        p=vm.alloc(stride*levels);vm.uc.mem_write(obj+off,struct.pack('<QQQ',p,p,p+stride*levels))
    op=vm.alloc(8);vm.uc.mem_write(op,struct.pack('<ii',*origin))
    vm.call(0x32cd58,obj,w,h,op,levels)
    return obj

def tables(vm,levels,capacity=127):
    base=vm.alloc(levels*40)
    for level in range(levels):
        ctrl=vm.alloc(capacity+16);slots=vm.alloc((capacity+1)*8)
        vm.uc.mem_write(ctrl,bytes([0x80])*capacity+b'\xff'+bytes([0x80])*15)
        vm.uc.mem_write(base+level*40,struct.pack('<QQQQQ',ctrl,slots,0,capacity,capacity-capacity//8))
    vm.uc.mem_write(vm.parent+0x1e8,struct.pack('<QQQ',base,base+levels*40,base+levels*40))
    return base

def snapshot(vm,base,levels):
    result=[]
    for level in range(levels):
        ctrl,slots,size,capacity,growth=struct.unpack('<QQQQQ',vm.uc.mem_read(base+level*40,40))
        records=[]
        for i in range(capacity):
            if vm.uc.mem_read(ctrl+i,1)[0]<128:
                records.append(list(struct.unpack('<iii',vm.uc.mem_read(vm.u64(slots+i*8),12))))
        assert len(records)==size,(level,size,len(records))
        result.append(sorted(records))
    return result

def set_records(vm,source,records):
    vectors=vm.u64(source+0x70)
    for level,entries in enumerate(records):
        p=vm.alloc(max(1,len(entries))*12)
        for i,r in enumerate(entries):vm.uc.mem_write(p+i*12,struct.pack('<iii',*r))
        vm.uc.mem_write(vectors+level*24,struct.pack('<QQQ',p,p+len(entries)*12,p+max(1,len(entries))*12))

def aggregate_case(name,canvas,canvas_origin,source_size,source_origin,records,repeat=1,selector=0):
    levels=4;vm=VM();vm.init_canvas(*canvas,levels,2,canvas_origin)
    src=owner(vm,*source_size,levels-(selector!=0),source_origin)
    base=tables(vm,levels)
    set_records(vm,src,records)
    pointers=vm.owner_planes(src,len(records));before=[fnv(vm.active(p,1 if i==0 else 2)) for i,p in enumerate(pointers)]
    vectors=vm.u64(src+0x70)
    record_bytes=[bytes(vm.uc.mem_read(vm.u64(vectors+i*24),len(rs)*12)) if rs else b'' for i,rs in enumerate(records)]
    results=[];accepted=[];native_visits=[]
    def observe(uc,pc,size,user):
        if pc==0x323d78:
            sp=uc.reg_read(UC_ARM64_REG_SP)
            native_visits.append([vm.u64(sp+0x20),uc.reg_read(UC_ARM64_REG_X19)])
    vm.uc.hook_add(UC_HOOK_CODE,observe)
    for i in range(repeat):
        native_visits.clear()
        vm.call(0x323bc4,vm.parent,src,selector)
        results.append(snapshot(vm,base,levels))
        accepted.append(list(native_visits))
    assert before==[fnv(vm.active(p,1 if i==0 else 2)) for i,p in enumerate(pointers)]
    assert record_bytes==[bytes(vm.uc.mem_read(vm.u64(vectors+i*24),len(rs)*12)) if rs else b'' for i,rs in enumerate(records)]
    return dict(name=name,canvas=canvas,canvas_origin=canvas_origin,source=source_size,source_origin=source_origin,levels=levels,selector=selector,records=records,after_each=results,native_visits=accepted)

def rgb_sources(vm,w,h,levels,seed):
    stride=w*3+5;rgb=bytearray([0xe3]*(stride*h))
    for y in range(h):
        for x in range(w):
            rgb[y*stride+x*3:y*stride+x*3+3]=bytes(((37*x+59*y+13+seed*23)&255,(11*x+43*y+29+seed*41)&255,(71*x+17*y+53+seed*17)&255))
    inp=vm.byte_plane(w,h,rgb,stride)
    vm.uc.mem_write(vm.u64(inp['wrap']+8)+16,struct.pack('<I',3))
    wraps=[vm.alloc(0x20) for _ in range(3)]
    vm.call(0x3a7d28,inp['wrap'],*wraps)
    for i in (1,2):
        target=vm.byte_plane(w//2+1,h//2+1,bytes((w//2+1)*(h//2+1)),w//2+1)
        vm.call(0x11fb6c,wraps[i],target['wrap'])
        wraps[i]=target['wrap']
    owners=[]
    for channel,wrap in enumerate(wraps):
        obj=vm.alloc(0x88);count=levels-(channel!=0)
        for off,step in ((0x10,8),(0x28,8),(0x40,8),(0x58,8),(0x70,24)):
            ptr=vm.alloc(step*count);vm.uc.mem_write(obj+off,struct.pack('<QQQ',ptr,ptr,ptr+step*count))
        opts=vm.alloc(8);vm.call(0x3297ec,obj,wrap,0,count,opts)
        owners.append(obj)
    return owners

def masked_color_case(w,h,levels,contrast,sources,pattern):
    vm=VM();canvases=vm.init_canvas(w,h,levels,contrast);base=tables(vm,levels,511)
    def explain_check(v):
        def string(p):
            if p<0x1000:return hex(p)
            raw=bytes(v.uc.mem_read(p,200));return raw.split(b'\0')[0].decode(errors='replace')
        raise RuntimeError('native check: '+str(dict(lr=hex(v.uc.reg_read(UC_ARM64_REG_X30)),file=string(v.uc.reg_read(UC_ARM64_REG_X1)),line=v.uc.reg_read(UC_ARM64_REG_X2),message=string(v.uc.reg_read(UC_ARM64_REG_X3)),length=v.uc.reg_read(UC_ARM64_REG_X4))))
    vm.overrides[0x3b7378]=explain_check;vm.overrides[0x3b7370]=explain_check
    vm.overrides[0x3b69a4]=explain_check
    # A single contrast level emits a diagnostic before continuing unchanged.
    # Skip only that logger/errno block; do not replace accumulation arithmetic.
    vm.overrides[0x325150]=lambda v:v.uc.reg_write(UC_ARM64_REG_PC,0x325188)
    snapshots=[]
    for source_index in range(sources):
        owners=rgb_sources(vm,w,h,levels,source_index)
        masks=vm.alloc(24);ptrs=vm.alloc(levels*8);mask_planes=[]
        for lev,p in enumerate(vm.owner_planes(owners[0],levels)):
            mw,mh=p['width'],p['height'];stride=mw+3;raw=bytearray([0xe9]*(stride*mh))
            for y in range(mh):
                for x in range(mw):
                    raw[y*stride+x]=int((x+source_index)%2==0) if pattern.endswith('stripes') else int(x<mw//2) if source_index==0 else int(x>=mw//2)
            mask=vm.byte_plane(mw,mh,raw,stride);mask_planes.append(mask)
            vm.uc.mem_write(ptrs+lev*8,struct.pack('<Q',mask['wrap']))
        unit=mask_planes[0];unit_before=bytes(vm.uc.mem_read(unit['data'],unit['stride']*unit['height']))
        if pattern.startswith('unit_'):
            vm.uc.mem_write(masks,struct.pack('<QQQ',ptrs,ptrs,ptrs+levels*8))
            vm.call(0x32a4fc,owners[0],unit['wrap'],masks)
            ptrs=vm.u64(masks)
            mask_planes=[vm.plane(vm.u64(ptrs+i*8)) for i in range(levels)]
        else:vm.uc.mem_write(masks,struct.pack('<QQQ',ptrs,ptrs+levels*8,ptrs+levels*8))
        before_masks=[bytes(vm.uc.mem_read(p['data'],p['stride']*p['height'])) for p in mask_planes]
        vm.call(0x32a6a4,owners[0],masks,contrast)
        vm.call(0x323bc4,vm.parent,owners[0],0)
        vm.call(0x323f2c,vm.parent,owners[0],0,masks)
        vm.uc.mem_write(masks,struct.pack('<QQQ',ptrs+8,ptrs+levels*8,ptrs+levels*8))
        for channel in (1,2):
            vm.call(0x32a6a4,owners[channel],masks,contrast)
            vm.call(0x323f2c,vm.parent,owners[channel],channel,masks)
        assert before_masks==[bytes(vm.uc.mem_read(p['data'],p['stride']*p['height'])) for p in mask_planes]
        assert bytes(vm.uc.mem_read(unit['data'],len(unit_before)))==unit_before
        snapshots.append(snapshot(vm,base,levels))
    before_prepare=[[fnv(vm.active(p,1 if i==0 else 2)) for i,p in enumerate(ps)] for ps in canvases]
    vm.call(0x322208,vm.parent)
    for channel,ps in enumerate(canvases):
        vm.call(0x32278c,ps[-1]['wrap']);vm.call(0x32b348,vm.parent+0x50+channel*0x88,1)
    target=vm.alloc(0x20);vm.call(0x329064,vm.parent,target)
    return dict(width=w,height=h,levels=levels,contrast_levels=contrast,sources=sources,mask_pattern=pattern,occupancy_after_each=snapshots,canvas_before_prepare=before_prepare,rgb_hash=fnv(vm.active(vm.plane(target),3)))

def main():
    cases=[aggregate_case('zero-origin-duplicates',(33,25),(0,0),(17,13),(0,0),[
        [[0,0,1],[0,0,2],[3,4,8]],[[0,0,3],[2,3,7]],[[1,1,4]],[[0,0,8]]],2),
        aggregate_case('signed-phase-origins',(33,25),(-8,-8),(17,13),(2,-6),[
        [[0,0,3],[1,1,4]],[[0,0,7],[1,1,2]],[[0,0,3]],[[0,0,5]]],2),
        aggregate_case('outside-stops-later-records-and-levels',(33,25),(0,0),(17,13),(0,0),[
        [[1,1,2],[33,0,4],[2,2,7]],[[0,0,8]],[[0,0,3]],[]]),
        aggregate_case('exclusive-upper-edge',(33,25),(0,0),(17,13),(0,0),[
        [[32,24,3],[0,25,8],[0,0,7]],[[0,0,5]],[],[]]),
        aggregate_case('lower-edge-stop',(33,25),(-8,-8),(17,13),(-8,-8),[
        [[0,0,2],[-1,0,3],[2,2,7]],[[0,0,8]],[],[]]),
        aggregate_case('signed-occupancy-wrap',(33,25),(0,0),(17,13),(0,0),[
        [[1,1,2147483647],[1,1,3],[2,2,-3],[2,2,3]],[],[],[]]),
        aggregate_case('later-level-stop',(33,25),(0,0),(17,13),(0,0),[
        [[1,1,2]],[[1,1,3],[17,0,7],[2,2,4]],[[0,0,8]],[]]),
        aggregate_case('chroma-selector-local-table-index',(33,25),(0,0),(17,13),(0,0),[
        [[1,1,2]],[[1,1,3]],[[1,1,4]]],selector=1)]
    joined=[masked_color_case(*case) for case in [(9,7,4,2,1,'halves'),(9,7,4,1,2,'halves'),(17,13,4,2,2,'stripes'),(9,7,4,2,2,'unit_halves'),(17,13,4,2,2,'unit_stripes')]]
    result={'elf_sha256':SHA,'entry':'0x323bc4','capacity':127,'cases':cases,'masked_color':joined}
    Path(__file__).with_name('native-occupancy-fixtures.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'cases':len(cases),'masked_color':len(joined),'first':cases[0]['after_each']}))

if __name__=='__main__':main()
