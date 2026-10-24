#!/usr/bin/env python3
"""Execute ordered panorama wrapping and the native level-distance query."""
import json,struct
from pathlib import Path
from runtime import VM,SHA
from unicorn.arm64_const import *

def wrap_case(value,width):
    vm=VM();state=vm.alloc(0x20);camera=vm.alloc(8);rosette=vm.alloc(8);cvt=vm.alloc(0x90);rvt=vm.alloc(0xa0)
    vm.uc.mem_write(camera,struct.pack('<Q',cvt));vm.uc.mem_write(rosette,struct.pack('<Q',rvt))
    vm.uc.mem_write(state+8,struct.pack('<QQff',rosette,camera,width,180.0))
    unproject=vm.ns['RET']+0x200;project=unproject+4
    vm.uc.mem_write(cvt+0x88,struct.pack('<Q',unproject));vm.uc.mem_write(rvt+0x98,struct.pack('<Q',project))
    capture={}
    def first(v):
        raw=bytes(v.uc.mem_read(v.uc.reg_read(UC_ARM64_REG_X1),8));capture['wrapped_bits']=list(struct.unpack('<II',raw))
        v.uc.mem_write(v.uc.reg_read(UC_ARM64_REG_X2),bytes(12));v.ret(1)
    def second(v):
        capture['source_index']=v.uc.reg_read(UC_ARM64_REG_X2)
        v.uc.mem_write(v.uc.reg_read(UC_ARM64_REG_X3),struct.pack('<ff',12.0,34.0));v.ret(1)
    vm.overrides[unproject]=first;vm.overrides[project]=second
    source=vm.alloc(8);output=vm.alloc(8);vm.uc.mem_write(source,struct.pack('<ff',value,42.25))
    returned=vm.call(0x33f544,state,17,source,output)
    return dict(x=value,width=width,returned=returned,**capture)

def distance(levels):
    vm=VM();vm.uc.mem_write(vm.parent+0xc,struct.pack('<I',levels))
    return dict(levels=levels,distance=vm.call(0x320dec,vm.parent))

if __name__=='__main__':
    cases=[wrap_case(x,360.0) for x in [-5,365,-.5,719.5,359,360,-360,-361,720,1000004,-1000004]]
    data=dict(elf_sha256=SHA,scope='Original mapper wrapper; controlled output-camera/rosette virtual callbacks. Distance executes directly; output-width caller is not established.',wrap=cases,distance=[distance(i) for i in range(13)])
    Path(__file__).with_name('native-mapper-fixtures.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(dict(wrap=len(cases),distance=len(data['distance']))))
