#!/usr/bin/env python3
"""Run original YUV multiband Blend 0x320058 to the worker boundary.

The original method, rectangle/view setup, and crop/wrap selection execute.
Only the source mapper context callbacks and 0x32114c worker are controlled.
The worker hook captures all call rectangles and active unit-mask bytes.
"""
from __future__ import annotations
import hashlib,importlib.util,json,struct,sys
from pathlib import Path
from unicorn.arm64_const import *
HERE=Path(__file__).resolve(); ROOT=HERE.parents[4]
def resolve_input(relative):
 candidates=(ROOT/relative,ROOT.parent/'decompile189'/relative)
 return next((p for p in candidates if p.is_file()),candidates[0])
ELF=resolve_input(Path('research/native/liblightcycle.so'))
SHA='878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1'
RUNTIME=resolve_input(Path('research/photosphere/checkpoint213/runtime.py'))
spec=importlib.util.spec_from_file_location('runtime213',RUNTIME); runtime=importlib.util.module_from_spec(spec); spec.loader.exec_module(runtime)
RET_CANVAS=0x100; RET_CONTEXT=0x104; RET_WRAP=0x108
CASES=[
 ('interior', (2,2,13,13)),
 ('left_crossing',(-2,2,9,13)),
 ('left_edge_touch',(0,2,11,13)),
 ('top_edge_touch',(2,0,13,11)),
 ('top_crossing',(2,-2,13,9)),
 ('bottom_crossing',(2,6,13,17)),
 ('corner_crossing',(-2,-2,9,9)),
]

def fnv(raw):
 h=0xcbf29ce484222325
 for b in raw:h=((h^b)*0x100000001b3)&((1<<64)-1)
 return f'{h:016x}'

def run(wrap,case_name,roi):
 width=height=16
 vm=runtime.VM()
 # This is the original YUVMonolithicMultibandBlender constructor followed by
 # its real Init entry with a fixed 16x16 initialized canvas.
 blender=vm.call(0x31f140,10,4,int(wrap),0)
 canvas=vm.alloc(16); vm.uc.mem_write(canvas,struct.pack('<4i',0,0,width-1,height-1))
 vm.call(0x31fcf0,blender,canvas)
 left,top,right,bottom=roi; sw=right-left+1; sh=bottom-top+1
 rgb_active=bytes((37*i+13)&255 for i in range(sw*sh*3))
 rgb,rgb_raw=vm.rgb(sw,sh,rgb_active,5)
 mask_active=bytes(1 if (7*i+3)%5 else 0 for i in range(sw*sh))
 mask_stride=sw+3; mask_raw=bytearray([0xa5]*(mask_stride*sh))
 for y in range(sh): mask_raw[y*mask_stride:y*mask_stride+sw]=mask_active[y*sw:(y+1)*sw]
 mask=vm.byte_plane(sw,sh,mask_raw,mask_stride)
 rectp=vm.alloc(16); vm.uc.mem_write(rectp,struct.pack('<4i',*roi))
 # The fake context only answers the real calls for canvas size and wrap mode.
 context=vm.alloc(0x100); vtable=vm.alloc(0x100); wrap_object=vm.alloc(0x40); wrap_vtable=vm.alloc(0x100)
 vm.uc.mem_write(context,struct.pack('<Q',vtable))
 vm.uc.mem_write(vtable+0x28,struct.pack('<Q',vm.ns['RET']+RET_CANVAS))
 vm.uc.mem_write(vtable+0x60,struct.pack('<Q',vm.ns['RET']+RET_CONTEXT))
 vm.uc.mem_write(wrap_object,struct.pack('<Q',wrap_vtable))
 vm.uc.mem_write(wrap_vtable+0x48,struct.pack('<Q',vm.ns['RET']+RET_WRAP))
 vm.overrides[vm.ns['RET']+RET_CANVAS]=lambda v:v.ret((height<<32)|width)
 vm.overrides[vm.ns['RET']+RET_CONTEXT]=lambda v:v.ret(wrap_object)
 vm.overrides[vm.ns['RET']+RET_WRAP]=lambda v:v.ret(int(wrap))
 calls=[]
 regs=(UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_X5,UC_ARM64_REG_X6)
 def worker(v):
  args=[v.uc.reg_read(r) for r in regs]
  worker_rect=list(struct.unpack('<4i',v.uc.mem_read(args[4],16)))
  rgb_view=v.plane(args[2]); mask_view=v.plane(args[5])
  rgb_bytes=v.active(rgb_view,3); mask_bytes=v.active(mask_view,1)
  calls.append({'rect':worker_rect,'source_rgb_view':{'size':[rgb_view['width'],rgb_view['height']],'stride':rgb_view['stride'],'fnv1a64':fnv(rgb_bytes)},'unit_mask_view':{'size':[mask_view['width'],mask_view['height']],'stride':mask_view['stride'],'active_hex':mask_bytes.hex(),'fnv1a64':fnv(mask_bytes)}})
  v.ret(1)
 vm.overrides[0x32114c]=worker
 def full(plane):
  p=vm.plane(plane['wrap']);return bytes(vm.uc.mem_read(p['data'],p['stride']*p['height']))
 before={'rgb_all_rows_hex':full(rgb),'mask_all_rows_hex':full(mask)}
 result=vm.call(0x320058,blender,rgb['wrap'],0,context,rectp,mask['wrap'])
 after={'rgb_all_rows_hex':full(rgb),'mask_all_rows_hex':full(mask)}
 expected=[list(roi),[roi[0]-width,roi[1],roi[2]-width,roi[3]],[roi[0]+width,roi[1],roi[2]+width,roi[3]]]
 assert [c['rect'] for c in calls]==expected,(wrap,case_name,[c['rect'] for c in calls],expected)
 assert len(calls)==3,(wrap,case_name,len(calls))
 assert before==after, (wrap,case_name,'original source buffer mutation')
 assert all(c['unit_mask_view']['active_hex']==mask_active.hex() for c in calls), (wrap,case_name,'worker mask changed')
 return {'wrap':wrap,'name':case_name,'canvas':[width,height],'canvas_origin':[0,0],'roi':list(roi),'source_rgb':[sw,sh],'source_rgb_active_hex':rgb_active.hex(),'source_mask':[sw,sh],'source_mask_active_hex':mask_active.hex(),'constructor_wrap_arg':int(wrap),'init_canvas_rect':[0,0,width-1,height-1],'worker_calls':calls,'worker_output_hash':None,'original_source_buffers_unchanged':True,'source_buffer_fnv1a64':{'rgb_all_rows':fnv(before['rgb_all_rows_hex']),'mask_all_rows':fnv(before['mask_all_rows_hex'])},'result':result}

if __name__=='__main__':
 assert hashlib.sha256(ELF.read_bytes()).hexdigest()==SHA
 output={'elf_sha256':SHA,'target':'0x320058','worker':'0x32114c','scope':'Original 0x320058 and its region/worker-call schedule execute. Mapper dimension/wrap callbacks return controlled values; 0x32114c is intercepted after recording its x4 worker rectangle, x2 RGB view and x5 unit-mask view.','cases':[run(wrap,name,roi) for wrap in (False,True) for name,roi in CASES]}
 path=HERE.with_suffix('.json');path.write_text(json.dumps(output,indent=2)+'\n')
 print(json.dumps({'ok':True,'cases':len(output['cases']),'calls':sum(len(c['worker_calls']) for c in output['cases']),'output':str(path)},indent=2))
