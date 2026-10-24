#!/usr/bin/env python3
"""Bounded direct-BL references around the unresolved live source-camera join."""
from pathlib import Path
import hashlib,json,struct
from elftools.elf.elffile import ELFFile
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
ROOT=Path(__file__).resolve().parents[3]

if __name__=='__main__':
    p=ROOT/'research/native/liblightcycle.so';md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    targets={0x10efd0:[],0x11a204:[],0x11a214:[],0x331344:[]}
    with p.open('rb') as f:
        elf=ELFFile(f);segments=[(s['p_vaddr'],s.data()) for s in elf.iter_segments() if s['p_type']=='PT_LOAD' and s['p_flags']&1]
        symbols=[dict(name=s.name,address=hex(s['st_value'])) for sec in elf.iter_sections() if sec['sh_type']=='SHT_DYNSYM' for s in sec.iter_symbols() if 'LightCycleNative' in s.name and any(n in s.name for n in ['_Init','_CreateNewStitchingSession','_AddImage'])]
    for start,data in segments:
        for offset in range(0,len(data)-3,4):
            word=struct.unpack_from('<I',data,offset)[0]
            if word & 0xfc000000 != 0x94000000:continue
            immediate=word & 0x3ffffff
            if immediate & 0x2000000:immediate-=0x4000000
            target=start+offset+immediate*4
            if target not in targets:continue
            lo=max(0,offset-64)
            targets[target].append(dict(call=hex(start+offset),instructions=[f'0x{k.address:x}: {k.mnemonic} {k.op_str}' for k in md.disasm(data[lo:offset+20],start+lo)]))
    out=dict(elf_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),scope='Fixed-width AArch64 direct BL references in executable segments; indirect virtual/JNI/data references are not enumerated and code/data distinction is reviewed per call window.',scanner_correction='An initial linear Capstone pass stopped at embedded data and returned zero references. No zero-reference conclusion is retained; this fixed-width decoder scans each aligned instruction word.',targets={hex(k):v for k,v in targets.items()},exported_symbols=symbols)
    Path(__file__).with_name('source-camera-direct-xrefs.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out))
