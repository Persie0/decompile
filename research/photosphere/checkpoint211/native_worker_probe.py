#!/usr/bin/env python3
"""Execute original 0x32114c with a declared controlled RGB mapper.

Native clipping, RGB extension, conversion, chroma footprint/resize, builders,
mask pyramid, source masks, occupancy, accumulation and cleanup all execute.
Storage services and defined ELF data relocations are supplied by the harness.
"""
from pathlib import Path
import json,struct,sys
from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import *
from native_patch_probe import VM as BaseVM,ROOT,SHA,REGS,read_rect,masks
sys.path.insert(0,str(ROOT/'research/photosphere/checkpoint210'))
from native_occupancy_probe import tables,snapshot
from native_canvas_output_fixtures import fnv

class VM(BaseVM):
    def __init__(self):
        super().__init__()
        with (ROOT/'research/native/liblightcycle.so').open('rb') as f:
            e=ELFFile(f)
            for s in e.iter_sections():
                if s['sh_type']!='SHT_RELA':continue
                symbols=e.get_section(s['sh_link'])
                for r in s.iter_relocations():
                    if r['r_info_type'] not in (1025,1026):continue
                    symbol=symbols.get_symbol(r['r_info_sym'])
                    if symbol['st_shndx']!='SHN_UNDEF':
                        self.uc.mem_write(r['r_offset'],struct.pack('<Q',symbol['st_value']+r['r_addend']))
        # Disable the inherited storage constructor and replace only storage,
        # now retaining sample bit depth and float32 descriptor support.
        self.ns['IMAGE']=0x70000f00
        def image(v):
            w,h,ch,bits,target=[v.uc.reg_read(r) for r in REGS[:5]]
            bpp={8:1,32:4,0x80000010:2}[bits];stride=w*ch*bpp
            data=v.alloc(stride*h);desc=v.alloc(0x30)
            v.uc.mem_write(data,bytes([0xa7])*(stride*h))
            v.uc.mem_write(desc,v.ns['desc'](data,w,h,stride,bpp))
            v.uc.mem_write(desc+16,struct.pack('<I',ch));v.uc.mem_write(desc+24,struct.pack('<I',bits))
            v.uc.mem_write(target,struct.pack('<Q',desc));v.ret(1)
        self.overrides[0xf0b28]=image
        def memmove(v):
            dst,src,n=[v.uc.reg_read(r) for r in REGS[:3]]
            if n:v.uc.mem_write(dst,bytes(v.uc.mem_read(src,n)))
            v.ret(dst)
        self.overrides[0x3fbca0]=memmove
        def fatal(v):
            p=v.uc.reg_read(UC_ARM64_REG_X1)
            file=bytes(v.uc.mem_read(p,150)).split(b'\0')[0].decode(errors='replace') if p>0x1000 else hex(p)
            raise RuntimeError(str(dict(file=file,line=v.uc.reg_read(UC_ARM64_REG_X2),lr=hex(v.uc.reg_read(UC_ARM64_REG_X30)))))
        self.overrides[0x3b7378]=fatal;self.overrides[0x3b7370]=fatal
        self.overrides[0x325150]=lambda v:v.uc.reg_write(UC_ARM64_REG_PC,0x325188)

def owner_snapshot(vm,obj,levels):
    origins=vm.u64(obj+0x40);phases=vm.u64(obj+0x58)
    return [dict(width=p['width'],height=p['height'],origin=list(struct.unpack('<ii',vm.uc.mem_read(origins+i*8,8))),phase=list(struct.unpack('<ii',vm.uc.mem_read(phases+i*8,8))),hash=fnv(vm.active(p,1 if i==0 else 2))) for i,p in enumerate(vm.owner_planes(obj,levels))]

