from pathlib import Path
import sys
from elftools.elf.elffile import ELFFile
from capstone import *
from capstone.arm64 import *
p=sys.argv[1] if len(sys.argv)>1 else str(Path(__file__).resolve().parents[3]/'native/liblightcycle.so')
with open(p,'rb') as f:
 e=ELFFile(f); text=e.get_section_by_name('.text'); base=text['sh_addr']; data=text.data()
 md=Cs(CS_ARCH_ARM64,CS_MODE_ARM); md.detail=True
 print('TEXT',hex(base),hex(len(data)))
 targets={0x331344,0x331118,0x331954,0x3315f8,0x331690,0x3317bc,0x331b54,0x331c38}
 for off in range(0,len(data)-4,4):
  ins=next(md.disasm(data[off:off+4],base+off,1),None)
  if ins and ins.mnemonic=='bl' and ins.operands and ins.operands[0].type==ARM64_OP_IMM and ins.operands[0].imm in targets:
   addr=base+off; print('\nXREF',hex(addr),'->',hex(ins.operands[0].imm))
   s=max(0,off-48); en=min(len(data),off+56)
   for x in md.disasm(data[s:en],base+s): print(f'{x.address:08x}: {x.mnemonic:8s} {x.op_str}')
 for start,end in [(0x331200,0x3315a0),(0x331000,0x331200),(0x331900,0x331a20)]:
  print('\nFUNC WINDOW',hex(start),hex(end))
  s=start-base; en=end-base
  for x in md.disasm(data[s:en],start): print(f'{x.address:08x}: {x.mnemonic:8s} {x.op_str}')
