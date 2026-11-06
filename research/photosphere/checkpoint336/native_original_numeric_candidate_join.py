#!/usr/bin/env python3
"""Checkpoint336 integrated native ARM64 graph-triangle numeric candidate path.

The actual original scorer 0x318084, original 0xf4b7c metric, and
unchanged caller/candidate/vector/count/min-score instructions
0x3173c8..0x317574 run continuously over ONE native memory graph.

Only the imported acosf/sinf PLT math, heap alloc/free/memcpy externals
are test-only stubs. This DOES NOT run earlier native graph preparation,
actual camera features, original Android bionic libm or final device pixels.
"""
import argparse,hashlib,json,math,struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
    UC_ARM64_REG_X19,UC_ARM64_REG_X21,UC_ARM64_REG_X30,
    UC_ARM64_REG_SP,UC_ARM64_REG_S0,UC_ARM64_REG_S8,
)
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
START=0x3173c8
END=0x317574
EMPTY=0x317a30
SCORE_RETURN=0x31742c
SCORER=0x318084
METRIC=0xf4b7c
ACOS=0x3fbbd0
SIN=0x3fbbe0
ALLOC=0x3f19f4
FREE=0x3f1a98
MEMCPY=0x3fbb60
RET=bytes.fromhex("c0035fd6")
DATA=0x20000000
GRAPH=DATA+0x10000
RECORDS=DATA+0x20000
TRIANGLES=DATA+0x30000
VERTEX_MIN=DATA+0x40000
DEGREES=DATA+0x50000
STACK=DATA+0xf8000
HEAP=DATA+0x120000

def f32(v):return struct.unpack("<f",struct.pack("<f",v))[0]
def bits(v):return struct.unpack("<I",struct.pack("<f",v))[0]
def unbits(w):return struct.unpack("<f",struct.pack("<I",w))[0]
I=[1.,0.,0.,0.,1.,0.,0.,0.,1.]
def rot(axis,deg):
    t=math.radians(deg)
    c=f32(math.cos(t));s=f32(math.sin(t))
    if axis=="x":return [1,0,0,0,c,-s,0,s,c]
    if axis=="y":return [c,0,s,0,1,0,-s,0,c]
    if axis=="z":return [c,-s,0,s,c,0,0,0,1]
    raise AssertionError(axis)
def spec(axis,deg=0):return I if axis=="I" else rot(axis,deg)
Z=lambda d:rot("z",d)
# (name, ordered source record matrices, source triangles, threshold, expected native accepted indices)
CASES=[
 ("empty", [I,I,I], [], 10., []),
 ("identity", [I,I,I], [(0,1,2)], 10., []),
 ("z_5_below", [I,I,Z(5)], [(0,1,2)], 10., []),
 ("z_10_native_boundary", [I,I,Z(10)], [(0,1,2)], 10., [0]),
 ("z_30_above", [I,I,Z(30)], [(0,1,2)], 10., [0]),
 ("z_90_above", [I,I,Z(90)], [(0,1,2)], 10., [0]),
 ("z_30_equal_threshold", [I,I,Z(30)], [(0,1,2)], 30., []),
 ("z_30_threshold_29", [I,I,Z(30)], [(0,1,2)], 29., [0]),
 ("z_15_z_30_shared", [I,I,Z(15),Z(30)], [(0,1,2),(0,1,3)], 10., [0,1]),
 ("z_5_z_30_shared", [I,I,Z(5),Z(30)], [(0,1,2),(0,1,3)], 10., [1]),
 ("z_30_z_5_shared", [I,I,Z(30),Z(5)], [(0,1,2),(0,1,3)], 10., [0]),
 ("three_z30_score", [Z(30),Z(30),Z(30)], [(0,1,2)], 10., [0]),
 ("z30_z60_z30_closes", [Z(30),Z(60),Z(30)], [(0,1,2)], 10., []),
 ("noncommuting_xyz", [rot("x",30),rot("y",45),rot("z",60)], [(0,1,2)], 10., [0]),
 ("two_disjoint", [I,I,Z(30),I,I,Z(5)], [(0,1,2),(3,4,5)], 10., [0]),
 ("repeated_source_vertex", [I,Z(30)], [(0,0,1)], 10., [0]),
 ("repeated_triangle_grow", [I,I,Z(30)], [(0,1,2)]*4, 10., [0,1,2,3]),
 ("threshold_zero", [I,I,Z(5)], [(0,1,2)], 0., [0]),
]

