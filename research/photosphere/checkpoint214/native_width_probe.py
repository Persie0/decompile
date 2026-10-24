#!/usr/bin/env python3
"""Execute native output-width caller; camera/coverage accessors and render sink controlled."""
import sys,json,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'checkpoint213'))
from runtime import VM,SHA
from unicorn.arm64_const import *
def case(width,levels,wrap,full):
    vm=VM();state=vm.parent;mapper=vm.alloc(8);mv=vm.alloc(0x68);camera=vm.alloc(8);cv=vm.alloc(0x78);blender=vm.alloc(0x20)
    vm.uc.mem_write(mapper,struct.pack('<Q',mv));vm.uc.mem_write(camera,struct.pack('<Q',cv))
    vm.uc.mem_write(state+0x10,struct.pack('<QQ',blender,mapper));vm.uc.mem_write(blender+0xc,struct.pack('<I',levels))
    bv=vm.alloc(0x40);vm.uc.mem_write(blender,struct.pack('<Q',bv));vm.uc.mem_write(bv+0x38,struct.pack('<Q',0x320dec))
    for obj,vt,slot,value in [(mapper,mv,0x50,0),(mapper,mv,0x60,camera),(camera,cv,0x18,2400),(camera,cv,0x20,1200),(camera,cv,0x48,int(wrap))]:
        stub=vm.ns['RET']+0x200+(vt&0xfff)+slot;vm.uc.mem_write(vt+slot,struct.pack('<Q',stub));vm.overrides[stub]=lambda v,value=value:v.ret(value)
    vm.overrides[0x340314]=lambda v:v.ret(int(full))
    vm.overrides[0x3b69a4]=lambda v:v.ret();vm.overrides[0xed9c8]=lambda v:v.ret();vm.overrides[0x3b6228]=lambda v:v.ret();vm.overrides[0x3b6b58]=lambda v:v.ret()
    setters=[];stub=vm.ns['RET']+0x900;vm.uc.mem_write(mv+0x30,struct.pack('<Q',stub))
    def setter(v):setters.append([v.uc.reg_read(UC_ARM64_REG_X1),v.uc.reg_read(UC_ARM64_REG_X2)]);v.ret()
    vm.overrides[stub]=setter
    cfg=vm.alloc(0x30);vm.uc.mem_write(cfg,struct.pack('<I',width));vm.uc.mem_write(cfg+0xc,struct.pack('<I',1))
    out=vm.alloc(8);options=vm.alloc(0x30);sink={}
    def render(v):
        sink['dimensions']=list(struct.unpack('<ii',v.uc.mem_read(v.uc.reg_read(UC_ARM64_REG_X1),8)))
        sink['roi']=list(struct.unpack('<iiii',v.uc.mem_read(v.uc.reg_read(UC_ARM64_REG_X2),16)));v.ret(1)
    vm.overrides[0x31e8ac]=render
    returned=vm.call(0x31d3dc,state,cfg,0x74100000,out,options)
    return dict(requested_width=width,levels=levels,wrap=wrap,full_width_coverage=full,returned=returned,setters=setters,**sink)
if __name__=='__main__':
    cases=[case(*c) for c in [(11900,10,True,True),(2560,10,True,True),(2700,10,True,True),(11900,10,True,False),(11900,10,False,True),(530,5,True,True),(600,3,True,True),(600,1,True,True)]]
    Path(__file__).with_name('native-width-fixtures.json').write_text(json.dumps(dict(elf_sha256=SHA,entry='0x31d3dc',scope='Actual complete width caller and BlendDistance; controlled geometry/full-width predicate and render sink. Nonfatal log services are skipped.',cases=cases),indent=2)+'\n')
    print(json.dumps({'cases':len(cases),'results':[c['dimensions'] for c in cases]}))
