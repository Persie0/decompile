#!/usr/bin/env python3
"""Run the actual OUTPUT camera factory and its camera vtable projections in Unicorn."""
from __future__ import annotations
from pathlib import Path
import importlib.util, json, math, struct, sys

HERE=Path(__file__).resolve()
ROOT=HERE.parents[4]
# In the archived decompile repo, helpers live under ROOT/research. The sibling
# decompile189 fallback is only for this combined local workspace.
HELPER_ROOT=ROOT if (ROOT/'research/photosphere/checkpoint213/runtime.py').exists() else ROOT.parent/'decompile189'
sys.path.insert(0,str(HELPER_ROOT/'research/photosphere/checkpoint213'))
from runtime import VM,SHA,REGS
from unicorn.arm64_const import UC_ARM64_REG_S0,UC_ARM64_REG_S1,UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_PC,UC_ARM64_REG_X30

FACTORY=0x1189d8
FACTORY_SELECTORS={0:'equirectangular',1:'equirectangular',2:'rotated_vertical_equirectangular',3:'linear_perspective',4:'fisheye',5:'equirectangular'}

def floats(vm, p, n): return list(struct.unpack('<'+'f'*n,vm.uc.mem_read(p,n*4)))
def put_floats(vm, p, values): vm.uc.mem_write(p,struct.pack('<'+'f'*len(values),*values))
def f32(value): return struct.unpack('<f',struct.pack('<f',value))[0]
def install_math(vm):
    def f(v,reg=UC_ARM64_REG_S0): return struct.unpack('<f',struct.pack('<I',v.uc.reg_read(reg)&0xffffffff))[0]
    def out(v,value): v.uc.reg_write(UC_ARM64_REG_S0,struct.unpack('<I',struct.pack('<f',f32(value)))[0]); v.uc.reg_write(UC_ARM64_REG_PC,v.uc.reg_read(UC_ARM64_REG_X30))
    def sincos(v):
        x=f(v); v.uc.mem_write(v.uc.reg_read(UC_ARM64_REG_X0),struct.pack('<f',f32(math.sin(x))))
        v.uc.mem_write(v.uc.reg_read(UC_ARM64_REG_X1),struct.pack('<f',f32(math.cos(x))))
        v.uc.reg_write(UC_ARM64_REG_PC,v.uc.reg_read(UC_ARM64_REG_X30))
    vm.overrides.update({0x3fbbc0:sincos,0x3fbbd0:lambda v:out(v,math.acos(f(v))),0x3fbbe0:lambda v:out(v,math.sin(f(v))),
        0x3fbc20:lambda v:out(v,math.asin(f(v))),
        0x3fbc30:lambda v:out(v,math.atan2(f(v,UC_ARM64_REG_S0),f(v,UC_ARM64_REG_S1))),
        0x3fbc50:lambda v:out(v,math.cos(f(v))),
        0x3fbc60:lambda v:out(v,math.hypot(f(v,UC_ARM64_REG_S0),f(v,UC_ARM64_REG_S1))),
        0x3fbc70:lambda v:out(v,math.atan(f(v))),
        0x3fbfe0:lambda v:out(v,math.tan(f(v)))})

def allcases():
    cases=[]
    for selector in range(6):
      for flag in (0,1):
        vm=VM(); install_math(vm); selp=vm.alloc(4); vm.uc.mem_write(selp,struct.pack('<I',selector))
        camera=vm.call(FACTORY,selp,flag)
        vptr=vm.u64(camera); projection_addr=vm.u64(vptr+0x80); unprojection_addr=vm.u64(vptr+0x88); setter=vm.u64(vptr+0x68)
        # Exercise the actual width setter reached by render mode 2.
        vm.call(setter,camera,512)
        if selector in (0,1,2,5): width,height=struct.unpack('<II',vm.uc.mem_read(camera+8,8))
        else: width,height=struct.unpack('<II',vm.uc.mem_read(camera+0x24,8))
        pixel=vm.alloc(8); ray=vm.alloc(12); pixel_back=vm.alloc(8)
        cx=(width-1)*0.5; cy=(height-1)*0.5
        probe_pixels=[[0.0,0.0],[cx,cy],[float(width-1),float(height-1)],[width*0.25,height*0.25]]
        samples=[]
        for xy in probe_pixels:
          put_floats(vm,pixel,xy)
          ok_unproj=vm.call(unprojection_addr,camera,pixel,ray)
          xyz=floats(vm,ray,3)
          ok_proj=vm.call(projection_addr,camera,ray,pixel_back)
          xy_back=floats(vm,pixel_back,2)
          samples.append({'pixel':xy,'unproject_ok':bool(ok_unproj),'ray':xyz,'project_ok':bool(ok_proj),'roundtrip_pixel':xy_back})
        ray_in=vm.alloc(12); projected=vm.alloc(8)
        projection_rays=[[0.0,0.0,-1.0],[0.5,0.3,-0.8],[-0.4,-0.6,-0.7],[0.0,1.0,0.0]]
        direct_ray_projection=[]
        for xyz in projection_rays:
          put_floats(vm,ray_in,xyz)
          ok=vm.call(projection_addr,camera,ray_in,projected)
          direct_ray_projection.append({'ray':xyz,'project_ok':bool(ok),'pixel':floats(vm,projected,2)})
        size_bytes=bytes(vm.uc.mem_read(camera,0x40))
        cases.append({'selector':selector,'flag':flag,'label':FACTORY_SELECTORS[selector],
                      'factory_camera':hex(camera),'vptr':hex(vptr),'vtable_address_point':hex(vptr),
                      'method_addresses':{'set_width_plus_68':hex(setter),'project_ray_to_pixel_plus_80':hex(unprojection_addr),
                                          'unproject_pixel_to_ray_plus_88':hex(projection_addr)},
                      'configured_dimensions':[width,height],'object_first_0x40_after_width_512':size_bytes.hex(),'samples':samples,'direct_ray_projection':direct_ray_projection})
    return {'elf_sha256':SHA,'factory':'0x1189d8','normal_mode2_output_camera_access':'camera virtual +0x88 for panorama pixel -> ray, +0x80 for ray -> panorama pixel',
            'native_scope':'Factory, constructors, vtables, setters, and camera projection methods execute from the hash-pinned ELF in Unicorn. Imported libm PLT calls are Python-host math stubs rounded to f32; this is not an Android/bionic libm oracle.', 'cases':cases}

if __name__=='__main__':
    result=allcases(); target=HERE.with_name('native-camera-oracle.json')
    target.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'ok':True,'output':str(target),'subtypes':{str(c['selector']):{'type':c['label'],'vptr':c['vptr']} for c in result['cases'] if c['flag']==0}},indent=2))
