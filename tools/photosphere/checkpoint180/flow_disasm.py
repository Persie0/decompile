#!/usr/bin/env python3
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
from capstone.arm64 import *
import hashlib
P='research/native/liblightcycle.so'
assert hashlib.sha256(open(P,'rb').read()).hexdigest()=='878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1'
with open(P,'rb') as f:
 e=ELFFile(f); t=e.get_section_by_name('.text'); data=t.data(); base=t['sh_addr']
 md=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN); md.detail=True
 for start,end in [(0xfdcc0,0xfde60),(0xff1c8,0xff638)]:
  print(f'\n### {start:#x}-{end:#x}')
  for i in md.disasm(data[start-base:end-base],start): print(f'{i.address:08x}: {i.mnemonic:8} {i.op_str}')
