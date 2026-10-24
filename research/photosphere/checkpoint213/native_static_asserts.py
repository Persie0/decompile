#!/usr/bin/env python3
"""Retain bounded instruction assertions establishing the renderer state handoff."""
import hashlib,json
from pathlib import Path
from elftools.elf.elffile import ELFFile
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from runtime import ROOT,SHA

def main():
    path=ROOT/'research/native/liblightcycle.so';assert hashlib.sha256(path.read_bytes()).hexdigest()==SHA
    with path.open('rb') as f:
        elf=ELFFile(f);segments=[(s['p_vaddr'],s.data()) for s in elf.iter_segments() if s['p_type']=='PT_LOAD']
    checks=[
        (0x31cabc,'bl','#0x33f3e0'),(0x31cac0,'ldr','w1, [x20, #0x30]'),
        (0x31cac4,'mov','x21, x0'),(0x31cae4,'bl','#0x31f140'),
        (0x31caf0,'mov','x1, x0'),(0x31cafc,'mov','x0, x21'),
        (0x31cb08,'bl','#0x31cc5c'),(0x31cc8c,'mov','x21, x0'),
        (0x31cc90,'mov','x20, x1'),(0x31ccc8,'stp','x20, x21, [x0, #0x10]'),
        (0x31eccc,'ldp','x0, x3, [x21, #0x10]'),(0x31ece8,'ldr','x8, [x8, #0x20]'),
        (0x33f414,'str','x19, [x0, #0x10]'),(0x33f41c,'stp','x9, x20, [x0]'),
        (0x33f5a4,'ldr','x0, [x21, #0x10]'),(0x33f5bc,'ldr','x8, [x8, #0x88]'),
        (0x33f5d0,'ldr','x0, [x21, #8]'),(0x33f5e4,'ldr','x8, [x8, #0x98]'),
        (0x320200,'sdiv','w8, w8, w9'),(0x33805c,'fcvtms','w8, s0'),
        (0x338060,'fcvtms','w9, s1')]
    for address,mnemonic,operands in checks:
        base,data=next((base,data) for base,data in segments if base<=address<base+len(data))
        instruction=next(Cs(CS_ARCH_ARM64,CS_MODE_ARM).disasm(data[address-base:address-base+4],address))
        assert (instruction.mnemonic,instruction.op_str)==(mnemonic,operands),(hex(address),instruction.mnemonic,instruction.op_str)
    result=dict(elf_sha256=SHA,assertions=len(checks),state={'0x10':'blender','0x18':'DirectPixelMapper'},direct_mapper={'0x08':'source rosette','0x10':'output camera'},addresses=[hex(a) for a,_,_ in checks])
    Path(__file__).with_name('native-static-results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))
if __name__=='__main__':main()
