#!/usr/bin/env python3
"""Execute original GCam ARM64 Ceres 3-instruction Schur solver classifier.

This runs only original 0x1ba858/5c/60 instructions. It neither executes
the whole Ceres preprocessor nor a device capture, and never calls libc RNG.
"""
import argparse
import hashlib
import json
from pathlib import Path

ORIGINAL_SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0x1ba858
EXIT=0x1ba864
INPUTS=[
    ("zero",0),("one",1),("two",2),
    ("schur_low",3),("schur_middle",4),("schur_high",5),
    ("six",6),("seven",7),("eight",8),
    ("minus_one_u32",0xffffffff),
    ("large_bit",0x80000000),
    ("large_unsigned",0x7fffffff),
]


def main():
    p=argparse.ArgumentParser()
    p.add_argument("original_so",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint304-original-native-ceres-schur-type.json"))
    args=p.parse_args()
    b=args.original_so.read_bytes()
    assert hashlib.sha256(b).hexdigest()==ORIGINAL_SHA
    from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
    from unicorn.arm64_const import UC_ARM64_REG_W0,UC_ARM64_REG_PC,UC_ARM64_REG_X19
    rows=[]
    for name,input_w0 in INPUTS:
        vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
        vm.mem_map(0x1ba000,0x1000)
        vm.mem_write(ENTRY,b[ENTRY:EXIT])
        trace=[]
        vm.hook_add(UC_HOOK_CODE,lambda uc,pc,sz,ud:trace.append(pc))
        vm.reg_write(UC_ARM64_REG_W0,input_w0)
        vm.emu_start(ENTRY,EXIT,timeout=1_000_000,count=5)
        assert vm.reg_read(UC_ARM64_REG_PC)==EXIT,(name,trace)
        assert trace==[ENTRY,ENTRY+4,ENTRY+8],(name,trace)
        result=vm.reg_read(UC_ARM64_REG_W0)
        assert result in (0,1)
        assert result==int(3<=input_w0<=5),(name,input_w0,result)
        # Execute the ORIGINAL 0x1adb7c..8c TrustRegionPreprocessor gate
        # against a controlled object+0xe8 solver-type word. The BL executes
        # the original 0x1ba858 helper, and original tbz decides which
        # successor address is reached. Neither successor body is executed.
        gate=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
        gate.mem_map(0x1a0000,0x20000)
        gate.mem_map(0x200000,0x1000)
        gate.mem_write(0x1adb7c,b[0x1adb7c:0x1adb90])
        gate.mem_write(ENTRY,b[ENTRY:EXIT+4])  # original helper includes RET
        gate.mem_write(0x2000e8,input_w0.to_bytes(4,"little"))
        gate.reg_write(UC_ARM64_REG_X19,0x200000)
        branch_pcs=[]
        gate.hook_add(UC_HOOK_CODE,lambda uc,pc,sz,ud:branch_pcs.append(pc))
        successor=0x1adb90 if result else 0x1adbb8
        gate.emu_start(0x1adb7c,successor,timeout=1_000_000,count=18)
        assert gate.reg_read(UC_ARM64_REG_PC)==successor,(name,branch_pcs)
        expected_gate_pcs=[
            0x1adb7c,0x1adb80,ENTRY,ENTRY+4,ENTRY+8,EXIT,
            0x1adb84,0x1adb88,0x1adb8c
        ]
        assert branch_pcs==expected_gate_pcs,(name,branch_pcs)
        rows.append({
            "name":name,
            "input_w0_u32":input_w0,
            "original_schur_predicate_w0":result,
            "original_executed_pcs":[hex(x) for x in trace],
            "original_preprocessor_gate_entry":"0x1adb7c",
            "original_preprocessor_next_pc":hex(successor),
            "original_preprocessor_gate_pcs":[hex(x) for x in branch_pcs],
        })
    report={
        "checkpoint":304,
        "original_preprocessor_gate_executed":True,
        "original_preprocessor_next_branches_executed":False,
        "original_elf_sha256":ORIGINAL_SHA,
        "original_entry":"0x1ba858",
        "original_end_before_ret":"0x1ba864",
        "original_native_case_count":len(rows),
        "cases":rows,
        "ceres_preprocessor_branches_executed":True,
        "original_rand_or_srand_executed":False,
        "original_device_ceres_solver_configuration_observed":False,
    }
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT304_ORIGINAL_NATIVE_SCHUR_CASES",[(r["name"],r["input_w0_u32"],r["original_schur_predicate_w0"]) for r in rows])
    print("CHECKPOINT304_ORIGINAL_NATIVE_SCHUR_VERIFIED",len(rows))
    print("CHECKPOINT304_ORIGINAL_PREPROCESSOR_GATE_VERIFIED",len(rows))


if __name__=="__main__":
    main()
