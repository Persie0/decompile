#!/usr/bin/env python3
"""Compare full native mask-caller output and boundary records with a ROI model."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('mask_probe', HERE / 'native-mask-caller-probe.py')
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)

def verify(case, padding='clamp'):
    assert case['error'] is None and case['return_pc'] == '0x70000000' and not case['invalid_accesses'], case
    results = []
    for output in case['outputs']:
        level = output['level']
        w, h = output['size']
        mask = output['mask']
        ox, oy = case['origin'] if level else (0, 0)
        coarse = level > 0 and level >= case['threshold']
        expected, records = [], []
        for y in range(h):
            row = []
            for x in range(w):
                coefficient = output['coefficients_before'][y][x]
                if coarse and x >= ox and y >= oy:
                    # Original complete-caller counterexamples reject zero
                    # padding: samples clamp to the selected ROI's edges.
                    if padding == 'clamp':
                        occupancy = sum(mask[min(h-1,max(oy,y+dy))][min(w-1,max(ox,x+dx))]
                            for dy in [-1,0,1] for dx in [-1,0,1])
                    else:
                        assert padding == 'zero'
                        occupancy = sum(mask[yy][xx] for yy in range(max(oy,y-1),min(h,y+2))
                            for xx in range(max(ox,x-1),min(w,x+2)))
                    value = coefficient * occupancy
                    row.append((abs(value) // 9) * (-1 if value < 0 else 1))
                    if 0 < occupancy < 9:
                        records.append([x,y,occupancy])
                else:
                    row.append(coefficient if mask[y][x] else 0)
            expected.append(row)
        match = expected == output['coefficients_after']
        record_match = records == output['boundary_records']
        results.append({'level':level, 'samples':w*h, 'coefficients_exact':match,
            'boundary_records_exact':record_match, 'boundary_records':len(records),
            'mask_restored':output['mask_restored'], 'padding_unchanged':output['padding_unchanged']})
    return results

def main():
    cases, comparisons = [], []
    for w,h in [(9,7),(17,15),(18,16),(33,31)]:
        for threshold in [0,1,2,4]:
            for pattern in ['island','checker','all','none','edge']:
                for origin in [(0,0),(1,1),(1,0),(0,1)]:
                    case = probe.run(w,h,3,threshold,pattern,origin)
                    result = verify(case)
                    cases.append(case)
                    comparisons.append({'source_size':[w,h], 'threshold':threshold,
                        'pattern':pattern,'origin':list(origin),'levels':result})
    summary = {'elf_sha256':probe.vm.EXPECTED,'entry':'0x32a6a4','cases':len(cases),
        'coefficient_samples':sum(r['samples'] for c in comparisons for r in c['levels']),
        'all_coefficients_exact':all(r['coefficients_exact'] for c in comparisons for r in c['levels']),
        'all_boundary_records_exact':all(r['boundary_records_exact'] for c in comparisons for r in c['levels']),
        'all_masks_restored':all(r['mask_restored'] for c in comparisons for r in c['levels']),
        'all_padding_unchanged':all(r['padding_unchanged'] for c in comparisons for r in c['levels']),
        'comparisons':comparisons}
    (HERE/'native-mask-caller-summary.json').write_text(json.dumps(summary,separators=(',',':'))+'\n')
    (HERE/'native-mask-clamped-roi-comparison.json').write_text(json.dumps(summary,separators=(',',':'))+'\n')
    (HERE/'native-mask-caller-cases.json').write_text(json.dumps(cases,separators=(',',':'))+'\n')
    print(json.dumps({k:v for k,v in summary.items() if k!='comparisons'},indent=2))
    assert all(summary[k] for k in ['all_coefficients_exact','all_boundary_records_exact','all_masks_restored','all_padding_unchanged'])
    rejected = [dict(c,levels=verify(original,'zero')) for c,original in zip(comparisons,cases)]
    negative = dict(summary,all_coefficients_exact=all(r['coefficients_exact'] for c in rejected for r in c['levels']),
        all_boundary_records_exact=all(r['boundary_records_exact'] for c in rejected for r in c['levels']),comparisons=rejected)
    assert not negative['all_coefficients_exact'] and not negative['all_boundary_records_exact']
    (HERE/'native-mask-zero-padding-rejected.json').write_text(json.dumps(negative,separators=(',',':'))+'\n')
    selected = [c for c in cases if c['source_size']==[9,7] and c['threshold'] in [1,2]
        and c['pattern'] in ['island','all','checker'] and c['origin'] in [[0,0],[1,1]]]
    (HERE/'native-mask-selected-fixtures.json').write_text(json.dumps({'elf_sha256':probe.vm.EXPECTED,
        'entry':'0x32a6a4','cases':selected},indent=2)+'\n')
    fresh = []
    for w,h in [(7,8),(14,13),(19,22)]:
        for pattern in ['island','checker','all','none','edge']:
            for origin in [(0,0),(1,1),(0,1),(1,0)]:
                case = probe.run(w,h,3,1,pattern,origin)
                result = verify(case)
                assert all(r['coefficients_exact'] and r['boundary_records_exact'] and r['mask_restored']
                    and r['padding_unchanged'] for r in result)
                fresh.append({'source_size':[w,h],'pattern':pattern,'origin':list(origin),'levels':result})
    fresh_summary = {'fresh_cases':len(fresh),'coefficient_samples':sum(r['samples'] for c in fresh for r in c['levels']),
        'all_exact':True,'comparisons':fresh}
    (HERE/'native-mask-clamped-roi-fresh.json').write_text(json.dumps(fresh_summary,separators=(',',':'))+'\n')
    print(json.dumps({k:v for k,v in fresh_summary.items() if k!='comparisons'}))

if __name__=='__main__':main()