def expected_scores(triplets,scores,vertex_count,threshold):
    accepted=[]
    degrees=[0]*vertex_count
    min_scores=[-1.0]*vertex_count
    for i,(nodes,word) in enumerate(zip(triplets,scores)):
        score=unbits(word)
        if score>threshold:
            accepted.append(i)
            for vertex in nodes:degrees[vertex]+=1
        for vertex in nodes:
            if min_scores[vertex]<-0.5 or score<min_scores[vertex]:
                min_scores[vertex]=score
    return accepted,degrees,[bits(s) for s in min_scores]

def source_case(binary,case):
    name,matrices,triangles,threshold,accepted_expected=case
    n=len(matrices)
    vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    origin=0x10000
    mapped=((len(binary)-origin+4095)//4096)*4096
    assert mapped>0 and origin+mapped<DATA
    vm.mem_map(origin,mapped)
    vm.mem_write(origin,binary[origin:])
    vm.mem_map(DATA,0x300000)
    for ptr in [ACOS,SIN,ALLOC,FREE,MEMCPY]:vm.mem_write(ptr,RET)
    input_data=bytearray(n*128)
    for i,m in enumerate(matrices):
        input_data[i*128:i*128+36]=struct.pack("<"+"f"*9,*m)
    vm.mem_write(RECORDS,bytes(input_data))
    vm.mem_write(GRAPH,struct.pack("<QQ",RECORDS,RECORDS+len(input_data)))
    vm.mem_write(GRAPH+0x30,struct.pack("<QQ",TRIANGLES,TRIANGLES+12*len(triangles)))
    if triangles:
        vm.mem_write(TRIANGLES,b"".join(struct.pack("<iii",*row) for row in triangles))
    vm.mem_write(VERTEX_MIN,struct.pack("<"+"f"*n,*([-1.0]*n)))
    vm.mem_write(DEGREES,bytes(4*n))
    vm.mem_write(STACK+0x28,struct.pack("<Q",GRAPH))
    vm.mem_write(STACK+0xb8,struct.pack("<Q",DEGREES))
    vm.mem_write(STACK+0x98,struct.pack("<QQ",0,0))
    vm.reg_write(UC_ARM64_REG_X19,GRAPH)
    vm.reg_write(UC_ARM64_REG_X21,VERTEX_MIN)
    vm.reg_write(UC_ARM64_REG_SP,STACK)
    vm.reg_write(UC_ARM64_REG_X30,DATA+0x1e0000)
    vm.reg_write(UC_ARM64_REG_S8,bits(threshold))
    pcs=[]
    scores=[]
    metric_calls=0
    scorer_indices=[]
    math_calls=[]
    heap=HEAP
    alloc_sizes=[]
    copy_sizes=[]
    def hook(u,pc,size,unused):
        nonlocal metric_calls,heap
        pcs.append(pc)
        if pc in (END,EMPTY):
            u.emu_stop()
            return
        if pc==SCORER:
            scorer_indices.append(u.reg_read(UC_ARM64_REG_X1)&0xffffffff)
        if pc==METRIC:
            metric_calls+=1
        if pc==SCORE_RETURN:
            scores.append(u.reg_read(UC_ARM64_REG_S0)&0xffffffff)
        if pc in (ACOS,SIN):
            w=u.reg_read(UC_ARM64_REG_S0)&0xffffffff
            v=unbits(w)
            if pc==ACOS:
                result=math.acos(v) if -1.<=v<=1. else float("nan")
                which="acosf"
            else:
                result=math.sin(v)
                which="sinf"
            retbits=bits(result)
            u.reg_write(UC_ARM64_REG_S0,retbits)
            math_calls.append([which,w,retbits])
        elif pc==ALLOC:
            amount=u.reg_read(UC_ARM64_REG_X0)
            assert 0<amount<10000,(name,"malloc",amount)
            pos=(heap+15)&~15
            heap=(pos+amount+15)&~15
            assert heap<DATA+0x300000
            alloc_sizes.append(amount)
            u.reg_write(UC_ARM64_REG_X0,pos)
        elif pc==MEMCPY:
            dest,src,count=(u.reg_read(r) for r in (UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2))
            assert 0<count<20000,(name,"memcpy",count)
            u.mem_write(dest,bytes(u.mem_read(src,count)))
            copy_sizes.append(count)
    vm.hook_add(UC_HOOK_CODE,hook)
    try:vm.emu_start(START,EMPTY+4,timeout=2_000_000,count=18000)
    except Exception:
        print("CHECKPOINT336_INTEGRATION_ERROR",name,"last",[hex(pc) for pc in pcs[-24:]],"scores",[hex(x) for x in scores],"math",math_calls[-4:])
        raise
    assert pcs and pcs[0]==START and pcs[-1]==(END if triangles else EMPTY),(name,[hex(x) for x in pcs[-20:]])
    assert len(scores)==len(triangles)==metric_calls==len(scorer_indices),(name,scores,scorer_indices,metric_calls)
    assert scorer_indices==list(range(len(triangles))),(name,scorer_indices)
    assert len(math_calls)==2*len(triangles),(name,len(math_calls))
    assert bytes(vm.mem_read(RECORDS,len(input_data)))==bytes(input_data),(name,"original input records changed")
    begin=struct.unpack("<Q",bytes(vm.mem_read(STACK+0x20,8)))[0]
    finish=struct.unpack("<Q",bytes(vm.mem_read(STACK+0xa0,8)))[0]
    if begin:
        assert finish>=begin and (finish-begin)%4==0
        candidates=list(struct.unpack("<"+"i"*((finish-begin)//4),bytes(vm.mem_read(begin,finish-begin))))
    else:
        assert not finish,(name,finish)
        candidates=[]
    degrees=list(struct.unpack("<"+"i"*n,bytes(vm.mem_read(DEGREES,4*n))))
    minima=list(struct.unpack("<"+"I"*n,bytes(vm.mem_read(VERTEX_MIN,4*n))))
    accepted_ref,degrees_ref,minima_ref=expected_scores(triangles,scores,n,f32(threshold))
    assert candidates==accepted_ref==accepted_expected,(name,"accepted",candidates,accepted_ref,accepted_expected,"scores",list(map(unbits,scores)))
    assert degrees==degrees_ref,(name,"degrees",degrees,degrees_ref)
    assert minima==minima_ref,(name,"minima",minima,minima_ref)
    return {
        "name":name,"original_triples":[list(t) for t in triangles],
        "synthetic_pair_matrices_bits":[[bits(v) for v in m] for m in matrices],
        "original_threshold_f32_bits":bits(threshold),
        "original_actual_scorer_f32_bits":scores,
        "source_candidate_triangle_indices":candidates,
        "source_vertex_degrees_i32":degrees,
        "source_vertex_min_score_bits":minima,
        "source_original_score_call_indices":scorer_indices,
        "source_original_metric_calls":metric_calls,
        "source_original_math_stub_calls":math_calls,
        "source_allocation_sizes":alloc_sizes,
        "source_memcpy_sizes":copy_sizes,
        "source_stop_pc":hex(pcs[-1]),
        "source_instruction_count":len(pcs),
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint336-original-integrated.json"))
    a=p.parse_args()
    b=a.elf.read_bytes()
    assert hashlib.sha256(b).hexdigest()==SHA
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pins={
        0x3173c8:("ldp","x27, x8, [x19, #0x30]"),
        0x317428:("bl","#0x318084"),
        0x317430:("fcmp","s0, s8"),
        0x317434:("b.le","#0x317524"),
        0x317440:("str","w23, [x29], #4"),
        0x3174f4:("add","w10, w10, #1"),
        0x317574:("ldr","x28, [sp, #0x20]"),
        0x318194:("bl","#0xf4b7c"),
        0x3181a8:("fmul","d0, d0, d1"),
        0xf4c94:("bl","#0x3fbbd0"),
        0xf4ca8:("bl","#0x3fbbe0"),
        0xf4de8:("fsqrt","s0, s0"),
    }
    for pc,expected in pins.items():
        inst=list(cs.disasm(b[pc:pc+4],pc))
        assert len(inst)==1 and (inst[0].mnemonic,inst[0].op_str)==expected,(hex(pc),expected,inst)
    rows=[source_case(b,c) for c in CASES]
    for r in rows:
        print("CHECKPOINT336_INTEGRATED_CASE_PASS",r["name"],[round(unbits(x),7) for x in r["original_actual_scorer_f32_bits"]],r["source_candidate_triangle_indices"],r["source_vertex_degrees_i32"])
    data={
        "checkpoint":336,"original_elf_sha256":SHA,
        "original_scorer_and_helper_and_candidate_source_executed_together":True,
        "original_imported_libm_test_only_stubs":True,
        "source_actual_camera_record_generation_executed":False,
        "source_graph_preparation_executed":False,
        "source_original_device_pixels_executed":False,
        "opcode_pins":len(pins),"cases":rows,
    }
    a.output.write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT336_ORIGINAL_INTEGRATED_PASS",len(rows),len(pins))
if __name__=="__main__":main()
