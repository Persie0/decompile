#!/usr/bin/env python3
"""Complete null-correction camera construction/clone/resize/pixel oracle.

The real initializer now executes, unlike checkpoint217. Only imported tanf
uses Python host libm rounded to binary32; all native camera instructions run.
This does not establish Android/Bionic tanf or calibrated device equality.
"""
from pathlib import Path
import json,struct,math,sys
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'research/photosphere/checkpoint211'))
from native_worker_probe import VM,SHA,REGS
from unicorn.arm64_const import UC_ARM64_REG_S0

def bits(v):return struct.unpack('<I',struct.pack('<f',v))[0]
def value(v):return struct.unpack('<f',struct.pack('<I',v))[0]

def case(name,degrees,size,operations):
    vm=VM();calls=[];stub=vm.ns['RET']+0x480
    vm.uc.mem_write(0x415188,struct.pack('<Q',stub))
    def tangent(v):
        arg=v.uc.reg_read(UC_ARM64_REG_S0);result=bits(math.tan(value(arg)))
        calls.append([arg,result]);v.uc.reg_write(UC_ARM64_REG_S0,result);v.ret()
    vm.overrides[stub]=tangent
    obj=vm.alloc(0x38);vm.uc.reg_write(UC_ARM64_REG_S0,bits(degrees));vm.call(0x331344,obj,*size)
    rays=[[0.,0.,-1.],[.25,-.125,-1.],[-.125,.25,-1.],[.1,.05,-2.],[3.,2.,-1.],[0.,0.,1.]]
    pixels=[[0.,0.],[1.,1.],[.25,.75],[-2.,3.]]
    def snapshot():
        words=list(struct.unpack('<9I',vm.uc.mem_read(obj+8,36)))
        assert vm.u64(obj)==0x40d540 and vm.u64(obj+0x30)==0
        projections=[];unprojections=[]
        for ray in rays:
            p=vm.alloc(12);out=vm.alloc(8);vm.uc.mem_write(p,struct.pack('<3f',*ray));vm.uc.mem_write(out,bytes([0xe3])*8)
            valid=bool(vm.call(0x331b54,obj,p,out)&1)
            projections.append(dict(input_bits=[bits(v) for v in ray],valid=valid,output_bits=list(struct.unpack('<2I',vm.uc.mem_read(out,8))) if valid else None))
        for pixel in pixels:
            p=vm.alloc(8);out=vm.alloc(12);vm.uc.mem_write(p,struct.pack('<2f',*pixel));assert vm.call(0x331c38,obj,p,out)&1
            unprojections.append(dict(input_bits=[bits(v) for v in pixel],output_bits=list(struct.unpack('<3I',vm.uc.mem_read(out,12)))))
        return dict(words=words,projections=projections,unprojections=unprojections)
    states=[dict(operation='new',args=[bits(degrees),*size],**snapshot())]
    for operation,args in operations:
        if operation=='clone':
            before=bytes(vm.uc.mem_read(obj,0x38));new=vm.call(0x3315f8,obj)
            assert bytes(vm.uc.mem_read(obj,0x38))==before and new!=obj;obj=new
        elif operation=='resize':vm.call(0x3317bc,obj,*args)
        elif operation=='width':vm.call(0x331690,obj,args[0])
        elif operation=='tamper':
            # Arbitrary calibrated intrinsics deliberately disagree with the
            # stored FOV; native clone must reconstruct rather than copy them.
            for offset,v in zip([0xc,0x10,0x14,0x18,0x1c,0x20],args):vm.uc.mem_write(obj+offset,struct.pack('<f',v))
        else:raise ValueError(operation)
        states.append(dict(operation=operation,args=[bits(v) for v in args] if operation=='tamper' else args,**snapshot()))
    return dict(name=name,states=states,tanf_calls=calls)

if __name__=='__main__':
    clone=('clone',[])
    cases=[
        case('fresh62',62,(1600,1200),[clone,clone,('resize',[320,240])]),
        case('portrait62',62,(1600,1200),[clone,clone,('resize',[3000,4000]),clone]),
        case('small_fov',19.2,(640,480),[clone,clone,('resize',[127,95])]),
        case('wide',120.3,(1920,1080),[clone,clone,('resize',[321,197])]),
        case('identity_width',75,(640,480),[('tamper',[123.,456.,1./123.,1./456.,1e-8,-1e-8]),('width',[640]),clone]),
        case('height_only',62,(1600,1200),[('resize',[1600,800]),clone]),
        case('odd_dimensions',91,(17,13),[clone,clone,clone,('width',[19])]),
        case('small_image',90,(4,4),[clone,clone,('width',[8]),('resize',[25,9])]),
        case('modified_intrinsics',62,(1600,1200),[('tamper',[100.,200.,.01,.005,-5.,7.]),clone,clone]),
        case('zero_height_from_width',62,(1600,1),[('width',[1]),clone]),
        case('large_integer_dimensions',62,(16777217,16777219),[clone]),
    ]
    data=dict(elf_sha256=SHA,scope='Actual 0x331344/0x331118/0x331954 construction, 0x3315f8 clones, native resizes and no-correction pixel methods. Imported tanf is host math.tan rounded to float; no Android libm/device equality claim.',word_fields=['stored_fov_radians','fx','fy','inv_fx','inv_fy','cx','cy','width','height'],cases=cases)
    Path(__file__).with_name('native-linear-clone-fixtures.json').write_text(json.dumps(data,indent=2)+'\n')
    states=[s for c in cases for s in c['states']]
    print(json.dumps(dict(cases=len(cases),states=len(states),camera_word_comparisons=len(states)*9,projection_validity_checks=sum(len(s['projections']) for s in states),projected_scalars=sum(2 for s in states for p in s['projections'] if p['valid']),unprojected_scalars=len(states)*12,tanf_calls=sum(len(c['tanf_calls']) for c in cases))))
