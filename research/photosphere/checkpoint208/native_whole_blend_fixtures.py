#!/usr/bin/env python3
"""Compact whole-ELF accumulation oracles; no arithmetic is mocked.

Reuses the documented checkpoint207/188 allocator-only harness. Full planes
are consumed here before checkpoint207's large-case summarizer removes rows.
"""
from pathlib import Path
import contextlib, io, json, struct, sys

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'research/photosphere/checkpoint207/native_blend_owner_retry.py'
MASK64=(1<<64)-1

def fnv(raw):
    value=0xcbf29ce484222325
    for byte in raw: value=((value^byte)*0x100000001b3)&MASK64
    return f'{value:016x}'

def hashes(planes):
    return [fnv(struct.pack('<'+('b' if p['level']==0 else 'h')*(p['width']*p['height']),
            *(v for row in p['rows'] for v in row))) for p in planes]

CASES=[
 (9,7,3,0,1,'ramps','full',(0,0),'built'),
 (9,7,3,2,1,'ramps','full',(0,0),'built'),
 (9,7,3,2,0,'ramps','full',(0,0),'built'),
 (9,7,3,2,255,'ramps','split',(0,0),'built'),
 (9,7,3,0,1,'ramps','full',(8,0),'built'),
 (9,7,3,2,1,'ramps','full',(-8,0),'built'),
 (9,7,3,2,1,'ramps','full',(16,0),'built'),
 (9,7,3,2,1,'ramps','full',(0,-8),'built'),
 (9,7,3,2,1,'ramps','full',(0,0),'empty'),
 (129,97,3,2,1,'gain2','stripes',(0,0),'built'),
 (129,97,3,2,1,'gain3','stripes',(0,0),'built'),
 (129,97,3,2,1,'gainthird','stripes',(0,0),'built'),
 (129,97,3,2,1,'gain2','stripes',(0,0),'holes'),
 (129,97,3,2,1,'gain2','stripes',(0,0),'empty'),
 (129,97,4,3,1,'gain2','stripes',(0,0),'built'),
]

def run_case(spec):
    w,h,levels,depth,fill,pattern,mask,origin,canvas_mode=spec
    template=BASE.read_text().replace('0x77100000,0x30000','0x77100000,0x40000')
    template=template.replace("assert ns['probe_depth'] in (0,2)","assert ns['probe_depth'] in (0,1,2,3)")
    template=template.replace("ns={'__file__':str(BASE),'__name__':'blend_builder_runtime'}",
        "ns={'__file__':str(BASE),'__name__':'blend_builder_runtime','probe_origin':"+repr(origin)+",'probe_canvas_mode':"+repr(canvas_mode)+"}")
    template=template.replace("result=ns['run'](probe_w,probe_h)",f"result=ns['run'](probe_w,probe_h,{levels})")
    template=template.replace('if probe_w*probe_h>1000:', 'if False:')
    template=template.replace("out.write_text(json.dumps(state,indent=2)+'\\n')",'pass')
    template=template.replace("'pc':hex(addr),'sample_counts':", "'pc':hex(addr),'level':int.from_bytes(emu.mem_read(sp+0x30,8),'little'),'sample_counts':")
    injection=r'''    # Multiples of 2**levels preserve the original zero phase at every slot.
    origin_vector=int.from_bytes(uc.mem_read(OWNER+0x40,8),'little')
    for lev in range(levels):
        ox,oy=probe_origin
        uc.mem_write(origin_vector+lev*8,struct.pack('<ii',ox//(1<<lev),oy//(1<<lev)))
    if probe_canvas_mode!='built':
        pointers=int.from_bytes(uc.mem_read(OWNER2+0x10,8),'little')
        for lev in range(levels):
            wrap=int.from_bytes(uc.mem_read(OWNER2+8 if lev==0 else pointers+lev*8,8),'little')
            v=view_desc(uc,wrap); data=int(v['data'],16)
            for yy in range(v['h']):
                for xx in range(v['w']):
                    if probe_canvas_mode=='empty' or ((xx//11+yy//13)%3==0):
                        uc.mem_write(data+yy*v['stride']+xx*(1 if lev==0 else 2),b'\x80' if lev==0 else b'\x00\x80')
    source_before=owned_planes(OWNER)
'''
    template=template.replace('    source_before=owned_planes(OWNER)\n',injection)
    argv=sys.argv; sys.argv=[str(BASE),str(depth),str(fill),str(w),str(h),pattern,mask]
    ns={'__file__':str(Path(__file__).with_name('native_blend_fixture_runtime.py')),'__name__':'native_fixture_runtime'}
    try:
        with contextlib.redirect_stdout(io.StringIO()): exec(compile(template,str(BASE),'exec'),ns)
    finally: sys.argv=argv
    state=ns['state']
    assert state['builder1_error'] is None and state['builder2_error'] is None
    assert state['accumulator_error'] is None and state['collapse_error'] is None and not state['bad_memory']
    assert state['pc']=='0x70000000' and state['collapse_return_pc']=='0x70000000'
    assert state['source_unchanged']
    gain=1.; matched_level=None; counts=[0,0]; medians=[0,0]
    for entry in state['contrast_trace']:
        if 'sample_counts' in entry:
            counts=entry['sample_counts']; medians=entry['medians']
            if min(counts)>=256 and min(medians)>0: matched_level=entry['level']
        if entry['pc']=='0x32511c': gain=entry['gain']
    case={'width':w,'height':h,'levels':levels,'contrast_levels':depth,'mask_fill':fill,
          'pattern':pattern,'mask_pattern':mask,'source_origin':origin,'canvas_mode':canvas_mode,
          'source_before':hashes(state['source_before']),'source_after':hashes(state['source_after']),
          'canvas_before':hashes(state['canvas_before']),'canvas_after':hashes(state['canvas_after']),
          'collapsed':fnv(bytes(v for row in state['collapsed_canvas']['rows'] for v in row)),
          'gain_f32_bits':struct.unpack('<I',struct.pack('<f',gain))[0],
          'contrast_level':matched_level,'sample_counts':counts,'median_abs':medians}
    return case,state['contrast_trace']

if __name__=='__main__':
    cases=[]; traces=[]
    for spec in CASES:
        case,trace=run_case(spec); cases.append(case); traces.append(trace)
        print(json.dumps({k:case[k] for k in ('width','height','levels','source_origin','canvas_mode','gain_f32_bits','contrast_level','sample_counts')}),flush=True)
    result={'elf_sha256':'878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1',
            'hash':'FNV-1a64 over active little-endian plane samples, including signed base bytes',
            'cases':cases}
    Path(__file__).with_name('native-whole-blend-fixtures.json').write_text(json.dumps(result,indent=2)+'\n')
    Path(__file__).with_name('native-whole-blend-traces.json').write_text(json.dumps(traces,indent=2)+'\n')
