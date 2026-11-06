#!/usr/bin/env python3
"""Checkpoint331 original GlobalFocalLength dispatch ABI source execution.

Run unmodified original ARM64 0x122fcc through the original indirect
optimizer call 0x123020 and stop at 0x123024 after a deliberately
synthetic solver method returns. The real Ceres solve and the wrapper's
post-call cleanup/return are NOT executed. This confirms argument
identity and that the virtual result has not yet been low-bit masked.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X3,
    UC_ARM64_REG_X4,UC_ARM64_REG_X30,UC_ARM64_REG_SP,
)
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0x122fcc
SOLVER_VCALL=0x123020
AFTER_SOLVER=0x123024
MODEL_VCALL_STUB=0x230100
SOLVER_STUB=0x230200
ESTIMATOR=0x241000
MODEL_PROVIDER=0x242000
MODEL_VTABLE=0x243000
MODEL_RESULT=0x244000
ADJUSTER=0x245000
ADJUSTER_VTABLE=0x246000
OPTIONS=0x247000
ROSETTE=0x248000
SP=0x250800
RET=bytes.fromhex("c0035fd6")
STATUSES=[0,1,2,3,0x80000000,0x80000001,0xffffffff,0x12345678]

def run_case(binary,status,rosette_offset=0):
    vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    vm.mem_map(0x122000,0x2000)
    vm.mem_write(0x122000,binary[0x122000:0x124000])
    vm.mem_map(0x230000,0x1000)
    vm.mem_write(MODEL_VCALL_STUB,RET)
    vm.mem_write(SOLVER_STUB,RET)
    vm.mem_map(0x240000,0x10000)
    vm.mem_map(0x250000,0x2000)
    vm.mem_write(ESTIMATOR+0x68,struct.pack("<Q",MODEL_PROVIDER))
    vm.mem_write(ESTIMATOR+0x70,struct.pack("<Q",ROSETTE+rosette_offset))
    vm.mem_write(MODEL_PROVIDER,struct.pack("<Q",MODEL_VTABLE))
    vm.mem_write(MODEL_VTABLE+0x10,struct.pack("<Q",MODEL_VCALL_STUB))
    vm.mem_write(ADJUSTER,struct.pack("<Q",ADJUSTER_VTABLE))
    vm.mem_write(ADJUSTER_VTABLE+0x18,struct.pack("<Q",SOLVER_STUB))
    vm.reg_write(UC_ARM64_REG_X0,ESTIMATOR)
    vm.reg_write(UC_ARM64_REG_X1,ADJUSTER)
    vm.reg_write(UC_ARM64_REG_X2,OPTIONS)
    vm.reg_write(UC_ARM64_REG_SP,SP)
    vm.reg_write(UC_ARM64_REG_X30,0x230800)
    pcs=[]
    calls=[]
    captured={}
    def hook(u,pc,size,ud):
        pcs.append(pc)
        if pc==MODEL_VCALL_STUB:
            calls.append("model_provider_virtual_0x10")
            u.reg_write(UC_ARM64_REG_X0,MODEL_RESULT)
        elif pc==SOLVER_VCALL:
            captured.update({
                "original_solver_x0":u.reg_read(UC_ARM64_REG_X0),
                "original_solver_x1":u.reg_read(UC_ARM64_REG_X1),
                "original_solver_x2":u.reg_read(UC_ARM64_REG_X2),
                "original_solver_x3":u.reg_read(UC_ARM64_REG_X3),
                "original_solver_x4":u.reg_read(UC_ARM64_REG_X4),
            })
        elif pc==SOLVER_STUB:
            calls.append("synthetic_adjuster_virtual_0x18")
            u.reg_write(UC_ARM64_REG_X0,status)
        elif pc==AFTER_SOLVER:
            captured["original_raw_solver_w0"] = u.reg_read(UC_ARM64_REG_X0) & 0xffffffff
            u.emu_stop()
    vm.hook_add(UC_HOOK_CODE,hook)
    vm.emu_start(ENTRY,AFTER_SOLVER+4,timeout=1000000,count=120)
    assert pcs[0]==ENTRY and pcs[-1]==AFTER_SOLVER,(status,pcs)
    expected={
        "original_solver_x0":ADJUSTER,
        "original_solver_x1":ESTIMATOR+0xf8,
        "original_solver_x2":OPTIONS,
        "original_solver_x3":MODEL_RESULT,
        "original_solver_x4":ROSETTE+rosette_offset,
        "original_raw_solver_w0":status,
    }
    assert captured==expected,(status,captured,expected)
    assert calls==["model_provider_virtual_0x10","synthetic_adjuster_virtual_0x18"],(status,calls)
    assert vm.reg_read(UC_ARM64_REG_SP)==SP-0x130, "wrapper has not returned; stack frame remains active"
    return {
        "virtual_adjuster_status_return_u32":status,
        "native_rosette_pointer":hex(ROSETTE+rosette_offset),
        "original_before_solver_call_abi":{k:hex(v) for k,v in captured.items() if k!="original_raw_solver_w0"},
        "original_raw_solver_w0":captured["original_raw_solver_w0"],
        "original_exit_pc":hex(pcs[-1]),
        "original_executed_instruction_count":len(pcs),
        "external_abi_stubs":calls,
    }


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("elf",type=Path)
    ap.add_argument("--output",type=Path,default=Path("checkpoint331-original-dispatch.json"))
    a=ap.parse_args()
    data=a.elf.read_bytes()
    assert hashlib.sha256(data).hexdigest()==SHA
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pins={
      0x122fcc:("sub","sp, sp, #0x130"),
      0x122fe4:("mov","x22, x0"),
      0x122fe8:("ldr","x0, [x0, #0x68]"),
      0x122ffc:("blr","x8"),
      0x123008:("ldr","x4, [x22, #0x70]"),
      0x12300c:("add","x1, x22, #0xf8"),
      0x123014:("mov","x2, x20"),
      0x123018:("ldr","x8, [x8, #0x18]"),
      0x123020:("blr","x8"),
    }
    for pc,exp in pins.items():
        row=list(cs.disasm(data[pc:pc+4],pc))
        assert len(row)==1 and (row[0].mnemonic,row[0].op_str)==exp,(hex(pc),exp,row)
    cases=[run_case(data,status,0 if n%2==0 else 0x100) for n,status in enumerate(STATUSES)]
    report={
        "checkpoint":331,
        "elf_sha256":SHA,
        "oracle_bounded_original_wrapper_executed":True,
        "original_numerical_adjuster_executed":False,
        "original_full_wrapper_return_executed":False,
        "opcode_pins":len(pins),
        "cases":cases,
    }
    a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    for row in cases:
        print("CHECKPOINT331_DISPATCH_CASE_PASS",hex(row["virtual_adjuster_status_return_u32"]),row["native_rosette_pointer"],row["original_exit_pc"])
    print("CHECKPOINT331_ORIGINAL_DISPATCH_PASS",len(cases),len(pins))


if __name__=="__main__":
    main()
