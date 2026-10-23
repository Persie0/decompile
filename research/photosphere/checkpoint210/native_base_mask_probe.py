#!/usr/bin/env python3
"""Map original 0x32a4fc mask-pyramid preparation from a supplied unit mask.

Original image arithmetic executes unchanged for the matching host grid port.
"""
from pathlib import Path
import json,struct
from native_occupancy_probe import VM,SHA,owner

def run(w,h,levels,origin,pattern):
    vm=VM();source=owner(vm,w,h,levels,origin)
    stride=w+3;raw=bytearray([0xe1]*(stride*h))
    for y in range(h):
        for x in range(w):
            raw[y*stride+x]=int(x<w//2) if pattern=='halves' else [0,1,2,100,255][x%5] if pattern=='nonbinary' else (x+y)%2 if pattern=='checker' else int((x<w//2) != (y<h//2))
    mask=vm.byte_plane(w,h,raw,stride)
    vector=vm.alloc(24);pointers=vm.alloc(levels*8)
    vm.uc.mem_write(vector,struct.pack('<QQQ',pointers,pointers,pointers+levels*8))
    vm.call(0x32a4fc,source,mask['wrap'],vector)
    begin,end,capacity=struct.unpack('<QQQ',vm.uc.mem_read(vector,24))
    output=[]
    for ptr in range(begin,end,8):
        p=vm.plane(vm.u64(ptr));output.append({'width':p['width'],'height':p['height'],'rows':[list(vm.uc.mem_read(p['data']+yy*p['stride'],p['width'])) for yy in range(p['height'])]})
    assert bytes(vm.uc.mem_read(mask['data'],len(raw)))==bytes(raw)
    return dict(width=w,height=h,levels=levels,origin=origin,pattern=pattern,input=[list(raw[y*stride:y*stride+w]) for y in range(h)],masks=output)

if __name__=='__main__':
    cases=[run(*c) for c in [(9,7,4,(0,0),'halves'),(17,13,4,(2,-6),'checker'),(17,13,4,(2,-6),'regions'),(9,7,4,(-2,6),'regions'),(9,7,4,(0,0),'nonbinary')]]
    Path(__file__).with_name('native-base-mask-fixtures.json').write_text(json.dumps({'elf_sha256':SHA,'entry':'0x32a4fc','cases':cases},indent=2)+'\n')
    print(json.dumps({'cases':len(cases),'shapes':[[[p['width'],p['height']] for p in c['masks']] for c in cases]}))
