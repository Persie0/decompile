"""Storage-only services for hash-pinned native entry probes; no camera replacement.

Checkpoint209/188 retain the ELF loader and allocator. This adds defined data
relocations and bit-depth-aware image allocation, as used by checkpoint211.
"""
from pathlib import Path
import struct,sys
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'research/photosphere/checkpoint209'))
from native_canvas_output_fixtures import VM as BaseVM,SHA,fnv
from elftools.elf.elffile import ELFFile
from unicorn.arm64_const import *
REGS=[UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X3,
      UC_ARM64_REG_X4,UC_ARM64_REG_X5,UC_ARM64_REG_X6,UC_ARM64_REG_X7]
class VM(BaseVM):
    def __init__(self):
        super().__init__()
        with (ROOT/'research/native/liblightcycle.so').open('rb') as f:
            elf=ELFFile(f)
            for section in elf.iter_sections():
                if section['sh_type']!='SHT_RELA':continue
                symbols=elf.get_section(section['sh_link'])
                for r in section.iter_relocations():
                    if r['r_info_type'] not in (1025,1026):continue
                    symbol=symbols.get_symbol(r['r_info_sym'])
                    if symbol['st_shndx']!='SHN_UNDEF':
                        self.uc.mem_write(r['r_offset'],struct.pack('<Q',symbol['st_value']+r['r_addend']))
        self.ns['IMAGE']=0x70000f00
        def image(v):
            w,h,ch,bits,target=[v.uc.reg_read(r) for r in REGS[:5]]
            bpp={8:1,32:4,0x80000010:2}[bits];stride=w*ch*bpp
            data=v.alloc(stride*h);desc=v.alloc(0x30)
            v.uc.mem_write(data,bytes([0xa7])*(stride*h))
            v.uc.mem_write(desc,v.ns['desc'](data,w,h,stride,bpp))
            v.uc.mem_write(desc+16,struct.pack('<I',ch));v.uc.mem_write(desc+24,struct.pack('<I',bits))
            v.uc.mem_write(target,struct.pack('<Q',desc));v.ret(1)
        self.overrides[0xf0b28]=image
        def fatal(v):raise RuntimeError('native assertion at LR '+hex(v.uc.reg_read(UC_ARM64_REG_X30)))
        self.overrides[0x3b7378]=fatal;self.overrides[0x3b7370]=fatal
    def rgb(self,w,h,pixels,padding):
        stride=w*3+padding;raw=bytearray([0xe3]*(stride*h))
        for y in range(h):raw[y*stride:y*stride+w*3]=bytes(pixels[y*w*3:(y+1)*w*3])
        p=self.byte_plane(w,h,raw,stride);d=self.u64(p['wrap']+8)
        self.uc.mem_write(d+16,struct.pack('<I',3));self.uc.mem_write(d+24,struct.pack('<I',8))
        return p,bytes(raw)
