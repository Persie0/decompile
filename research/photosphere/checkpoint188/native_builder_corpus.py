#!/usr/bin/env python3
"""Produce compact numeric fixtures for the checkpoint188 builder oracle."""
import hashlib, importlib.util, json
from pathlib import Path

HERE=Path(__file__).resolve().parent
SPEC=importlib.util.spec_from_file_location('native_builder_probe',HERE/'native_builder_probe.py')
probe=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(probe)
CASES=[(3,3,2),(4,4,2),(5,4,2),(9,7,2),(10,8,3),(17,16,3),(18,17,4),(33,34,4),(34,33,4)]

def i16_rows(hexdata,w,h):
    b=bytes.fromhex(hexdata); return [[int.from_bytes(b[y*w*2+x*2:y*w*2+x*2+2],'little',signed=True) for x in range(w)] for y in range(h)]

def main():
    digest=hashlib.sha256(probe.ELF_PATH.read_bytes()).hexdigest(); assert digest==probe.SHA
    output=[]
    for w,h,nlevels in CASES:
        run=probe.run(w,h,nlevels)
        assert run['error'] is None,run['registers_on_error']
        direct=run['component_direct']; assert direct and not direct.get('error'),direct
        source=[[((x*37+y*59+13)&255) for x in range(w)] for y in range(h)]
        source_bytes=bytes(v for row in source for v in row)
        milestones=run['milestones']; first=next(m for m in milestones if m['at']=='0x329b20')
        before=next(m['base_plane_snapshot']['bytes'] for m in milestones if m['at']=='0x329b20')
        base=bytes.fromhex(run['base_descriptor']['bytes'])
        direct_base=bytes.fromhex(direct['base_residual_bytes']); dstride=w+5
        direct_base_active=b''.join(direct_base[y*dstride:y*dstride+w] for y in range(h))
        builder_base_exact=base==direct_base_active
        assert bytes.fromhex(before)==source_bytes, (w,h,'329d24 copy')
        assert builder_base_exact,(w,h,'base residual')
        assert bytes.fromhex(first['bytes'])==bytes.fromhex(direct['predictor_i16_bytes']),(w,h,'base predictor')
        actual=[]
        for slot,item in enumerate(run['vectors']['0x10']['items']):
            p=item.get('plane_from_slot')
            if not p or not p.get('bytes') or p['w']==0 or p['h']==0: continue
            actual.append({'slot':slot,'size':[p['w'],p['h']],'pixels_signed_i16':i16_rows(p['bytes'],p['w'],p['h']),'raw_le_i16_hex':p['bytes']})
        if nlevels==2:
            expected=[direct['level1_after_residual_bytes']]
        else:
            expected=[direct['levels'][0]['previous_after_residual_bytes']]
            expected.extend(direct['levels'][i+1]['previous_after_residual_bytes'] if i+1<len(direct['levels']) else direct['levels'][i]['final_bytes'] for i in range(len(direct['levels'])))
        assert len(actual)==nlevels-1,(w,h,nlevels,len(actual))
        matches=[a['raw_le_i16_hex']==e for a,e in zip(actual,expected)]
        assert all(matches),(w,h,matches)
        output.append({'source_size':[w,h],'source_row_stride_bytes':w+5,'builder_levels_argument':nlevels,'source_pattern':'(37*x + 59*y + 13) & 255','source_pixels':source,'input_base_copy_exact_before_residual':True,'base_plane_final_signed_i8_rows':[[int.from_bytes(base[y*w+x:y*w+x+1],'little',signed=True) for x in range(w)] for y in range(h)],'base_residual_matches_direct_native_join':builder_base_exact,'level_vector_slots':nlevels,'level_vector_slot0':'null; base plane is separately owned at builder object +8','generated_i16_planes':actual,'all_generated_planes_match_direct_native_component_join':all(matches),'native_addresses_hit':run['native_addresses_hit'],'allocator_and_object_vector_scaffolding_calls':sorted({c['kind'] for c in run['scaffolding_calls']})})
    result={'function':'0x3297ec','elf_sha256':digest,'case_count':len(output),'compared_i16_plane_count':sum(c['builder_levels_argument']-1 for c in output),'compared_i16_pixel_count':sum(sum(p['size'][0]*p['size'][1] for p in c['generated_i16_planes']) for c in output),'direct_component_diff_all_equal':all(c['all_generated_planes_match_direct_native_component_join'] and c['base_residual_matches_direct_native_join'] for c in output),'builder_original_paths_executed':['0x3297ec','0x329d24','0x3a3a8c','0x3a3d48','0x3a3b48','0x3a4740','0x325e50','0x3269ac'],'source_pattern':'(37*x + 59*y + 13) & 255; source stride width+5','cases':output}
    dest=HERE/'native-builder-cases.json'; dest.write_text(json.dumps(result,indent=2)+'\n'); print(dest)

if __name__=='__main__':main()
