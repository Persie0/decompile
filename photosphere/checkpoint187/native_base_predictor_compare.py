#!/usr/bin/env python3
"""Compare native base predictor (u8) and later reducer (i16 in 0..255)."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'research/photosphere/checkpoint186'))
sys.path.insert(0,str(ROOT/'research/photosphere/checkpoint187'))
from native_color_reduce import SHA256, run as run_i16
from native_base_predictor import run as run_u8
from elftools.elf.elffile import ELFFile
ELF=ROOT/'research/native/liblightcycle.so'
def main():
    assert hashlib.sha256(ELF.read_bytes()).hexdigest()==SHA256
    dims=[3,4,5,6,7,8,9,15,16,17,32,33,34]
    results=[]
    for w in dims:
        for h in dims:
            src=[[(x*47+y*71+x*y*13+19)%256 for x in range(w)] for y in range(h)]
            base=run_u8(w,h,source_values=src,include_pixels=True)
            later=run_i16(w,h,include_pixels=True,source_values=src)
            assert base['destination_pixels_i16']==later['destination_pixels'],(w,h,base,later)
            assert base['emulation_completed'] and base['return_pc']=='0x70000000'
            assert (base['constructor_intercept_count'],base['destructor_intercept_count'])==(1,2)
            assert later['emulation_completed'] and later['return_pc']=='0x70000000'
            assert (later['constructor_intercept_count'],later['destructor_intercept_count'])==(1,2)
            results.append({'source_size':[w,h],'destination_size':base['destination_size'],
                'same_input_u8_vs_i16':True,'base_predictor_destination_sha256':base['destination_sha256'],
                'higher_reducer_destination_sha256':later['destination_sha256'],
                'base_return_pc':base['return_pc'],'higher_return_pc':later['return_pc'],
                'base_hook_counts':[base['constructor_intercept_count'],base['destructor_intercept_count']],
                'higher_hook_counts':[later['constructor_intercept_count'],later['destructor_intercept_count']],
                'base_output_padding_preserved':base['destination_padding_preserved'],
                'higher_output_padding_preserved':later['destination_padding_preserved']})
    print(json.dumps({'elf_sha256':SHA256,'base_function':'0x3a3d48','higher_function':'0x3a4740',
        'case_count':len(results),'input_domain':'same byte values 0..255, represented as u8 to base predictor and signed i16 to higher reducer',
        'all_output_pixels_equal':True,'all_padding_preserved':all(r['base_output_padding_preserved'] and r['higher_output_padding_preserved'] for r in results),
        'results':results},indent=2))
if __name__=='__main__': main()
