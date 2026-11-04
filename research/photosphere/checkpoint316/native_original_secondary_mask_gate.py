#!/usr/bin/env python3
"""Checkpoint316: execute the ORIGINAL ARM64 secondary-line pixel mask gate.

Source region 0x314230..0x314258, before the second original
0x314294 call to 0x3145c8. Only the RAM inputs are synthetic; every
executed instruction is the original SHA-pinned GCam machine code.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, Uc
from unicorn.arm64_const import (
    UC_ARM64_REG_SP, UC_ARM64_REG_X24, UC_ARM64_REG_X19,
    UC_ARM64_REG_X21, UC_ARM64_REG_W9,
)

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0x314230
ACCEPT=0x314258
REJECT=0x314218
MASK_COMPARE=0x314250
MASK_BRANCH=0x314254
TARGET=0x3145C8
PINS={
    0x314230:("add","x24, x29, x20, lsl #3"),
    0x314234:("ldr","x9, [sp, #0x158]"),
    0x314238:("ldpsw","x19, x8, [x24]"),
    0x31423c:("ldr","x10, [x9]"),
    0x314240:("ldrsw","x9, [x9, #0x14]"),
    0x314244:("nop",""),
    0x314248:("madd","x21, x9, x8, x10"),
    0x31424c:("ldrb","w9, [x21, x19]"),
    0x314250:("cmp","w9, #0x96"),
    0x314254:("b.ne","#0x314218"),
}
# A matrix of byte values, coordinates and signed-stride values. Negative
# x/y select locations inside the mapped, padded synthetic mask allocation.
CASES=[
    ("accepted_origin",0,0,150,16),
    ("rejected_200",0,0,200,16),
    ("rejected_0",0,0,0,16),
    ("rejected_149",0,0,149,16),
    ("rejected_151",0,0,151,16),
    ("rejected_255",0,0,255,16),
    ("accepted_positive_xy",3,2,150,16),
    ("rejected_positive_xy",3,2,200,16),
    ("accepted_negative_x",-3,2,150,16),
    ("rejected_negative_x",-3,2,149,16),
    ("accepted_negative_y",3,-2,150,16),
    ("rejected_negative_y",3,-2,0,16),
    ("accepted_negative_xy",-3,-2,150,16),
    ("rejected_negative_xy",-3,-2,255,16),
    ("accepted_custom_stride",2,3,150,31),
    ("rejected_custom_stride",2,3,200,31),
    ("accepted_negative_stride",2,-3,150,-31),
    ("rejected_negative_stride",2,-3,0,-31),
]

def run_case(elf,scenario):
    (name,x,y,mask_byte,stride)=scenario
    vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    vm.mem_map(0x314000,0x2000)
    vm.mem_write(0x314000,elf[0x314000:0x316000])
    vm.mem_map(0x210000,0x1000)
    vm.mem_map(0x240000,0x1000)
    vm.mem_map(0x250000,0x2000)
    vm.mem_map(0x300000,0x4000)
    sp=0x250800
    pair_base=0x210100
    coordinate_index=0
    mask_base=0x301000
    mask_addr=mask_base+y*stride+x
    assert 0x300000<=mask_addr<0x304000
    vm.mem_write(pair_base,struct.pack("<ii",x,y))
    vm.mem_write(0x240000,struct.pack("<Q",mask_base)+bytes(12)+struct.pack("<i",stride))
    vm.mem_write(sp+0x158,struct.pack("<Q",0x240000))
    vm.mem_write(mask_addr,bytes([mask_byte]))
    vm.reg_write(UC_ARM64_REG_SP,sp)
    # Original 0x314230 derives x24 from x29 + x20<<3. Exercise this
    # original instruction, not just a pre-supplied x24.
    vm.reg_write(UC_ARM64_REG_X24,0xdeadbeef)
    from unicorn.arm64_const import UC_ARM64_REG_X29, UC_ARM64_REG_X20
    vm.reg_write(UC_ARM64_REG_X29,pair_base)
    vm.reg_write(UC_ARM64_REG_X20,coordinate_index)
    pcs=[]
    observed={}
    def hook(uc,pc,size,_):
        pcs.append(pc)
        if pc==MASK_COMPARE:
            observed["loaded_mask"]=uc.reg_read(UC_ARM64_REG_W9)
            observed["signed_x"]=uc.reg_read(UC_ARM64_REG_X19)
            observed["row_base"]=uc.reg_read(UC_ARM64_REG_X21)
            observed["selected_address"]=observed["row_base"]+x
        if pc in (ACCEPT,REJECT):
            observed["exit_pc"]=pc
            uc.emu_stop()
    vm.hook_add(UC_HOOK_CODE,hook)
    vm.emu_start(ENTRY,0x316000,timeout=1000000,count=40)
    assert pcs[-1] in (ACCEPT,REJECT),(name,pcs)
    assert observed["loaded_mask"]==mask_byte,(name,observed)
    assert observed["signed_x"]==x % (1<<64),(name,observed)
    assert observed["row_base"]==mask_base+y*stride,(name,observed)
    assert observed["selected_address"]==mask_addr,(name,observed)
    assert observed["exit_pc"]==(ACCEPT if mask_byte==150 else REJECT)
    assert pcs[:-1]==list(range(ENTRY,MASK_BRANCH+4,4)),(name,pcs)
    return {
        "name":name,
        "x_i32":x,
        "y_i32":y,
        "signed_stride_i32":stride,
        "mask_byte":mask_byte,
        "original_loaded_mask":observed["loaded_mask"],
        "original_w19_x_signed":x,
        "original_row_address_delta":y*stride,
        "original_selected_address_delta":y*stride+x,
        "original_branch_pc":hex(MASK_BRANCH),
        "original_exit_pc":hex(observed["exit_pc"]),
        "original_source_instruction_pcs":[hex(v) for v in pcs],
        "original_arm64_instructions_executed":True,
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("elf",type=Path)
    ap.add_argument("--output",type=Path,default=Path("checkpoint316-original-secondary-mask-gate.json"))
    args=ap.parse_args()
    original=args.elf.read_bytes()
    assert hashlib.sha256(original).hexdigest()==SHA
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,expected in PINS.items():
        decoded=list(cs.disasm(original[pc:pc+4],pc))
        assert len(decoded)==1,(hex(pc),decoded)
        actual=(decoded[0].mnemonic,decoded[0].op_str)
        assert actual==expected,(hex(pc),actual,expected)
    rows=[run_case(original,case) for case in CASES]
    report={
        "checkpoint":316,
        "original_elf_sha256":SHA,
        "original_caller_pc":hex(0x314294),
        "original_required_mask_byte":150,
        "original_mask_compare_pc":hex(MASK_COMPARE),
        "original_mask_branch_pc":hex(MASK_BRANCH),
        "original_mask_accept_path":hex(ACCEPT),
        "original_mask_reject_path":hex(REJECT),
        "original_direct_helper_target":hex(TARGET),
        "original_exact_opcode_pins":len(PINS),
        "original_fixture_count":len(rows),
        "original_native_bounded_gate_executed":True,
        "original_downstream_geometry_executed":False,
        "original_android_device_execution":False,
        "cases":rows,
    }
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT316_ORIGINAL_SECONDARY_MASK_PASS",
          len(rows),sum(r["mask_byte"]==150 for r in rows),len(PINS))
if __name__=="__main__":
    main()
