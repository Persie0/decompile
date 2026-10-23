#!/usr/bin/env python3
"""Recover builder origin/phase vectors using complete original builder calls."""
from pathlib import Path
import hashlib
import json
import struct
import importlib.util
from unicorn.arm64_const import *

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'checkpoint188/native_builder_probe.py'

def load_probe():
    source = BASE.read_text()
    replacements = [
        ('def run(w=9,h=7,levels=3,mode=0):', 'def run(w=9,h=7,levels=3,mode=0,origin=(0,0)):'),
        ('opts=ARENA+0x100; uc.mem_write(opts,bytes(8))', "opts=ARENA+0x100; uc.mem_write(opts,struct.pack('<ii',*origin))"),
        ('if ptr and st==8:', 'if ptr and st==8 and off in (0x10,0x28):'),
        ('try: uc.emu_start(BUILDER,RET,count=20_000_000)', "try:\n        uc.emu_start(BUILDER,RET,count=20_000_000)\n        assert uc.reg_read(UC_ARM64_REG_PC)==RET, 'whole builder did not return'"),
    ]
    for old, new in replacements:
        assert source.count(old) == 1
        source = source.replace(old, new)
    namespace = {'__file__':str(BASE), '__name__':'checkpoint190_origin_probe'}
    exec(compile(source,str(BASE),'exec'),namespace)
    return namespace['run']

def expected_vectors(origin, count):
    origins = [list(origin)]
    phases = [[0,0]]
    for _ in range(1,count):
        half = [int(x/2) for x in origins[-1]]
        phase = [x & 1 for x in half]
        origins.append([x-p for x,p in zip(half,phase)])
        phases.append(phase)
    return origins,phases

def main():
    run = load_probe()
    spec = importlib.util.spec_from_file_location('origin_vm', HERE / 'native_chroma_resize_probe.py')
    vm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vm)
    cases = []
    for w,h in [(9,7),(18,17)]:
        for origin in [(0,0),(2,0),(0,2),(2,2),(4,6),(-2,0),(0,-2),(-2,-2),(-4,6)]:
            result = run(w,h,3,origin=origin)
            assert result['error'] is None and not result['bad_memory'], (origin,result['error'])
            def pairs(field):
                return [list(struct.unpack('<ii',bytes.fromhex(i['raw']))) for i in result['vectors'][field]['items']]
            origins,phases = pairs('0x40'),pairs('0x58')
            expected_origins,expected_phases = expected_vectors(origin,3)
            assert origins == expected_origins and phases == expected_phases
            dimensions = [[w,h]] + [[i['plane_from_slot']['w'],i['plane_from_slot']['h']] for i in result['vectors']['0x10']['items'][1:]]
            for level in range(1,3):
                assert dimensions[level] == [dimensions[level-1][axis]//2+1+phases[level][axis] for axis in [0,1]]
            uc = vm.create_vm()
            sp = vm.STACK + 0xe000
            uc.reg_write(UC_ARM64_REG_SP, sp)
            uc.mem_write(sp + 0x148, struct.pack('<ii',*origin))
            for register,value in [(UC_ARM64_REG_W22,w),(UC_ARM64_REG_W23,h),
                    (UC_ARM64_REG_W26,(~w)&0xffffffff),(UC_ARM64_REG_W27,(~h)&0xffffffff)]:
                uc.reg_write(register,value)
            uc.emu_start(0x321228,0x32128c,count=1000)
            assert uc.reg_read(UC_ARM64_REG_PC)==0x32128c
            footprint = [uc.reg_read(UC_ARM64_REG_W22),uc.reg_read(UC_ARM64_REG_W21)]
            aligned = [struct.unpack('<i',struct.pack('<I',uc.reg_read(register)))[0] for register in [UC_ARM64_REG_W8,UC_ARM64_REG_W9]]
            assert footprint==dimensions[1] and aligned==origins[1]
            cases.append({'source_size':[w,h],'base_origin':origin,'world_origins':origins,
                'phase_origins':phases,'plane_dimensions':dimensions,'builder_returned':True,
                'parent_chroma_footprint_block':footprint,'parent_aligned_chroma_origin_block':aligned,
                'invalid_accesses':0,'exact_origin_model':True})
    report = {'elf_sha256':'878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1',
        'builder_entry':'0x3297ec','base_probe_sha256':hashlib.sha256(BASE.read_bytes()).hexdigest(),
        'whole_builder_calls':len(cases),'parent_chroma_straightline_cases':len(cases),
        'all_origin_vectors_exact':True,'cases':cases}
    HERE.joinpath('source-origin-builder-join.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='cases'},indent=2))

if __name__=='__main__':main()
