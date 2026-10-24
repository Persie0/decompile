#!/usr/bin/env python3
"""Replay the former inverse formula against recorded original pixels."""
from pathlib import Path
import json,struct
f=lambda x:struct.unpack('<f',struct.pack('<f',x))[0]
u=lambda x:struct.unpack('<I',struct.pack('<f',x))[0]
v=lambda x:struct.unpack('<f',struct.pack('<I',x))[0]
if __name__=='__main__':
    p=Path(__file__).parent;d=json.loads((p/'native-linear-clone-fixtures.json').read_text());examples=[];count=0
    for c in d['cases']:
        for s in c['states']:
            w=list(map(v,s['words'][:7]));fx,fy,cx,cy=w[1],w[2],w[5],w[6]
            for pt in s['unprojections']:
                x,y=map(v,pt['input_bits']);old=[u(f(x-cx)/fx),u(-f(y-cy)/fy),u(-1.)]
                if old!=pt['output_bits']:
                    count+=1
                    if len(examples)<8:examples.append(dict(case=c['name'],operation=s['operation'],input_bits=pt['input_bits'],old_division_bits=old,native_reciprocal_multiply_bits=pt['output_bits']))
    (p/'arithmetic-counterexamples.json').write_text(json.dumps(dict(unprojection_pairs_differing=count,examples=examples,other_counterexamples=['same-width resize preserves sub-half-ulp centers','width-only shrink may produce zero height','center subtracts one after converting native i32 dimension to float']),indent=2)+'\n')
    print(json.dumps(dict(recorded_pairs_differing=count,examples_retained=len(examples))))
