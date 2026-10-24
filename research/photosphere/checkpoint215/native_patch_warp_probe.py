#!/usr/bin/env python3
"""Additional original serial warp cases for the source-patch adapter.

Uses the retained checkpoint213 original-entry harness. Only the camera point
callback and memory services are supplied; grid/sampler arithmetic executes.
"""
from pathlib import Path
import json,sys
REPO=Path(__file__).resolve().parents[3]
HELPERS=REPO/'research/photosphere/checkpoint213'
if not (HELPERS/'native_fast_warp_probe.py').is_file():
    HELPERS=REPO.parent/'decompile189/research/photosphere/checkpoint213'
sys.path.insert(0,str(HELPERS))
from native_fast_warp_probe import case,SHA
cases=[case(*c) for c in [
    ('clamp_tiny_source',[-3,4,21,21],2,2,5,7,'full'),
    ('clamp_one_source_pixel',[2,-2,18,10],1,1,4,5,'full'),
    ('valid_zero_x_one_pixel',[2,-2,2,-2],3,3,2,3,'zero_border'),
]]
out=Path(__file__).with_name('native-patch-warp-fixtures.json')
out.write_text(json.dumps(dict(elf_sha256=SHA,entries=['0x33e930','0x33ea50','0x33eda4','0x116f7c'],scope='Original single-thread source patch grid and RGB sampling; controlled camera callback and memory services; clamp/degenerate extensions to checkpoint213.',cases=cases),indent=2)+'\n')
print(json.dumps(dict(cases=len(cases),samples=sum(len(c['samples']) for c in cases),hashes=[c['output_fnv64'] for c in cases])))
