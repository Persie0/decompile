#!/usr/bin/env python3
"""Execute original GCam ARM64 geometry-entry two-parameter diagnostics.

Source ELF sha256 pinned. Only 0x31399c..0x3139bc executes unmodified;
hook stops BEFORE executing either diagnostic string-building branch or
the downstream geometric validator at 0x3139c0.

Both reference values come from the original [sp+0x148] pointed struct,
while comparison values are from original [sp+0xf4], [sp+0xf0].
Do not infer the semantic meaning of those parameters without original
caller provenance; they are simply 32-bit signed comparison operands.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
START=0x31399C
DIAGNOSTIC_FIRST=0x314428
DIAGNOSTIC_SECOND=0x314458
NEXT_GEOMETRY=0x3139C0
CASES=[
    ("first_diff", 101,102,55,55),
    ("second_diff",101,101,55,56),
    ("both_equal",101,101,55,55),
    ("both_diff_first_priority",101,102,55,56),
    ("all_zero",0,0,0,0),
    ("negative_equal",-1,-1,-2147483648,-2147483648),
    ("negative_first_diff",-1,1,-100,-100),
    ("negative_second_diff",-100,-100,-3,-4),
    ("extreme_first_equal",-2147483648,-2147483648,2147483647,2147483647),
    ("extreme_first_diff",-2147483648,2147483647,8,8),
    ("extreme_second_diff",2147483647,2147483647,-2147483648,0),
    ("large_both_equal",123456789,123456789,-7654321,-7654321),
    ("mismatch_first_even_if_second_match",87,88,123,123),
    ("first_match_second_zero_mismatch",0,0,1,0),
]

def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint309-original-geometry-entry.json"))
    a=p.parse_args()
    b=a.elf.read_bytes()
    assert hashlib.sha256(b).hexdigest()==SHA
    from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
    from unicorn.arm64_const import (
        UC_ARM64_REG_PC,UC_ARM64_REG_SP,UC_ARM64_REG_X0,UC_ARM64_REG_X1
    )
    from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    source=list(cs.disasm(b[START:NEXT_GEOMETRY],START))
    opcodes={i.address:(i.mnemonic,i.op_str) for i in source}
    pins={
        0x31399c:("ldr","x9, [sp, #0x148]"),
        0x3139a0:("ldrsw","x1, [sp, #0xf4]"),
        0x3139a4:("ldrsw","x0, [x9, #8]"),
        0x3139a8:("cmp","w0, w1"),
        0x3139ac:("b.ne","#0x314428"),
        0x3139b0:("ldrsw","x0, [x9, #0xc]"),
        0x3139b4:("ldrsw","x1, [sp, #0xf0]"),
        0x3139b8:("cmp","w0, w1"),
        0x3139bc:("b.ne","#0x314458"),
    }
    assert all(opcodes.get(pc)==pin for pc,pin in pins.items()),[
        (hex(pc),opcodes.get(pc),v) for pc,v in pins.items() if opcodes.get(pc)!=v
    ]
    assert len(source)==9
    results=[]
    for name,first_original,first_expected,second_original,second_expected in CASES:
        vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
        vm.mem_map(0x313000,0x3000)
        vm.mem_write(0x313000,b[0x313000:0x316000])
        vm.mem_map(0x220000,0x1000)
        vm.mem_map(0x230000,0x1000)
        vm.mem_write(0x220148,struct.pack("<Q",0x230000))
        vm.mem_write(0x230008,struct.pack("<ii",first_original,second_original))
        vm.mem_write(0x2200f4,struct.pack("<i",first_expected))
        vm.mem_write(0x2200f0,struct.pack("<i",second_expected))
        vm.reg_write(UC_ARM64_REG_SP,0x220000)
        trace=[]
        reached=[]
        def on_code(uc,pc,size,unused):
            trace.append(pc)
            if pc in (DIAGNOSTIC_FIRST,DIAGNOSTIC_SECOND,NEXT_GEOMETRY):
                reached.append(pc)
                uc.emu_stop()
        vm.hook_add(UC_HOOK_CODE,on_code)
        vm.emu_start(START,0x316000,timeout=1_000_000,count=20)
        assert len(reached)==1,(name,trace)
        target=reached[0]
        expected=(
            DIAGNOSTIC_FIRST if first_original!=first_expected else
            DIAGNOSTIC_SECOND if second_original!=second_expected else
            NEXT_GEOMETRY
        )
        assert target==expected,(name,hex(target),hex(expected))
        expected_trace=list(range(START,
            (0x3139ac if target==DIAGNOSTIC_FIRST else 0x3139bc)+4,4))
        expected_trace.append(target)
        assert trace==expected_trace,(name,trace,expected_trace)
        results.append({
            "name":name,
            "reference_pair_i32":[first_original,second_original],
            "candidate_pair_i32":[first_expected,second_expected],
            "original_branch_target_pc":hex(target),
            "original_branch_type":(
                "first_mismatch_diagnostic" if target==DIAGNOSTIC_FIRST else
                "second_mismatch_diagnostic" if target==DIAGNOSTIC_SECOND else
                "continue_geometry"
            ),
            "original_executed_instruction_pcs":[hex(pc) for pc in trace],
            "original_last_w0_u32":vm.reg_read(UC_ARM64_REG_X0)&0xffffffff,
            "original_last_w1_u32":vm.reg_read(UC_ARM64_REG_X1)&0xffffffff,
        })
    report={
        "checkpoint":309,
        "original_elf_sha256":SHA,
        "original_geometry_entry_pc":hex(START),
        "original_first_mismatch_diagnostic_pc":hex(DIAGNOSTIC_FIRST),
        "original_second_mismatch_diagnostic_pc":hex(DIAGNOSTIC_SECOND),
        "original_next_geometry_pc":hex(NEXT_GEOMETRY),
        "original_checked_arm64_instruction_count":len(pins),
        "original_native_executed_cases":len(results),
        "original_machine_instruction_fragment_executed":True,
        "diagnostic_destinations_entered_not_executed":True,
        "downstream_geometry_executed":False,
        "original_bionic_rng_or_actual_capture_executed":False,
        "cases":results,
    }
    a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT309_ORIGINAL_GEOMETRY_ENTRY_SUMMARY",json.dumps([
        (r["name"],r["original_branch_type"],r["original_branch_target_pc"]) for r in results
    ]))
    print("CHECKPOINT309_ORIGINAL_GEOMETRY_ENTRY_EXECUTION_PASS",len(results),len(pins))

if __name__=="__main__":
    main()
