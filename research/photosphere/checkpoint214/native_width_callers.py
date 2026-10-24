#!/usr/bin/env python3
"""Bounded static assertions for full and cropped output-width consumers."""
from pathlib import Path
import hashlib,json
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from elftools.elf.elffile import ELFFile
ROOT=Path(__file__).resolve().parents[3]
SHA='878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1'
checks=[(0x31d770,'ldr','x0, [x21, #0x10]'),(0x31d780,'ldr','x8, [x8, #0x38]'),
 (0x31d7b8,'bl','#0x340314'),(0x31d7c0,'sdiv','w8, w22, w26'),(0x31d7c8,'mul','w22, w8, w26'),
 (0x31e55c,'cbz','w27, #0x31e60c'),(0x31e57c,'tbz','w0, #0, #0x31e60c'),
 (0x31e588,'ldr','x8, [x8, #0x38]'),(0x31e5a4,'sdiv','w9, w8, w0'),
 (0x31e5c0,'mul','w9, w9, w0'),(0x31e608,'str','x9, [x19]')]
if __name__=='__main__':
 p=ROOT/'research/native/liblightcycle.so';assert hashlib.sha256(p.read_bytes()).hexdigest()==SHA
 with p.open('rb') as f:
  elf=ELFFile(f);segments=[(s['p_vaddr'],s.data()) for s in elf.iter_segments() if s['p_type']=='PT_LOAD']
 for address,mnemonic,operands in checks:
  base,data=next((base,data) for base,data in segments if base<=address<base+len(data))
  i=next(Cs(CS_ARCH_ARM64,CS_MODE_ARM).disasm(data[address-base:address-base+4],address))
  assert (i.mnemonic,i.op_str)==(mnemonic,operands),(hex(address),i.mnemonic,i.op_str)
 result=dict(elf_sha256=SHA,assertions=len(checks),full_caller='0x31d3dc',crop_caller='0x31df08',scope='Both consumers use processor+0x38; cropped alignment is gated by full horizontal extent and wrapping mode. No native seam mask is substituted into production.')
 Path(__file__).with_name('native-width-callers.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
