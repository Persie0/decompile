#!/usr/bin/env python3
"""Compare factory-created native camera vtables against current Rust projection APIs."""
import json, math, struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
native=json.loads((HERE/'native-camera-oracle.json').read_text())
rust=json.loads((HERE/'rust-projection-reference.json').read_text())

def f32(v): return struct.unpack("<f",struct.pack("<f",float(v)))[0]
def norm(v): return tuple(f32(x) for x in v)
def seq(v): return list(v) if v is not None else None
def f32bits(v): return struct.unpack('<I',struct.pack('<f',f32(v)))[0]
def scalar_f32_values(value):
    if isinstance(value,(int,float)): return [value]
    if value is None: return []
    return [scalar for item in value for scalar in scalar_f32_values(item)]
def bit_mismatches(a,b):
    aa,bb=scalar_f32_values(a),scalar_f32_values(b)
    if len(aa)!=len(bb): return len(aa)+len(bb)
    return sum(f32bits(x)!=f32bits(y) for x,y in zip(aa,bb))
def diff(a,b):
    if a is None or b is None: return 0.0 if a is b else math.inf
    if isinstance(a,(int,float)) and isinstance(b,(int,float)): return abs(a-b)
    if len(a)!=len(b): return math.inf
    return max((diff(x,y) for x,y in zip(a,b)),default=0.0)

ref={}
for row in rust:
    if row['kind']=='equirect' and 'input_pixel' in row: ref[('equirect','pixel',norm(row['input_pixel']))]=row
    elif row['kind']=='equirect' and 'input_ray' in row: ref[('equirect','ray',norm(row['input_ray']))]=row
    elif row['kind']=='linear': ref[('linear','pixel',row['fov'],norm(row['input_pixel']))]=row
    elif row['kind']=='fisheye': ref[('fisheye','pixel',norm(row['input_pixel']))]=row
reports=[]
valid_f32_scalar_comparisons=0
raw_f32_bit_mismatches=0
validity_checks=0
for case in native['cases']:
    sel=case['selector']; typ=case['label']; flag=case['flag']
    if typ=='rotated_vertical_equirectangular':
        reports.append({'selector':sel,'type':typ,'comparison':'no current Rust vertical-equirectangular API'});continue
    keytype='equirect' if typ=='equirectangular' else typ.split('_')[0] if typ=='linear_perspective' else typ
    for sample in case['samples']:
        if typ=='equirectangular': row=ref[(keytype,'pixel',norm(sample['pixel']))]
        elif typ=='linear_perspective': row=ref[('linear','pixel',120.0 if flag==0 else 160.0,norm(sample['pixel']))]
        elif typ=='fisheye': row=ref[('fisheye','pixel',norm(sample['pixel']))]
        rust_valid=row['ray'] is not None
        assert bool(sample['unproject_ok']) == rust_valid, (sel,flag,typ,sample['pixel'],'unproject validity mismatch')
        validity_checks+=1
        if sample['unproject_ok']:
            assert row['roundtrip_pixel'] is not None, (sel,flag,typ,sample['pixel'],'valid ray missing Rust roundtrip')
            valid_f32_scalar_comparisons += len(scalar_f32_values(row['ray'])) + len(scalar_f32_values(row['roundtrip_pixel']))
            raw_f32_bit_mismatches += bit_mismatches(row['ray'],sample['ray']) + bit_mismatches(row['roundtrip_pixel'],sample['roundtrip_pixel'])
        reports.append({'selector':sel,'flag':flag,'type':typ,'path':'pixel -> ray -> pixel',
                        'pixel':sample['pixel'],'native_unproject_ok':sample['unproject_ok'],
                        'rust_ray':seq(row['ray']),'native_ray':sample['ray'] if sample['unproject_ok'] else None,
                        'ray_max_abs_error':diff(row['ray'],sample['ray'] if sample['unproject_ok'] else None),
                        'rust_roundtrip':seq(row['roundtrip_pixel']),'native_roundtrip':sample['roundtrip_pixel'] if sample['unproject_ok'] else None,
                        'pixel_max_abs_error':diff(row['roundtrip_pixel'],sample['roundtrip_pixel'] if sample['unproject_ok'] else None)})
    if typ=='equirectangular':
        for sample in case['direct_ray_projection']:
            row=ref[(keytype,'ray',norm(sample['ray']))]
            assert bool(sample['project_ok']) == (row['pixel'] is not None), (sel,flag,typ,sample['ray'],'project validity mismatch')
            validity_checks+=1
            if sample['project_ok']:
                valid_f32_scalar_comparisons += len(scalar_f32_values(row['pixel']))
                raw_f32_bit_mismatches += bit_mismatches(row['pixel'],sample['pixel'])
            reports.append({'selector':sel,'flag':flag,'type':typ,'path':'ray -> pixel',
                            'ray':sample['ray'],'native_project_ok':sample['project_ok'],
                            'rust_pixel':seq(row['pixel']),'native_pixel':sample['pixel'],
                            'pixel_max_abs_error':diff(row['pixel'],sample['pixel'])})
summary={'elf_sha256':native['elf_sha256'],'compared_records':sum('pixel_max_abs_error' in x for x in reports),
         'max_absolute_float_error':max((x.get('pixel_max_abs_error',0) for x in reports),default=0),
         'max_ray_absolute_float_error':max((x.get('ray_max_abs_error',0) for x in reports),default=0),
         'vertical_equirectangular_api_present':False,
         'validity_checks':validity_checks,'valid_f32_scalar_comparisons':valid_f32_scalar_comparisons,
         'raw_f32_bit_mismatches':raw_f32_bit_mismatches,
         'runtime_scope':'Unicorn executes the actual factory and camera methods. ELF allocators, constructors, vtables, setters, projection math and bounds are original. Imported libm PLT calls are host-Python math stubs rounded to f32.'}
(HERE/'native-rust-projection-comparison.json').write_text(json.dumps({'summary':summary,'cases':reports},indent=2)+'\n')
print(json.dumps(summary,indent=2))
