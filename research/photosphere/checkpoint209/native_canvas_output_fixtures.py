#!/usr/bin/env python3
"""Hash-pinned original canvas preparation and final output entry fixtures.

Reuse checkpoint188's storage-only harness, correct its descriptor channel
count/packed RGB stride, and apply ELF relative relocations for virtual calls.
JPEG cases supply already collapsed planes, bypass finalization, and capture
the original encoder handoff; they do not execute the JPEG codec or camera.
"""
from pathlib import Path
import json, struct
from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import *

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT/'research/photosphere/checkpoint188/native_builder_probe.py'
SHA = '878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1'

def fnv(raw):
    h=0xcbf29ce484222325
    for b in raw: h=((h^b)*0x100000001b3)&((1<<64)-1)
    return f'{h:016x}'

class VM:
    def __init__(self):
        source=BASE.read_text()
        source=source.replace('b[20:24]=stride.to_bytes', "b[16:20]=(1).to_bytes(4,'little'); b[20:24]=stride.to_bytes")
        source=source.replace('stride=iw*bpp;', 'stride=iw*ch*bpp;')
        source=source.replace('uc.mem_write(dp,desc(data,iw,ih,stride,bpp));', "uc.mem_write(dp,desc(data,iw,ih,stride,bpp)); uc.mem_write(dp+16,struct.pack('<I',ch));")
        needle='    uc.hook_add(UC_HOOK_MEM_INVALID,invalid)\n'
        assert needle in source
        source=source.replace(needle,needle+'    return locals()\n')
        ns={'__file__':str(BASE),'__name__':'canvas209_runtime'}
        exec(compile(source,str(BASE),'exec'),ns)
        self.ns=ns; self.state=ns['run'](); self.uc=self.state['uc']
        self.parent=ns['OWNER']+0x4000
        self.cursor=ns['ARENA']+0x90000
        self.overrides={}
        with ns['ELF_PATH'].open('rb') as f:
            elf=ELFFile(f)
            for section in elf.iter_sections():
                if section['sh_type']=='SHT_RELA':
                    for r in section.iter_relocations():
                        if r['r_info_type']==1027:
                            self.uc.mem_write(r['r_offset'],struct.pack('<Q',r['r_addend']))
        def extra(uc,pc,size,user):
            if pc in self.overrides:
                self.overrides[pc](self)
            elif pc==0x3f1a90: uc.reg_write(UC_ARM64_REG_PC,ns['ALLOC'])
            elif pc==0x3f1aa0: self.ret()
            elif pc==0x32b42c: uc.reg_write(UC_ARM64_REG_PC,0x32b430)
        self.uc.hook_add(UC_HOOK_CODE,extra)

    def alloc(self,n):
        p=self.cursor; self.cursor+=(n+15)&~15
        assert self.cursor<self.ns['ARENA']+0x170000
        return p

    def ret(self,value=None):
        if value is not None: self.uc.reg_write(UC_ARM64_REG_X0,value)
        self.uc.reg_write(UC_ARM64_REG_PC,self.uc.reg_read(UC_ARM64_REG_X30))

    def call(self,entry,*args):
        uc=self.uc; uc.reg_write(UC_ARM64_REG_SP,self.ns['STACK']+0xf000)
        uc.reg_write(UC_ARM64_REG_X30,self.ns['RET'])
        for reg,value in zip((UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_X5),args): uc.reg_write(reg,value)
        try: uc.emu_start(entry,self.ns['RET'],count=10_000_000)
        except Exception as e:
            raise RuntimeError(f'{entry:x}: {e}; pc={uc.reg_read(UC_ARM64_REG_PC):x}; bad={self.state["bad"]}; tail={self.state["tail_log"][-12:]}') from e
        assert uc.reg_read(UC_ARM64_REG_PC)==self.ns['RET'],hex(uc.reg_read(UC_ARM64_REG_PC))
        assert not self.state['bad'],self.state['bad']
        return uc.reg_read(UC_ARM64_REG_X0)

    def u64(self,p): return struct.unpack('<Q',self.uc.mem_read(p,8))[0]

    def plane(self,wrap):
        v=self.state['view_desc'](self.uc,wrap)
        return dict(width=v['w'],height=v['h'],stride=v['stride'],data=int(v['data'],16),wrap=wrap)

    def active(self,p,bpp=1):
        return b''.join(self.uc.mem_read(p['data']+y*p['stride'],p['width']*bpp) for y in range(p['height']))

    def owner_planes(self,obj,levels):
        ptrs=self.u64(obj+0x10)
        return [self.plane(self.u64(obj+8 if i==0 else ptrs+i*8)) for i in range(levels)]

    def init_canvas(self,w,h,levels,contrast,origin=(0,0)):
        p=self.parent; self.uc.mem_write(p,struct.pack('<Q',0x40cff8))
        self.uc.mem_write(p+0xc,struct.pack('<ii',levels,contrast))
        bounds=struct.pack('<iiii',origin[0],origin[1],origin[0]+w-1,origin[1]+h-1)
        self.uc.mem_write(p+0x1c,bounds); self.uc.mem_write(p+0x3c,bounds)
        for channel in range(3):
            obj=p+0x50+channel*0x88
            for j,(offset,stride) in enumerate(((0x10,8),(0x28,8),(0x40,8),(0x58,8),(0x70,24))):
                begin=self.ns['ARENA']+0x60000+channel*0x10000+j*0x1000
                self.uc.mem_write(obj+offset,struct.pack('<QQQ',begin,begin,begin+stride*levels))
        self.call(0x320e0c,p)
        return [self.owner_planes(p+0x50+i*0x88,levels-(i!=0)) for i in range(3)]

    def byte_plane(self,w,h,raw,stride):
        wrap=self.alloc(0x20); desc=self.alloc(0x30); data=self.alloc(len(raw))
        self.uc.mem_write(data,bytes(raw)); self.uc.mem_write(desc,self.ns['desc'](data,w,h,stride))
        self.uc.mem_write(wrap+8,struct.pack('<Q',desc))
        return self.plane(wrap)

    def install_collapsed(self,w,h,crop,origin=(0,0)):
        p=self.parent
        self.uc.mem_write(p+0x1c,struct.pack('<iiii',origin[0],origin[1],origin[0]+w-1,origin[1]+h-1))
        self.uc.mem_write(p+0x3c,struct.pack('<iiii',*(v+origin[i%2] for i,v in enumerate(crop))))
        planes=[]
        for c,(ww,hh) in enumerate(((w,h),(w//2+1,h//2+1),(w//2+1,h//2+1))):
            stride=ww+3; raw=bytearray([0xe7]*(stride*hh))
            for y in range(hh):
                for x in range(ww): raw[y*stride+x]=(37*x+59*y+13+71*c)&255
            plane=self.byte_plane(ww,hh,raw,stride)
            self.uc.mem_write(p+0x50+c*0x88+8,struct.pack('<Q',plane['wrap']))
            planes.append(plane)
        return planes

def canvas_case(w,h,levels,contrast,origin):
    vm=VM(); planes=vm.init_canvas(w,h,levels,contrast,origin)
    channels=[]
    for c,ps in enumerate(planes):
        obj=vm.parent+0x50+c*0x88; op=vm.u64(obj+0x40); pp=vm.u64(obj+0x58)
        channels.append([dict(width=p['width'],height=p['height'],hash=fnv(vm.active(p,1 if i==0 else 2)),
            origin=list(struct.unpack('<ii',vm.uc.mem_read(op+i*8,8))),
            phase=list(struct.unpack('<ii',vm.uc.mem_read(pp+i*8,8)))) for i,p in enumerate(ps)])
    return dict(width=w,height=h,levels=levels,contrast_levels=contrast,origin=origin,channels=channels)

def normalize_case(contrast,origin):
    vm=VM(); levels=4; planes=vm.init_canvas(17,13,levels,contrast,origin)
    for channel,ps in enumerate(planes):
        for level,p in enumerate(ps):
            vals=[]
            for i in range(p['width']*p['height']):
                if i%11==0: value=-128 if level==0 else -32768
                else: value=((i*37+level*23+channel*13)%255-127) if level==0 else ((i*7919+channel*5003)%65535-32767)
                vals.append(value)
            vm.uc.mem_write(p['data'],struct.pack('<'+('b' if level==0 else 'h')*len(vals),*vals))
    before=[[fnv(vm.active(p,1 if i==0 else 2)) for i,p in enumerate(ps)] for ps in planes]
    tables=vm.alloc(levels*40); records=[]
    yorigins=vm.u64(vm.parent+0x50+0x40)
    for level in range(levels):
        ox,oy=struct.unpack('<ii',vm.uc.mem_read(yorigins+level*8,8))
        entries=[(ox+i%5,oy+i//5,s) for i,s in enumerate((0,1,2,3,9,12,-3,1,3,9,1,0,12))]
        entries += [(ox-1,oy,1),(ox+200,oy+200,2)]
        records.append(entries)
        controls=vm.alloc(len(entries)+17); pointers=vm.alloc(len(entries)*8)
        vm.uc.mem_write(controls,bytes(len(entries))+b'\xff'+bytes([0xfe])*16)
        for i,r in enumerate(entries):
            rp=vm.alloc(12); vm.uc.mem_write(rp,struct.pack('<iii',*r)); vm.uc.mem_write(pointers+i*8,struct.pack('<Q',rp))
        vm.uc.mem_write(tables+level*40,struct.pack('<QQQQQ',controls,pointers,len(entries),len(entries),len(entries)))
    vm.uc.mem_write(vm.parent+0x1e8,struct.pack('<QQQ',tables,tables+levels*40,tables+levels*40))
    vm.call(0x322208,vm.parent)
    after=[[fnv(vm.active(p,1 if i==0 else 2)) for i,p in enumerate(ps)] for ps in planes]
    return dict(width=17,height=13,levels=levels,contrast_levels=contrast,origin=origin,records=records,before=before,after=after)

def fill_case(w,h,values,padding=2):
    vm=VM(); stride=w+padding; raw=[]
    for row in range(h): raw+=values[row*w:(row+1)*w]+[-23456]*padding
    p=vm.byte_plane(w,h,struct.pack('<'+'h'*len(raw),*raw),stride*2)
    # The descriptor sample byte count is independent of its channel count.
    dp=vm.u64(p['wrap']+8); vm.uc.mem_write(dp+32,struct.pack('<Q',2))
    vm.call(0x32278c,p['wrap'])
    output=list(struct.unpack('<'+'h'*len(raw),vm.uc.mem_read(p['data'],len(raw)*2)))
    assert all(output[row*stride+w:(row+1)*stride]==[-23456]*padding for row in range(h))
    return dict(width=w,height=h,stride=stride,input=raw,output=output)

def rgb_case(w,h,crop,origin):
    vm=VM(); ps=vm.install_collapsed(w,h,crop,origin)
    before=[bytes(vm.uc.mem_read(p['data'],p['stride']*p['height'])) for p in ps]
    target=vm.alloc(0x20); vm.call(0x329064,vm.parent,target)
    out=vm.plane(target)
    assert before==[bytes(vm.uc.mem_read(p['data'],p['stride']*p['height'])) for p in ps]
    return dict(width=w,height=h,crop=crop,origin=origin,output_width=out['width'],output_height=out['height'],hash=fnv(vm.active(out,3)))

def jpeg_case(w,h,crop):
    vm=VM(); ps=vm.install_collapsed(w,h,crop)
    # Make one wholly black block and one block with just one nonzero luma.
    left,top,right,bottom=crop
    for yy in range(2):
        vm.uc.mem_write(ps[0]['data']+(top+yy)*ps[0]['stride']+left,bytes(4))
    vm.uc.mem_write(ps[0]['data']+top*ps[0]['stride']+left+2,b'\x01')
    before=[list(vm.active(p)) for p in ps]
    callback=vm.alloc(8); vtable=vm.alloc(0x20); return_stub=vm.ns['RET']+0x100
    vm.uc.mem_write(callback,struct.pack('<Q',vtable)); vm.uc.mem_write(vtable+0x18,struct.pack('<Q',return_stub))
    vm.overrides[return_stub]=lambda v:v.ret()
    vm.overrides[0x328ec0]=lambda v:v.ret()
    capture={}
    def encoder(v):
        views=[v.plane(v.uc.reg_read(r)) for r in (UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2)]
        capture['sizes']=[[p['width'],p['height']] for p in views]
        capture['planes']=[list(v.active(p)) for p in views]
        capture['quality']=v.uc.reg_read(UC_ARM64_REG_X5)
        v.ret(1)
    vm.overrides[0x347d74]=encoder
    output_string=vm.alloc(0x40)
    result=vm.call(0x320998,vm.parent,0,callback,output_string,95)
    return dict(width=w,height=h,crop=crop,before=before,returned=[result&0xffffffff,result>>32],**capture)

def composed_case(w,h,levels,contrast,pattern):
    # Original converter/chroma dispatcher from the preceding checkpoint feed
    # exact byte planes into builders in this VM. Camera/warp/masks are controlled.
    import sys
    sys.path.insert(0,str(ROOT/'research/photosphere/checkpoint208'))
    from native_color_pyramid_fixtures import convert,resize
    yy,cb,cr=convert(w,h,pattern); inputs=[yy,resize(cb),resize(cr)]
    vm=VM(); canvases=vm.init_canvas(w,h,levels,contrast)
    for channel,rows in enumerate(inputs):
        source=vm.alloc(0x88); count=levels-(channel!=0)
        for off,stride in ((0x10,8),(0x28,8),(0x40,8),(0x58,8),(0x70,24)):
            begin=vm.alloc(stride*count); vm.uc.mem_write(source+off,struct.pack('<QQQ',begin,begin,begin+stride*count))
        ih=len(rows); iw=len(rows[0]); raw=bytes(v for row in rows for v in row)
        src=vm.byte_plane(iw,ih,raw,iw); opts=vm.alloc(8)
        vm.call(0x3297ec,source,src['wrap'],0,count,opts)
        masks=vm.alloc(24); ptrs=vm.alloc(count*8)
        for i,p in enumerate(canvases[channel]):
            mask=vm.byte_plane(p['width'],p['height'],bytes([1])*(p['width']*p['height']),p['width'])
            vm.uc.mem_write(ptrs+i*8,struct.pack('<Q',mask['wrap']))
        vm.uc.mem_write(masks,struct.pack('<QQQ',ptrs,ptrs+count*8,ptrs+count*8))
        vm.call(0x323f2c,vm.parent,source,channel,masks)
    tables=vm.alloc(levels*40)
    for i in range(levels):
        controls=vm.alloc(32); vm.uc.mem_write(controls,b'\xff'+bytes([0xfe])*31)
        vm.uc.mem_write(tables+i*40,struct.pack('<QQQQQ',controls,0,0,0,0))
    vm.uc.mem_write(vm.parent+0x1e8,struct.pack('<QQQ',tables,tables+levels*40,tables+levels*40))
    vm.call(0x322208,vm.parent)
    for channel,ps in enumerate(canvases):
        vm.call(0x32278c,ps[-1]['wrap'])
        vm.call(0x32b348,vm.parent+0x50+channel*0x88,1)
    target=vm.alloc(0x20); vm.call(0x329064,vm.parent,target)
    return dict(width=w,height=h,levels=levels,contrast_levels=contrast,pattern=pattern,hash=fnv(vm.active(vm.plane(target),3)))

def main():
    output=dict(elf_sha256=SHA,channel_table_offset_entry='0x321c74',
        canvas=[canvas_case(*case) for case in [(9,7,4,0,(0,0)),(9,7,4,2,(0,0)),(17,13,4,1,(2,-6)),(17,13,4,2,(-2,6))]],
        normalize=[normalize_case(c,o) for c,o in [(0,(0,0)),(1,(2,-6)),(2,(-2,6))]],
        fill=[fill_case(*case) for case in [(5,3,[0,0,7,0,0,0,-3,0,0,0,9,0,0,0,0]),(5,1,[10,0,0,0,20]),(1,5,[0,0,8,-1,0]),(3,2,[0,-1,0,-5,0,-7]),(2,2,[1,2,3,4]),(1,1,[0])]],
        rgb=[rgb_case(*case) for case in [(9,7,(0,0,8,6),(0,0)),(9,7,(1,1,7,5),(2,-6)),(6,8,(2,3,5,7),(-8,4)),(4,4,(0,0,1,1),(0,0))]],
        jpeg=[jpeg_case(*case) for case in [(9,7,(0,0,8,6)),(9,7,(1,1,7,5)),(8,6,(2,2,7,5))]],
        composed=[composed_case(*case) for case in [(9,7,4,2,'ramps'),(9,7,4,0,'ramps'),(9,7,4,2,'black')]])
    Path(__file__).with_name('native-canvas-output-fixtures.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:len(v) for k,v in output.items() if isinstance(v,list)}))

if __name__=='__main__': main()
