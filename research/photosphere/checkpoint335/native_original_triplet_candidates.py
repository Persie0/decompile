#!/usr/bin/env python3
"""Checkpoint335: execute original graph's triangle candidate and degree pass.

Unmodified ARM64 0x3173c8..0x317574 runs against synthetic
12-byte (i32,i32,i32) triangle vector, controlled per-triangle
score virtual-call stub at 0x318084, and original i32 candidate
vector growth code. Verifies native candidate indices, per-vertex
signed-i32 degrees and per-vertex minimum f32 score output.

External allocator/memcpy/free stubs and synthetic triangle scorer
are test-only. Original 0x318084 scorer (which has real 3x3 vector
math and 0xf4b7c helper) is NOT executed here. Original graph
preparation 0x317b28 and downstream group builder are not executed.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_SP,UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
    UC_ARM64_REG_X19,UC_ARM64_REG_X21,UC_ARM64_REG_X30,
    UC_ARM64_REG_S0,UC_ARM64_REG_S8,
)
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0x3173c8
STOP=0x317574
EMPTY_TRIPLETS_STOP=0x317a30
TRIPLET_SCORER_STUB=0x318084
ALLOC=0x3f19f4
FREE=0x3f1a98
MEMCPY=0x3fbb60
RET=bytes.fromhex("c0035fd6")
CTX=0x241000
TRIPLES=0x242000
VERTEX_MIN=0x243000
DEGREES=0x244000
STACK=0x250800
HEAP=0x260000

# name, number of input vertices, threshold, triangle(index triplet, mocked original scalar result)
CASES=[
 ("empty",3,0.5,[]),
 ("single_above",3,0.5,[((0,1,2),0.8)]),
 ("single_equal_threshold",3,0.5,[((0,1,2),0.5)]),
 ("single_below",3,0.5,[((0,1,2),0.2)]),
 ("single_zero",3,0.0,[((0,1,2),0.0)]),
 ("single_below_zero_threshold",3,0.0,[((0,1,2),0.2)]),
 ("two_both_above_shared",4,0.5,[((0,1,2),0.8),((1,2,3),0.6)]),
 ("above_then_below_shared",4,0.5,[((0,1,2),0.8),((1,2,3),0.2)]),
 ("below_then_above_shared",4,0.5,[((0,1,2),0.2),((1,2,3),0.8)]),
 ("two_below",4,0.5,[((0,1,2),0.2),((1,2,3),0.1)]),
 ("two_disjoint",6,0.5,[((0,1,2),0.8),((3,4,5),0.9)]),
 ("two_tie_score",4,0.5,[((0,1,2),0.8),((1,2,3),0.8)]),
 ("three_all_above",5,0.5,[((0,1,2),0.8),((1,2,3),0.9),((2,3,4),0.7)]),
 ("three_with_middle_equal",5,0.5,[((0,1,2),0.8),((1,2,3),0.5),((2,3,4),0.7)]),
 ("three_with_last_below",5,0.5,[((0,1,2),0.8),((1,2,3),0.7),((2,3,4),0.2)]),
 ("four_all_above_grow",6,0.5,[((0,1,2),0.7),((1,2,3),0.8),((2,3,4),0.9),((3,4,5),0.6)]),
 ("five_many_capacity_grow",7,0.5,[((0,1,2),0.6),((1,2,3),0.7),((2,3,4),0.8),((3,4,5),0.9),((4,5,6),0.55)]),
 ("repeated_vertices_count_each",3,0.5,[((0,0,1),0.8),((1,1,2),0.7)]),
 ("reverse_triplets",5,0.5,[((4,3,2),0.8),((2,1,0),0.7)]),
 ("first_equal_second_above",4,0.5,[((0,1,2),0.5),((1,2,3),0.6)]),
 ("first_above_second_equal",4,0.5,[((0,1,2),0.8),((1,2,3),0.5)]),
 ("all_zero_vertex_count_outside",7,0.5,[((1,2,3),0.8)]),
 ("many_same_triplet",3,0.5,[((0,1,2),0.7)]*5),
]


def f32(value):
    return struct.unpack("<f",struct.pack("<f",value))[0]


def reference(vertex_count,threshold,triplets):
    accepted=[]
    degrees=[0]*vertex_count
    minima=[-1.0]*vertex_count
    for j,(nodes,score) in enumerate(triplets):
        score=f32(score)
        if score>f32(threshold):
            accepted.append(j)
            for k in nodes: degrees[k]+=1
        for k in nodes:
            if minima[k]<-0.5 or score<minima[k]:
                minima[k]=score
    return accepted,degrees,[struct.unpack("<I",struct.pack("<f",x))[0] for x in minima]


def execute_case(raw,case):
    name,nvertices,threshold,triangles=case
    assert 0<nvertices<256 and len(triangles)<128
    assert all(len(indices)==3 and all(0<=v<nvertices for v in indices) for indices,score in triangles)
    vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    vm.mem_map(0x317000,0x3000)
    vm.mem_write(0x317000,raw[0x317000:0x31a000])
    vm.mem_write(TRIPLET_SCORER_STUB,RET)
    vm.mem_map(0x240000,0x10000)
    vm.mem_map(0x250000,0x2000)
    vm.mem_map(0x260000,0x20000)
    vm.mem_map(0x3f1000,0x2000)
    vm.mem_map(0x3fb000,0x1000)
    for pc in (ALLOC,FREE,MEMCPY):
        vm.mem_write(pc,RET)
    if triangles:
        blob=b"".join(struct.pack("<iii",*node) for node,score in triangles)
        vm.mem_write(TRIPLES,blob)
    vm.mem_write(CTX+0x30,struct.pack("<QQ",TRIPLES,TRIPLES+12*len(triangles)))
    vm.mem_write(VERTEX_MIN,struct.pack("<"+"f"*nvertices,*([-1.0]*nvertices)))
    vm.mem_write(DEGREES,bytes(nvertices*4))
    vm.mem_write(STACK+0x28,struct.pack("<Q",CTX)) # original 0x3172fc saved graph context
    vm.mem_write(STACK+0xb8,struct.pack("<Q",DEGREES))
    vm.mem_write(STACK+0x98,struct.pack("<Q",0))
    vm.mem_write(STACK+0xa0,struct.pack("<Q",0))
    vm.reg_write(UC_ARM64_REG_SP,STACK)
    vm.reg_write(UC_ARM64_REG_X19,CTX)
    vm.reg_write(UC_ARM64_REG_X21,VERTEX_MIN)
    vm.reg_write(UC_ARM64_REG_S8,struct.unpack("<I",struct.pack("<f",threshold))[0])
    vm.reg_write(UC_ARM64_REG_X30,0x230100)
    calls=[]
    pcs=[]
    stats={"heap":HEAP,"alloc":[],"free":[],"memcpy":[]}
    def hook(u,pc,size,ud):
        pcs.append(pc)
        if pc in (STOP,EMPTY_TRIPLETS_STOP):
            u.emu_stop()
            return
        if pc==TRIPLET_SCORER_STUB:
            index=u.reg_read(UC_ARM64_REG_X1)&0xffffffff
            assert 0<=index<len(triangles),(name,index)
            assert u.reg_read(UC_ARM64_REG_X0)==CTX
            calls.append(index)
            u.reg_write(UC_ARM64_REG_S0,struct.unpack("<I",struct.pack("<f",triangles[index][1]))[0])
        elif pc==ALLOC:
            size=u.reg_read(UC_ARM64_REG_X0)
            assert 0<size<=8192,(name,size)
            at=(stats["heap"]+15)&~15
            assert at+size<=0x280000
            stats["heap"]=(at+size+15)&~15
            stats["alloc"].append(size)
            u.reg_write(UC_ARM64_REG_X0,at)
        elif pc==FREE:
            stats["free"].append(u.reg_read(UC_ARM64_REG_X0))
        elif pc==MEMCPY:
            dest,source,size=(u.reg_read(x) for x in (UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2))
            assert 0<size<=8192,(name,size)
            u.mem_write(dest,bytes(u.mem_read(source,size)))
            stats["memcpy"].append(size)
    vm.hook_add(UC_HOOK_CODE,hook)
    try:
        vm.emu_start(ENTRY,STOP+4,timeout=2_000_000,count=8000)
    except Exception:
        print("CHECKPOINT335_DIAGNOSTIC_CASE",name,"recent_pcs",[hex(v) for v in pcs[-28:]],"score_calls",calls,"allocations",stats["alloc"],"frees",stats["free"])
        raise
    assert pcs and pcs[0]==ENTRY and pcs[-1]==(STOP if triangles else EMPTY_TRIPLETS_STOP),(name,[hex(x) for x in pcs[-25:]])
    assert calls==list(range(len(triangles))),(name,calls)
    begin=struct.unpack("<Q",bytes(vm.mem_read(STACK+0x20,8)))[0]
    end=struct.unpack("<Q",bytes(vm.mem_read(STACK+0xa0,8)))[0]
    if not begin:
        assert not end,(name,end)
        native_candidates=[]
    else:
        assert end>=begin and (end-begin)%4==0 and end-begin<1000,(name,begin,end)
        native_candidates=list(struct.unpack("<"+"i"*((end-begin)//4),bytes(vm.mem_read(begin,end-begin))))
    degree_out=list(struct.unpack("<"+"i"*nvertices,bytes(vm.mem_read(DEGREES,nvertices*4))))
    minbits_out=list(struct.unpack("<"+"I"*nvertices,bytes(vm.mem_read(VERTEX_MIN,nvertices*4))))
    expected_candidates,expected_degrees,expected_mins=reference(nvertices,threshold,triangles)
    assert native_candidates==expected_candidates,(name,native_candidates,expected_candidates)
    assert degree_out==expected_degrees,(name,degree_out,expected_degrees)
    assert minbits_out==expected_mins,(name,[hex(x) for x in minbits_out],[hex(x) for x in expected_mins])
    return {
        "name":name,
        "nvertices":nvertices,
        "threshold_f32_bits":struct.unpack("<I",struct.pack("<f",threshold))[0],
        "source_input_triplets":[{"nodes":list(nodes),"synthetic_score_f32_bits":struct.unpack("<I",struct.pack("<f",score))[0]} for nodes,score in triangles],
        "original_scoring_function_stubbed":True,
        "source_native_candidate_triangle_indices":native_candidates,
        "source_native_degrees_i32":degree_out,
        "source_native_min_vertex_score_bits":minbits_out,
        "source_alloc_sizes":stats["alloc"],
        "source_memcpy_sizes":stats["memcpy"],
        "source_scoring_call_indices":calls,
        "original_stop_pc":hex(pcs[-1]),
        "source_original_instruction_count":len(pcs),
    }


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("elf",type=Path)
    parser.add_argument("--output",type=Path,default=Path("checkpoint335-original-triangle-pass.json"))
    args=parser.parse_args()
    raw=args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pins={
        0x3173c8:("ldp","x27, x8, [x19, #0x30]"),
        0x3173d0:("b.eq","#0x317a30"),
        0x317420:("mov","x0, x19"),
        0x317424:("mov","w1, w23"),
        0x317428:("bl","#0x318084"),
        0x317430:("fcmp","s0, s8"),
        0x317434:("b.le","#0x317524"),
        0x317440:("str","w23, [x29], #4"),
        0x3174f4:("add","w10, w10, #1"),
        0x3174f8:("str","w10, [x11, x9]"),
        0x317520:("str","w9, [x11, x8]"),
        0x317530:("fccmp","s9, s0, #8, pl"),
        0x317560:("fcmp","s0, s10"),
        0x317568:("fcmp","s9, s0"),
        0x317574:("ldr","x28, [sp, #0x20]"),
    }
    for pc,exp in pins.items():
        d=list(cs.disasm(raw[pc:pc+4],pc))
        assert len(d)==1 and (d[0].mnemonic,d[0].op_str)==exp,(hex(pc),exp,d)
    rows=[execute_case(raw,c) for c in CASES]
    report={
        "checkpoint":335,"elf_sha256":SHA,"opcode_pins":len(pins),
        "original_triplet_candidate_degree_pass_source_executed":True,
        "original_graph_triplet_score_function_executed":False,
        "original_graph_preparation_executed":False,
        "original_full_graph_candidate_pipeline_executed":False,
        "original_fov_pair_vector_ownership_verified":False,
        "original_ceres_numeric_solver_executed":False,
        "original_device_pixels_executed":False,
        "cases":rows,
    }
    args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    for c in rows:
        print("CHECKPOINT335_SOURCE_TRIPLET_PASS",c["name"],c["source_native_candidate_triangle_indices"],c["source_native_degrees_i32"],c["source_native_min_vertex_score_bits"])
    print("CHECKPOINT335_NATIVE_TRIANGLE_PASS",len(rows),len(pins))

if __name__=="__main__":main()
