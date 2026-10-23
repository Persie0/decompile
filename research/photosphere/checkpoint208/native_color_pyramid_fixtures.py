#!/usr/bin/env python3
"""Original RGB converter -> chroma dispatcher -> three complete builders.

Only allocation/storage helpers are intercepted by the reused harnesses.
Separate VMs hand exact byte planes to the next original entry; this probes
numeric joins, not the complete renderer's worker or warp footprint.
"""
from pathlib import Path
import json, struct, runpy
from native_whole_blend_fixtures import fnv

ROOT=Path(__file__).resolve().parents[3]
BUILDER=ROOT/'research/photosphere/checkpoint188/native_builder_probe.py'
CHROMA=ROOT/'research/photosphere/checkpoint190/native_chroma_resize_probe.py'

def rgb_bytes(w,h,pattern):
    stride=w*3+5; raw=bytearray([0xe3]*(stride*h))
    constant={'black':(0,0,0),'white':(255,255,255),'red':(255,0,0),'green':(0,255,0),'blue':(0,0,255)}
    for y in range(h):
        for x in range(w):
            rgb=constant.get(pattern,((37*x+59*y+13)&255,(11*x+43*y+29)&255,(71*x+17*y+53)&255))
            raw[y*stride+3*x:y*stride+3*x+3]=bytes(rgb)
    return raw,stride

def convert(w,h,pattern):
    raw,stride=rgb_bytes(w,h,pattern)
    source=BUILDER.read_text()
    injection=r'''    # The original converter allocates its own Y/Cb/Cr output planes.
    uc.mem_write(SRC_DATA,bytes(provided_rgb))
    uc.mem_write(SRC_DESC,desc(SRC_DATA,w,h,provided_stride,3))
    wraps=[OWNER+0x3000+i*0x100 for i in range(3)]
    uc.reg_write(UC_ARM64_REG_SP,STACK+0xf000); uc.reg_write(UC_ARM64_REG_X30,RET)
    for reg,value in zip((UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X3),[SRC_WRAP]+wraps): uc.reg_write(reg,value)
    uc.emu_start(0x3a7d28,RET,count=10_000_000)
    assert uc.reg_read(UC_ARM64_REG_PC)==RET and not bad
    assert bytes(uc.mem_read(SRC_DATA,len(provided_rgb)))==bytes(provided_rgb)
    output=[]
    for wrap in wraps:
        v=view_desc(uc,wrap); assert (v['w'],v['h'])==(w,h)
        data=int(v['data'],16)
        output.append([list(uc.mem_read(data+y*v['stride'],w)) for y in range(h)])
    return output
'''
    needle='    uc.hook_add(UC_HOOK_MEM_INVALID,invalid)\n'
    assert needle in source
    source=source.replace(needle,needle+injection)
    ns={'__file__':str(BUILDER),'__name__':'color_native_runtime','provided_rgb':raw,'provided_stride':stride}
    exec(compile(source,str(BUILDER),'exec'),ns)
    return ns['run'](w,h)

def resize(rows):
    source=CHROMA.read_text().replace('else: v=rng.randrange(256)','else: v=provided[y][x]')
    ns={'__file__':str(CHROMA),'__name__':'chroma_native_runtime','provided':rows}
    exec(compile(source,str(CHROMA),'exec'),ns)
    h=len(rows);w=len(rows[0]); result=ns['resize_case'](w,h,w//2+1,h//2+1)
    assert result['exact'] and result['padding_ok'] and result['source_unchanged']
    return result['native']

def build(rows,levels):
    source=BUILDER.read_text().replace('v=(x*37+y*59+13)&255','v=provided[y][x]')
    ns={'__file__':str(BUILDER),'__name__':'builder_native_runtime','provided':rows}
    exec(compile(source,str(BUILDER),'exec'),ns)
    result=ns['run'](len(rows[0]),len(rows),levels)
    assert result['error'] is None and not result['bad_memory']
    out=[]
    for level in range(levels):
        plane=result['base_descriptor'] if level==0 else result['vectors']['0x10']['items'][level]['plane_from_slot']
        raw=bytes.fromhex(plane['bytes']); bpp=1 if level==0 else 2
        active=b''.join(raw[y*plane['stride']:y*plane['stride']+plane['w']*bpp] for y in range(plane['h']))
        out.append({'width':plane['w'],'height':plane['h'],'hash':fnv(active)})
    return out

def main():
    cases=[]
    for w,h,levels,pattern in [(4,4,3,'black'),(4,4,3,'white'),(7,5,3,'red'),(7,5,3,'green'),(7,5,3,'blue'),(9,7,3,'ramps'),(6,8,4,'ramps'),(33,31,5,'ramps')]:
        y,cb,cr=convert(w,h,pattern)
        owners=[build(y,levels),build(resize(cb),levels-1),build(resize(cr),levels-1)]
        cases.append({'width':w,'height':h,'levels':levels,'pattern':pattern,'owners':owners})
        print(f'Original color join {w}x{h}, slots={levels}/{levels-1}/{levels-1}, {pattern}',flush=True)
    out={'elf_sha256':'878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1',
         'entries':['0x3a7d28','0x11fb6c','0x3297ec'],'cases':cases}
    Path(__file__).with_name('native-color-pyramid-fixtures.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':main()
