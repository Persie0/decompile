#!/usr/bin/env python3
"""Inspect tiny synthetic native views, varying padding without math hooks."""
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'checkpoint190/native-mask-caller-probe.py'

def probe(padding):
    source=BASE.read_text()
    before="assert end >= begin and end - begin <= coefficient['w'] * coefficient['h'] * 12"
    assert source.count(before)==1
    source=source.replace(before,'assert end >= begin and end - begin <= 4096')
    before='packed = bytearray([0xa7] * (stride * height))'
    assert source.count(before)==1
    source=source.replace(before,f'packed = bytearray([{padding} if bpp==1 else 0xa7] * (stride * height))')
    namespace={'__file__':str(BASE),'__name__':'tiny_native_views'}
    exec(compile(source,str(BASE),'exec'),namespace)
    return namespace['run']

def main():
    cases=[]
    for padding in [167,0,17]:
        run=probe(padding)
        sizes=[(1,1),(2,2),(3,3),(4,4)] if padding==167 else [(1,1),(3,3)]
        for w,h in sizes:
            for pattern in ['all','checker']:
                for origin in [(0,0),(1,1)]:
                    case=run(w,h,2,1,pattern,origin)
                    assert case['error'] is None and case['return_pc']=='0x70000000' and not case['invalid_accesses']
                    cases.append({'padding':padding,**case})
    signatures=[]
    for padding in [167,0,17]:
        c=next(c for c in cases if c['padding']==padding and c['source_size']==[1,1]
            and c['pattern']=='all' and c['origin']==[0,0])
        signatures.append(c['outputs'][1]['boundary_records'])
    assert len({json.dumps(x) for x in signatures})>1,'padding influence was not reproduced'
    result={'elf_sha256':cases[0]['elf_sha256'],'native_calls':len(cases),
        'note':'Only post-read record bound and synthetic padding differ; native instructions are unchanged.',
        'padding_dependence_confirmed':True,'cases':cases}
    HERE.joinpath('native-mask-tiny-regions.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'native_calls':len(cases),'padding_dependence_confirmed':True,'one_pixel_all_one_records_by_padding':signatures}))

if __name__=='__main__':main()
