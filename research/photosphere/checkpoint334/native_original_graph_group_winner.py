#!/usr/bin/env python3
"""Checkpoint334: original ARM64 graph group winner selection + pair status.

Execute unmodified source instructions 0x317920..0x3179dc (or
single empty-group 0x3179f0 branch). Synthetic graph-group indices
and 128-byte pair records are supplied at the exact source ABI.
The group winner is the *lowest float32 score at +0x24* among the
provided indices, with ties retaining the first group index.
Once selected, the ORIGINAL 0x317994..0x3179dc status-6 predicate
runs on that same pair; no code/data patches to the original ELF.

Not run: original graph grouping/eligibility constructor earlier in
0x3172a4, original creation of pair records, Ceres and device pixels.
External native C++/allocator not called in this bounded path.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_X25,UC_ARM64_REG_X26,UC_ARM64_REG_SP

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0x317920
MUTATION_ENTRY=0x317994
STOP=0x3179e0
EMPTY_GROUP=0x3179f0
RECORDS=0x241000
GROUP=0x243000
VECTOR=0x245000
NESTED=0x246000
SP=0x250800
INITIAL_MARKS=7
MASK=0x6a1

# Tuples: name, each record (f32 score, full u32 status), graph-group indices.
CASES=[
 ("one_zero",[(3.0,0)],[0]),
 ("one_one",[(3.0,1)],[0]),
 ("one_seven",[(3.0,7)],[0]),
 ("two_first_min",[(1.0,0),(3.0,5)],[0,1]),
 ("two_second_min",[(3.0,0),(1.0,5)],[0,1]),
 ("two_tie_first",[(1.0,0),(1.0,5)],[0,1]),
 ("two_reverse_tie_first",[(1.0,0),(1.0,5)],[1,0]),
 ("two_negative_first",[( -2.5,5),(0.0,0)],[0,1]),
 ("two_negative_second",[(0.0,5),(-2.5,0)],[0,1]),
 ("three_first_min",[(1.0,0),(3.0,5),(2.0,7)],[0,1,2]),
 ("three_middle_min",[(3.0,0),(1.0,5),(2.0,7)],[0,1,2]),
 ("three_last_min",[(3.0,0),(2.0,5),(1.0,7)],[0,1,2]),
 ("three_last_min_reversed",[(3.0,0),(2.0,5),(1.0,7)],[2,1,0]),
 ("three_tie_first_group",[(1.0,0),(1.0,5),(1.0,7)],[2,0,1]),
 ("three_tie_second_not_selected",[(1.0,0),(1.0,5),(2.0,7)],[1,0,2]),
 ("four_noncontiguous",[(10.0,5),(4.0,0),(3.0,7),(1.0,9)],[3,0,2,1]),
 ("four_min_middle",[(6.0,5),(4.0,0),(3.0,7),(1.0,9)],[0,1,3,2]),
 ("first_status_noneligible",[(1.0,1),(3.0,0)],[0,1]),
 ("second_status_noneligible",[(3.0,0),(1.0,0x80000000)],[0,1]),
 ("status_6_unchanged",[(3.0,0),(1.0,6)],[0,1]),
 ("floating_point_near_tie",[(1.0,0),(1.0000001192092896,5)],[1,0]),
 ("plus_minus_zero_tie",[(0.0,0),(-0.0,5)],[1,0]),
 ("single_nonzero_index",[(4.0,5),(3.0,9),(2.0,7)],[2]),
 ("duplicate_group_index",[(3.0,0),(2.0,10)],[1,1,0]),
 ("empty_group",[(3.0,0),(2.0,10)],[]),
]


def f32(x):
    return struct.unpack("<f",struct.pack("<f",x))[0]


def independent_reference(pairs,indices):
    if not indices:
        return None
    winner=indices[0]
    for index in indices[1:]:
        # Original scalar FCMP and FCSEL(MI): strict float32 lower.
        if f32(pairs[index][0]) < f32(pairs[winner][0]):
            winner=index
    return winner


def execute_case(binary,case):
    name,pairs,indices=case
    assert 0<len(pairs)<=24 and len(indices)<=24
    assert all(0<=i<len(pairs) for i in indices)
    u=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    u.mem_map(0x317000,0x1000)
    u.mem_write(0x317000,binary[0x317000:0x318000])
    u.mem_map(0x240000,0x10000)
    u.mem_map(0x250000,0x2000)
    raw=bytearray(len(pairs)*128)
    for j,(score,status) in enumerate(pairs):
        offset=j*128
        for byte in range(128):
            raw[offset+byte]=(j*31+byte*17+23)&255
        struct.pack_into("<f",raw,offset+0x24,score)
        struct.pack_into("<Iii",raw,offset+0x40,status,j,j+1)
        struct.pack_into("<QQQ",raw,offset+0x50,NESTED+j*0x100,NESTED+j*0x100+28,NESTED+j*0x100+56)
        struct.pack_into("<QQQ",raw,offset+0x68,NESTED+j*0x100+0x70,NESTED+j*0x100+0x70+36,NESTED+j*0x100+0x70+72)
    u.mem_write(RECORDS,bytes(raw))
    u.mem_write(VECTOR,struct.pack("<QQQ",RECORDS,RECORDS+len(raw),RECORDS+len(raw)))
    if indices:
        u.mem_write(GROUP,struct.pack("<"+"i"*len(indices),*indices))
    u.mem_write(SP+0x10,struct.pack("<Q",0))
    u.mem_write(SP+0x20,struct.pack("<Q",0))
    u.mem_write(SP+0x28,struct.pack("<QQ",VECTOR,0))
    u.mem_write(SP+0x0c,struct.pack("<I",INITIAL_MARKS))
    u.reg_write(UC_ARM64_REG_SP,SP)
    u.reg_write(UC_ARM64_REG_X26,GROUP)
    u.reg_write(UC_ARM64_REG_X25,GROUP+len(indices)*4)
    pcs=[]
    def hook(vm,pc,size,unused):
        pcs.append(pc)
        if pc in (STOP,EMPTY_GROUP):
            vm.emu_stop()
    u.hook_add(UC_HOOK_CODE,hook)
    u.emu_start(ENTRY,EMPTY_GROUP+4,timeout=1_000_000,count=350)
    wanted_stop=STOP if indices else EMPTY_GROUP
    assert pcs and pcs[0]==ENTRY and pcs[-1]==wanted_stop,(name,[hex(x) for x in pcs[-35:]])
    winner=independent_reference(pairs,indices)
    mutated=False
    out=bytes(u.mem_read(RECORDS,len(raw)))
    expected=bytearray(raw)
    if winner is not None:
        old=pairs[winner][1]
        mutated=old<=10 and (MASK&(1<<old))!=0
        if mutated:
            base=winner*128
            struct.pack_into("<I",expected,base+0x24,0xbf800000)
            struct.pack_into("<I",expected,base+0x40,6)
            struct.pack_into("<Q",expected,base+0x58,NESTED+winner*0x100)
    assert out==bytes(expected),(name,winner,[(i,out[i],expected[i]) for i in range(len(raw)) if out[i]!=expected[i]][:20])
    count=struct.unpack("<I",bytes(u.mem_read(SP+0x0c,4)))[0]
    assert count==INITIAL_MARKS+int(mutated),(name,count,winner,mutated)
    assert (MUTATION_ENTRY in pcs)==bool(indices),(name,pcs[-10:])
    if len(indices)>1:
        assert 0x317950 in pcs and 0x317970 in pcs,(name,pcs)
    else:
        assert 0x317950 not in pcs,(name,pcs)
    return {
        "name":name,
        "native_input_records":[{"score_f32_bits":struct.unpack("<I",struct.pack("<f",f32(score)))[0],"status_u32":status} for score,status in pairs],
        "native_group_indices":indices,
        "native_winner_index":winner,
        "native_winner_marked":mutated,
        "native_output_statuses":[struct.unpack_from("<I",out,j*128+0x40)[0] for j in range(len(pairs))],
        "native_output_score_words":[struct.unpack_from("<I",out,j*128+0x24)[0] for j in range(len(pairs))],
        "native_mark_counter":count,
        "original_stop_pc":hex(pcs[-1]),
        "original_executed_instruction_count":len(pcs),
        "source_comparator_loop_executed":0x317970 in pcs,
    }


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("elf",type=Path)
    parser.add_argument("--output",type=Path,default=Path("checkpoint334-native-graph-group.json"))
    args=parser.parse_args()
    binary=args.elf.read_bytes()
    assert hashlib.sha256(binary).hexdigest()==SHA
    dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pins={
        0x317920:("cmp","x26, x25"),
        0x317924:("b.eq","#0x3179f0"),
        0x317934:("ldr","w9, [x26]"),
        0x317940:("ldr","x8, [x19]"),
        0x31794c:("b.lo","#0x317994"),
        0x317950:("add","x10, x8, x10, lsl #7"),
        0x317964:("ldr","s0, [x10, #0x24]"),
        0x317970:("ldrsw","x12, [x10], #4"),
        0x317978:("ldr","s1, [x13, #0x24]"),
        0x31797c:("fcmp","s1, s0"),
        0x317980:("fcsel","s0, s1, s0, mi"),
        0x317984:("csel","w9, w12, w9, mi"),
        0x317990:("sxtw","x10, w9"),
        0x317994:("add","x8, x8, x10, lsl #7"),
        0x3179a0:("ldr","w10, [x9, #0x40]!"),
        0x3179b8:("b.eq","#0x3179e0"),
        0x3179d8:("str","w8, [x9]"),
        0x3179dc:("str","w11, [sp, #0xc]"),
    }
    for pc,expected in pins.items():
        got=list(dis.disasm(binary[pc:pc+4],pc))
        assert len(got)==1 and (got[0].mnemonic,got[0].op_str)==expected,(hex(pc),expected,got)
    rows=[execute_case(binary,c) for c in CASES]
    report={
        "checkpoint":334,"elf_sha256":SHA,"opcode_pins":len(pins),
        "original_graph_group_winner_source_executed":True,
        "original_status6_mutation_source_executed":True,
        "original_full_graph_group_constructor_executed":False,
        "original_pair_records_source_created":False,
        "estimator_to_fov_vector_ownership_verified":False,
        "original_numerical_ceres_solve_executed":False,
        "original_device_output_executed":False,
        "cases":rows
    }
    args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    for r in rows:
        print("CHECKPOINT334_GROUP_CASE_PASS",r["name"],r["native_winner_index"],r["native_winner_marked"],r["original_stop_pc"],r["original_executed_instruction_count"])
    print("CHECKPOINT334_ORIGINAL_GROUP_WINNER_PASS",len(rows),len(pins))

if __name__=="__main__":
    main()
