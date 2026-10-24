#!/usr/bin/env python3
"""Retained original strip dimensions and a fixed host allocation allowance.

This evaluates dimensions only; it is not a full large-image worker oracle.
"""
from pathlib import Path
import json,hashlib,math,sys
ROOT=Path(__file__).resolve().parents[3]

if __name__=='__main__':
    # Accept an explicit product-fixture path for other checkout layouts.
    fixture=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/'engine218/tests/fixtures/native_blend_bounds.json'
    raw=fixture.read_bytes();d=json.loads(raw);records=[];limit=5_000_000+2*16_384
    for c in d['blend']:
        if not any(v['zero_left_columns']>0 for v in c['calls']):continue
        for call in c['calls']:
            w,h=call['mask_size'];records.append(dict(case=c['name'],rect=call['rect'],size=[w,h],pixels=w*h,zero_left_columns=call['zero_left_columns'],old_budget_accepts=w*h<=5_000_000,new_budget_accepts=w*h<=limit))
    maximum=max((((w-1)//10+2)*(((limit//w)-1)//10+2),w,limit//w) for w in range(1,math.isqrt(limit)+1))
    data=dict(fixture_git_blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),scope='Retained original worker-call dimensions plus host-budget arithmetic; no large-image allocation, pixel or whole-split-driver execution claim.',core_pixels=5_000_000,guaranteed_overlap_columns=2,guaranteed_height_limit=16_384,host_patch_pixels=limit,max_rgb_bytes=limit*3,max_grid_nodes=maximum[0],max_grid_shape=[maximum[1],maximum[2]],max_grid_bytes=maximum[0]*8,grid_below_8_mib=maximum[0]*8<8*1024*1024,records=records)
    assert data['grid_below_8_mib'] and all(r['new_budget_accepts'] for r in records if r['size'][1]<=16_384)
    Path(__file__).with_name('strip-overlap-budget.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(dict(calls=len(records),formerly_rejected=sum(not r['old_budget_accepts'] for r in records),new_cap=limit,max_rgb_bytes=limit*3,max_grid_bytes=maximum[0]*8)))
