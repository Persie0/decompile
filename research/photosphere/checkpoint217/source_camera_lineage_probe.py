#!/usr/bin/env python3
"""Fresh native builder -> camera clones -> session +0x58 static lineage.

Runtime executes the real LinearCamera clone up to its initializer handoff;
only that initializer is intercepted. No clone pixel/intrinsic equality claim.
"""
from pathlib import Path
import json,struct,sys,math
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'research/photosphere/checkpoint211'))
from native_worker_probe import VM,SHA,REGS
from unicorn.arm64_const import UC_ARM64_REG_S0
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM

if __name__=='__main__':
    vm=VM();md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    assert vm.u64(0x3fd408+0x10)==0x10f0fc
    assert vm.u64(0x40d540+0x10)==0x3315f8
    ranges=[(0x10f014,0x1c),(0x10f114,0x30),(0x10f200,0x28),(0x10f32c,0xa4),(0x11a204,0x2c),(0x11a290,0x10),(0x11bec0,0x18),(0x3315f8,0x98)]
    instructions=[dict(address=hex(i.address),mnemonic=i.mnemonic,operands=i.op_str) for a,n in ranges for i in md.disasm(vm.uc.mem_read(a,n),a)]
    observations=[]
    for degrees,width,height in [(62,1600,1200),(50,320,240),(91,3000,4000)]:
        v=VM();obj=v.alloc(0x38);raw=bytearray(0x38);struct.pack_into('<Q',raw,0,0x40d540)
        stored=struct.unpack('<f',struct.pack('<f',math.radians(degrees)))[0]
        struct.pack_into('<f',raw,8,stored);struct.pack_into('<ii',raw,0x24,width,height);v.uc.mem_write(obj,bytes(raw))
        captured={}
        def initializer(x):
            captured.update(object=hex(x.uc.reg_read(REGS[0])),degrees_bits=x.uc.reg_read(UC_ARM64_REG_S0),width=x.uc.reg_read(REGS[1]),height=x.uc.reg_read(REGS[2]))
            x.ret(x.uc.reg_read(REGS[0]))
        v.overrides[0x331118]=initializer
        clone=v.call(0x3315f8,obj)
        coefficient=struct.unpack('<d',v.uc.mem_read(0x618d0,8))[0]
        expected=struct.unpack('<I',struct.pack('<f',float(stored)*coefficient))[0]
        assert captured['degrees_bits']==expected and captured['width']==width and captured['height']==height
        assert clone!=obj and v.u64(clone)==0x40d540 and v.u64(clone+0x30)==0
        observations.append(dict(source_degrees=degrees,stored_radians_bits=struct.unpack('<I',struct.pack('<f',stored))[0],degree_multiplier=coefficient,initializer=captured,clone_vptr='0x40d540',null_correction=True))
    data=dict(elf_sha256=SHA,constructor_entry_correction=dict(previous='0x11a214',actual='0x11a204',previous_address_is='register-save instruction inside the same prologue'),lineage=['fresh Init constructs builder LinearCamera at +0x10','builder virtual +0x10 clones it at 0x10f140','first clone becomes factory 0x10f310 argument 4','factory stores +0x10 and clones it again at 0x10f3a4','second clone becomes 0x11a204 argument 3 at 0x10f3c4/cc','constructor stores that pointer at session +0x58','AddImage loads session +0x58 and calls resize virtual +0x70'],scope='Static fresh-builder subtype/derivation joins; runtime clone-to-initializer handoff only. Device calibration, later corrections and pixel equivalence remain unproved.',clone_warning='Native clone reconstructs from stored radians converted to degrees with a double multiplier and rounded to float; it does not copy arbitrary fx/fy/cx/cy fields verbatim. Non-null correction objects are cloned separately.',instructions=instructions,clone_initializer_observations=observations)
    Path(__file__).with_name('source-camera-lineage.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(dict(static_instructions=len(instructions),clone_cases=len(observations),constructor_entry='0x11a204',lineage_closed_for='fresh native builder branch',clone_pixels_proved=False)))
