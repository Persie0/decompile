#!/usr/bin/env python3
"""Checkpoint334: original ARM64 graph candidate max-count cohort and winner.

Execute unmodified original 0x3177c4..0x3179dc with synthetic
ordered candidate-record indices, signed32 per-record graph counts,
128-byte source records, and original-style dynamic vector allocation
stubs. The original code first retains a cohort having maximum
graph count, then picks its minimum f32 score with ties preserved
in candidate order, and conditionally mutates only that winner.

Not original-executed: earlier graph construction, source records'
real producer, Ceres numerical optimizer, actual FOV receiver join
or Android pixels. Invalid/NaN input not tested.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
    UC_ARM64_REG_X22,UC_ARM64_REG_X24,UC_ARM64_REG_X29,
    UC_ARM64_REG_SP,
)

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0x3177c4
WINNER_STOP=0x3179e0
NO_POSITIVE_COHORT_STOP=0x3179f0
EMPTY_CANDIDATES_STOP=0x317a0c
MEMORY_ALLOC=0x3f19f4
MEMORY_FREE=0x3f1a98
MEMCPY=0x3fbb60
RET=bytes.fromhex("c0035fd6")
PAIRS=0x241000
CANDIDATES=0x243000
DEGREES=0x244000
VECTOR=0x245000
NESTED=0x246000
HEAP=0x260000
SP=0x250800
MARK_COUNT=5
MASK=0x6a1

# name, pair (score f32, status u32, degree signed32), ordered candidate indices
CASES=[
 ("zero_candidates",[(2.,0,2)],[]),
 ("one_positive",[(2.,0,2)],[0]),
 ("one_zero_degree",[(2.,5,0)],[0]),
 ("one_negative_degree",[(2.,5,-1)],[0]),
 ("two_degree_first",[(2.,0,9),(1.,5,1)],[0,1]),
 ("two_degree_second",[(2.,0,1),(1.,5,9)],[0,1]),
 ("two_degree_tie_score_first",[(1.,0,8),(2.,5,8)],[0,1]),
 ("two_degree_tie_score_second",[(2.,0,8),(1.,5,8)],[0,1]),
 ("two_degree_score_tie_reversed",[(2.,0,8),(2.,5,8)],[1,0]),
 ("two_degree_zero_tie",[(2.,0,0),(1.,5,0)],[0,1]),
 ("two_degree_both_negative",[(2.,0,-1),(1.,5,-2)],[0,1]),
 ("three_degree_middle",[(1.,0,3),(9.,5,10),(0.,7,3)],[0,1,2]),
 ("three_degree_tied_min_middle",[(1.,0,8),(2.,5,8),(-2.,7,8)],[0,1,2]),
 ("three_degree_top_two",[(1.,0,5),(2.,5,8),(-2.,7,8)],[0,1,2]),
 ("three_tie_score_first_by_group",[(1.,0,5),(1.,5,5),(1.,7,5)],[2,0,1]),
 ("three_status_noneligible_winner",[(2.,0,5),(1.,1,5),(3.,7,5)],[0,1,2]),
 ("three_count_zero_and_negative",[(2.,0,-3),(1.,5,0),(3.,7,-1)],[0,1,2]),
 ("four_degree_tie_and_permutation",[(1.,0,10),(2.,5,10),(0.,7,10),(-1.,9,10)],[2,0,3,1]),
 ("four_degree_only_two",[(1.,0,10),(2.,5,5),(0.,7,10),(-1.,9,5)],[3,2,1,0]),
 ("duplicate_candidate_index",[(2.,0,9),(1.,7,9)],[1,1,0]),
 ("candidate_subset_out_of_order",[(3.,0,3),(1.,5,10),(2.,7,10),(0.,9,2)],[2,1]),
 ("high_degree_max",[(2.,0,2147483647),(1.,5,2147483646)],[0,1]),
 ("all_negative_degrees",[(1.,0,-1),(3.,5,-5),(-2.,7,-7)],[2,1,0]),
 ("near_tie_after_max",[(1.,0,10),(1.0000001192092896,5,10)],[1,0]),
]


def f32(v):
    return struct.unpack("<f",struct.pack("<f",v))[0]


def expect(pairs,indices):
    if not indices:
        return [],None
    max_degree=max(0,*(pairs[i][2] for i in indices))
    cohort=[i for i in indices if pairs[i][2]==max_degree]
    if not cohort:
        return [],None
    winner=cohort[0]
    for idx in cohort[1:]:
        if f32(pairs[idx][0])<f32(pairs[winner][0]):
            winner=idx
    return cohort,winner


def execute_case(binary,case):
    name,pairs,indices=case
    assert pairs and all(0<=i<len(pairs) for i in indices)
    u=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    u.mem_map(0x317000,0x2000)
    u.mem_write(0x317000,binary[0x317000:0x319000])
    u.mem_map(0x240000,0x10000)
    u.mem_map(0x250000,0x2000)
    u.mem_map(0x260000,0x20000)
    u.mem_map(0x3f1000,0x2000)
    u.mem_map(0x3fb000,0x1000)
    for pc in [MEMORY_ALLOC,MEMORY_FREE,MEMCPY]:
        u.mem_write(pc,RET)
    buffer=bytearray(len(pairs)*128)
    for i,(score,status,degree) in enumerate(pairs):
        base=i*128
        for j in range(128):
            buffer[base+j]=(i*31+j*17+23)&255
        struct.pack_into("<f",buffer,base+0x24,score)
        struct.pack_into("<Iii",buffer,base+0x40,status,i,i+1)
        struct.pack_into("<QQQ",buffer,base+0x50,NESTED+i*0x100,NESTED+i*0x100+28,NESTED+i*0x100+56)
        struct.pack_into("<QQQ",buffer,base+0x68,NESTED+i*0x100+0x70,NESTED+i*0x100+0x70+36,NESTED+i*0x100+0x70+72)
    u.mem_write(PAIRS,bytes(buffer))
    u.mem_write(VECTOR,struct.pack("<QQQ",PAIRS,PAIRS+len(buffer),PAIRS+len(buffer)))
    if indices:
        u.mem_write(CANDIDATES,struct.pack("<"+"i"*len(indices),*indices))
    u.mem_write(DEGREES,struct.pack("<"+"i"*len(pairs),*(p[2] for p in pairs)))
    u.mem_write(SP+0x68,struct.pack("<Q",DEGREES))
    u.mem_write(SP+0x28,struct.pack("<QQ",VECTOR,0))
    u.mem_write(SP+0x0c,struct.pack("<I",MARK_COUNT))
    u.reg_write(UC_ARM64_REG_X24,CANDIDATES)
    u.reg_write(UC_ARM64_REG_X22,CANDIDATES+4*len(indices))
    u.reg_write(UC_ARM64_REG_X29,0)
    u.reg_write(UC_ARM64_REG_SP,SP)
    stats={"alloc":[],"free":[],"copy":[],"heap":HEAP}
    pcs=[]
    def hook(vm,pc,size,unused):
        pcs.append(pc)
        if pc in (WINNER_STOP,NO_POSITIVE_COHORT_STOP,EMPTY_CANDIDATES_STOP):
            vm.emu_stop()
            return
        if pc==MEMORY_ALLOC:
            size=vm.reg_read(UC_ARM64_REG_X0)
            assert 0<size<=8192,(name,size)
            addr=(stats["heap"]+15)&~15
            assert addr+size<0x280000
            stats["heap"]=(addr+size+15)&~15
            stats["alloc"].append(size)
            vm.reg_write(UC_ARM64_REG_X0,addr)
        elif pc==MEMORY_FREE:
            stats["free"].append(vm.reg_read(UC_ARM64_REG_X0))
        elif pc==MEMCPY:
            dest,src,count=(vm.reg_read(r) for r in (UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2))
            assert 0<count<=4096,(name,count)
            vm.mem_write(dest,bytes(vm.mem_read(src,count)))
            stats["copy"].append(count)
    u.hook_add(UC_HOOK_CODE,hook)
    u.emu_start(ENTRY,EMPTY_CANDIDATES_STOP+4,timeout=2_000_000,count=3000)
    cohort,winner=expect(pairs,indices)
    target=WINNER_STOP if cohort else (EMPTY_CANDIDATES_STOP if not indices else NO_POSITIVE_COHORT_STOP)
    assert pcs and pcs[0]==ENTRY and pcs[-1]==target,(name,cohort,winner,[hex(v) for v in pcs[-30:]])
    assert (0x317994 in pcs)==bool(cohort),(name,cohort,pcs[-30:])
    if len(cohort)>1:
        assert 0x31797c in pcs,(name,cohort)
    else:
        assert 0x31797c not in pcs,(name,cohort)
    expected=bytearray(buffer)
    marked=False
    if winner is not None:
        status=pairs[winner][1]
        marked=status<=10 and (MASK&(1<<status))!=0
        if marked:
            off=winner*128
            struct.pack_into("<I",expected,off+0x24,0xbf800000)
            struct.pack_into("<I",expected,off+0x40,6)
            struct.pack_into("<Q",expected,off+0x58,NESTED+winner*0x100)
    after=bytes(u.mem_read(PAIRS,len(buffer)))
    assert after==bytes(expected),(name,cohort,winner,[(i,after[i],expected[i]) for i in range(len(buffer)) if after[i]!=expected[i]][:30])
    marks=struct.unpack("<I",bytes(u.mem_read(SP+0x0c,4)))[0]
    assert marks==MARK_COUNT+int(marked),(name,marks,marked)
    return {
        "name":name,
        "original_candidate_indices":indices,
        "native_pair_records":[{"score_f32_bits":struct.unpack("<I",struct.pack("<f",f32(s)))[0],"status_u32":status,"degree_i32":degree} for s,status,degree in pairs],
        "expected_top_degree_cohort_indices":cohort,
        "native_winner_index":winner,
        "native_winner_marked":marked,
        "source_final_statuses":[struct.unpack_from("<I",after,i*128+0x40)[0] for i in range(len(pairs))],
        "source_final_score_bits":[struct.unpack_from("<I",after,i*128+0x24)[0] for i in range(len(pairs))],
        "native_mark_counter":marks,
        "source_stop_pc":hex(pcs[-1]),
        "source_original_pc_count":len(pcs),
        "source_original_alloc_sizes":stats["alloc"],
        "source_original_memcpy_sizes":stats["copy"],
        "source_original_allocated_group_buffer":bool(stats["alloc"]),
        "source_native_executed_cohort_selection":len(indices)>0,
    }


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("elf",type=Path)
    parser.add_argument("--output",type=Path,default=Path("checkpoint334-original-max-degree-cohort.json"))
    args=parser.parse_args()
    data=args.elf.read_bytes()
    assert hashlib.sha256(data).hexdigest()==SHA
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pins={
      0x3177c4:("subs","x8, x22, x24"),
      0x3177c8:("ldr","x9, [sp, #0x68]"),
      0x3177d8:("b.eq","#0x317a0c"),
      0x3177e4:("cmp","x8, #1"),
      0x3177fc:("mov","w21, wzr"),
      0x31782c:("ldrsw","x28, [x24, x23, lsl #2]"),
      0x317830:("ldr","w20, [x8, x28, lsl #2]"),
      0x317834:("cmp","w20, w21"),
      0x317838:("b.eq","#0x317810"),
      0x31783c:("b.le","#0x317820"),
      0x31784c:("mov","w21, w20"),
      0x3178a0:("mov","w0, #4"),
      0x3178b0:("str","w28, [x25], #4"),
      0x317920:("cmp","x26, x25"),
      0x317934:("ldr","w9, [x26]"),
      0x31797c:("fcmp","s1, s0"),
      0x317984:("csel","w9, w12, w9, mi"),
      0x3179d8:("str","w8, [x9]"),
    }
    for pc,expected in pins.items():
        found=list(cs.disasm(data[pc:pc+4],pc))
        assert len(found)==1 and (found[0].mnemonic,found[0].op_str)==expected,(hex(pc),expected,found)
    cases=[execute_case(data,case) for case in CASES]
    report={
        "checkpoint":334,
        "elf_sha256":SHA,
        "opcode_pins":len(pins),
        "original_max_degree_cohort_source_executed":True,
        "original_min_f32_winner_source_executed":True,
        "original_conditional_status6_source_executed":True,
        "original_graph_candidate_generation_executed":False,
        "original_pair_record_producer_executed":False,
        "estimator_to_fov_vector_ownership_verified":False,
        "original_ceres_numerical_solve_executed":False,
        "original_device_pixel_output_executed":False,
        "cases":cases,
    }
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    for c in cases:
        print("CHECKPOINT334_COHORT_CASE_PASS",c["name"],c["expected_top_degree_cohort_indices"],c["native_winner_index"],c["native_winner_marked"],c["source_stop_pc"])
    print("CHECKPOINT334_NATIVE_COHORT_PASS",len(cases),len(pins))

if __name__=="__main__":
    main()
