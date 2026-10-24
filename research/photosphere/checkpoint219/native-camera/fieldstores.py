from pathlib import Path
import sys
from elftools.elf.elffile import ELFFile
from capstone import *
from capstone.arm64 import *
p=sys.argv[1] if len(sys.argv)>1 else str(Path(__file__).resolve().parents[3]/'native/liblightcycle.so'); md=Cs(CS_ARCH_ARM64,CS_MODE_ARM);md.detail=True
with open(p,'rb') as f:
 e=ELFFile(f); s=e.get_section_by_name('.text'); b=s['sh_addr']; d=s.data()
 for i in md.disasm(d,b):
  if i.mnemonic.startswith('str'):
   for op in i.operands:
    if op.type==ARM64_OP_MEM and op.mem.disp==0x30:
     print(f'{i.address:08x}: {i.mnemonic} {i.op_str}')