def worker_case(name,canvas_size,canvas_origin,rois,pattern,crop=None):
    levels=4;contrast=2;vm=VM();canvases=vm.init_canvas(*canvas_size,levels,contrast,canvas_origin);base=tables(vm,levels,511)
    captures=[];inputs=[];built=[];current={}
    def observe(uc,pc,size,user):
        if pc==0x3297ec:
            r=[uc.reg_read(reg) for reg in REGS[:5]];p=vm.plane(r[1])
            inputs.append(dict(width=p['width'],height=p['height'],origin=list(struct.unpack('<ii',uc.mem_read(r[4],8))),levels=r[3],pixels=list(vm.active(p))))
        elif pc==0x32a6a4:
            r=[uc.reg_read(reg) for reg in REGS[:2]];count=(vm.u64(r[0]+0x18)-vm.u64(r[0]+0x10))//8
            built.append(owner_snapshot(vm,r[0],count))
    vm.uc.hook_add(UC_HOOK_CODE,observe)
    for source_index,roi in enumerate(rois):
        rw=roi[2]-roi[0]+1;rh=roi[3]-roi[1]+1
        values=[int((x+source_index)%3!=0) if pattern=='stripes' else int(x<rw//2) if source_index==0 else int(x>=rw//2) for y in range(rh) for x in range(rw)]
        mask,raw=masks(vm,rw,rh,values);rp=vm.alloc(16);vm.uc.mem_write(rp,struct.pack('<iiii',*roi))
        def mapper(v):
            r=[v.uc.reg_read(reg) for reg in REGS];p=v.plane(r[7]);assert not any(v.active(p,3))
            pixels=[0 if (x+2*y+source_index)%5==0 else (x*37+y*59+c*41+13+source_index*17)%255+1 for y in range(p['height']) for x in range(p['width']) for c in range(3)]
            for y in range(p['height']):v.uc.mem_write(p['data']+y*p['stride'],bytes(pixels[y*p['width']*3:(y+1)*p['width']*3]))
            current.update(clipped=read_rect(v,r[3]),width=p['width'],height=p['height'],mapped_rgb=pixels)
            v.ret()
        vm.overrides[0x33ea50]=mapper
        vm.call(0x32114c,vm.parent,source_index,0x74100000,0x74000000,rp,mask['wrap'])
        assert bytes(vm.uc.mem_read(mask['data'],len(raw)))==raw
        captures.append(dict(roi=roi,mask=values,**current,occupancy=snapshot(vm,base,levels),canvas=[owner_snapshot(vm,vm.parent+0x50+c*0x88,levels-(c!=0)) for c in range(3)]))
    vm.call(0x322208,vm.parent)
    for c,ps in enumerate(canvases):
        vm.call(0x32278c,ps[-1]['wrap']);vm.call(0x32b348,vm.parent+0x50+c*0x88,1)
    crop=crop or [canvas_origin[0],canvas_origin[1],canvas_origin[0]+canvas_size[0]-1,canvas_origin[1]+canvas_size[1]-1]
    vm.uc.mem_write(vm.parent+0x3c,struct.pack('<iiii',*crop))
    target=vm.alloc(0x40);vm.call(0x329064,vm.parent,target)
    return dict(name=name,canvas_size=canvas_size,canvas_origin=canvas_origin,crop=crop,levels=levels,contrast_levels=contrast,pattern=pattern,sources=captures,builder_inputs=inputs,built_sources=built,rgb_hash=fnv(vm.active(vm.plane(target),3)))

if __name__=='__main__':
    cases=[worker_case(*c) for c in [
        ('zero_origin',(17,13),(0,0),[[0,0,16,12]],'stripes'),
        ('phased_source',(33,25),(0,0),[[2,6,18,18]],'stripes'),
        ('clipped_source',(17,13),(0,0),[[-4,-2,18,16]],'stripes'),
        ('two_sources',(25,19),(0,0),[[0,0,16,12],[6,2,22,16]],'halves'),
        ('negative_canvas',(33,25),(-8,-8),[[-6,-6,10,6]],'stripes'),
        ('phased_canvas_crop',(33,25),(2,-6),[[4,-4,20,8]],'stripes',[4,-3,27,12])]]
    Path(__file__).with_name('native-worker-fixtures.json').write_text(json.dumps(dict(elf_sha256=SHA,entry='0x32114c',scope='Controlled RGB mapper virtual 0x33ea50 only; actual camera and multithreaded mapping are not executed.',cases=cases),indent=2)+'\n')
    print(json.dumps(dict(cases=len(cases),sources=sum(len(c['sources']) for c in cases))))
