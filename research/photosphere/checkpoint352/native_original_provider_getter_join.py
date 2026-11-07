#!/usr/bin/env python3
"""Checkpoint352: source-original provider getter after eligible original solver pair.

Execute UNMODIFIED GCam 8.8.225 ARM64 native instructions in one Unicorn VM:
  repeat AddImage 0x11de1c..0x11de4c -> 0x316e24 + 0x3171cc
  graph original 0x3172a4 -> 0x317b28/0x318354 -> 0x318084
        -> multi-candidate original 0x3179d8 and original return
  source finalizer 0x11e934..0x11e954 executes original 0x11ccfc
  postgraph helper on SAME estimator records; model vtable count
  returns test-only zero, so source-original +0x40 status filter
  skips all native AddImage-produced status5/6 records unchanged.
  original solver 0x128b10..0x128b38 bounds and per-pair status gate
  0x31701c, on exactly those native producer/graph/postgraph records;
  source actual solver status5 executes original endpoint load;
  then original 0x128b3c..0x128b90 executes three BLR model
  callbacks with synthetic ABI-only model provider receivers;
  FIRST callback is REAL native 0x3448d0 provider getter on a
  synthetic 20-child pointer vector with source-original vptr 0x40dc10.
  Downstream two child callback implementations remain TEST RET stubs;
  real model data, Ceres and child callbacks remain unexecuted.
  Continue original 0x128d84 empty-nested-data path and return
  to original solver loop entry 0x128b10, WITHOUT writing pair bytes.
  source graph-marked status6 follows original TBZ skip.
  source finalizer 0x11ec00..0x11ec3c -> original deep-copy
  of all FOUR estimator-owned vectors to independent FOV members:
  pair +0xf8 -> owner +0x48 via 0x124098;
  aux24 +0x110 -> owner +0x60 via 0x124880;
  pair triangle+0x128 -> owner +0x78 via 0x12512c;
  image triangle+0x140 -> owner +0x90 via 0x12512c.
No synthetic pair-record bytes are written between these phases.

Original finalizer 0x11e920 constructs X22=estimator+0xf8, sets
S0=10.0f, and directly BL calls the graph function at 0x11e930.
The graph's node/triangle members are in the SAME estimator object
at estimator+0x110/+0x128/+0x140, not a separate graph view.
The probe source-executes the finalizer call window and native graph
return on exactly the source-produced estimator memory.
This is a controlled native call-boundary join, not a single continuous
normal AddImage call. Inputs are synthetic camera matrices and indices.
Imported libc/libm and original C++ member copier are ABI test stubs.
The original post-registration collector and all-zero status gate are also
executed on these same pair records. Source registration W0 is test-supplied.
No real camera matcher/RANSAC/Ceres/FOV optimizer/device pixels.
"""
from __future__ import annotations
import argparse
import hashlib
import itertools
import json
import math
import struct
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_INVALID, UC_HOOK_MEM_WRITE
from unicorn.arm64_const import (
    UC_ARM64_REG_SP, UC_ARM64_REG_X0, UC_ARM64_REG_X1,
    UC_ARM64_REG_X2, UC_ARM64_REG_X9, UC_ARM64_REG_X19,
    UC_ARM64_REG_X20, UC_ARM64_REG_X22, UC_ARM64_REG_W21,
    UC_ARM64_REG_W26, UC_ARM64_REG_X29, UC_ARM64_REG_X21,
    UC_ARM64_REG_X30, UC_ARM64_REG_S0, UC_ARM64_REG_D0, UC_ARM64_REG_TPIDR_EL0,
    UC_ARM64_REG_X25, UC_ARM64_REG_X23, UC_ARM64_REG_X26,
    UC_ARM64_REG_X28, UC_ARM64_REG_W19, UC_ARM64_REG_X24, UC_ARM64_REG_X27,
)
SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PRODUCER_START=0x11de1c
PRODUCER_STOP=0x11de4c
PAIR_CONSTRUCT=0x316e24
PAIR_APPEND=0x3171cc
GRAPH_START=0x3172a4
NATURAL_GRAPH_CALL=0x11e920
NATURAL_GRAPH_BL=0x11e930
NATURAL_GRAPH_RETURN=0x11e934
POSTGRAPH_FINALIZER_START=0x11e934
POSTGRAPH_FINALIZER_STOP=0x11e954
POSTGRAPH_BL=0x11e950
POSTGRAPH_HELPER=0x11ccfc
POSTGRAPH_MODEL_COUNT_CALL=0x11cd68
POSTGRAPH_MODEL_COUNT_DONE=0x11cd6c
POSTGRAPH_STATUS_LOAD=0x11cf10
POSTGRAPH_STATUS_BRANCH=0x11cf14
POSTGRAPH_WEIGHT_WRITE=0x11cfa8
POSTGRAPH_F64_MATH=0x3fbcb0
SOLVER_LOOP_START=0x128b10
SOLVER_LOOP_PREDICATE_BL=0x128b30
SOLVER_LOOP_PREDICATE=0x31701c
SOLVER_LOOP_BRANCH=0x128b34
SOLVER_LOOP_ENDPOINT=0x128b38
SOLVER_LOOP_SELECTED_STOP=0x128b3c
SOLVER_LOOP_SKIPPED_STOP=0x128b0c
SOLVER_LOOP_EXHAUSTED_STOP=0x128ee0
CALLBACK_START=0x128b3c
CALLBACK_FIRST_CALL=0x128b54
CALLBACK_SECOND_CALL=0x128b70
CALLBACK_THIRD_CALL=0x128b80
CALLBACK_STATUS_RELOAD=0x128b84
CALLBACK_STATUS_BRANCH=0x128b90
CALLBACK_STATUS5_STOP=0x128d84
RESIDUAL_EMPTY_START=0x128d84
RESIDUAL_EMPTY_FIRST_LENGTH=0x128d8c
RESIDUAL_EMPTY_FIRST_CHECK=0x128d90
RESIDUAL_EMPTY_SECOND_LENGTH=0x128d9c
RESIDUAL_EMPTY_SECOND_CHECK=0x128da4
RESIDUAL_EMPTY_STOP=0x128b10
GRAPH_BUILDER=0x318354
GRAPH_PREP=0x317b28
SCORE=0x318084
METRIC=0xf4b7c
SCORE_RET=0x31742c
TRANSFER=0x317574
LOOP_ENTRY=0x3175b0
COHORT=0x3177c4
STATUS6_WRITE=0x3179d8
BACKEDGE=0x317a2c
FOV_COPY_START=0x11ec00
FOV_COPY_STOP=0x11ec3c
AUX_24_COPY=0x124880
TRIPLET_COPY=0x12512c
FOV_DEEP_COPY=0x124098
POST_REGISTRATION=0xf10c8
FOV_COLLECTOR=0x318770
FOV_GATE=0xf10ec
FOV_ACCEPT=0xf1178
FOV_REJECT=0xf12a0
REG_FAILED=0xf11e0
MEMBER_COPY=0x3f1e70
ALLOC=0x3f19f4
FREE=0x3f1a98
MEMCPY=0x3fbb60
MEMMOVE=0x3fbb50
MEMSET=0x3fbba0
ACOS=0x3fbbd0
SIN=0x3fbbe0
DATA=0x20000000
POSTGRAPH_MODEL=DATA+0x2c2000
POSTGRAPH_VTABLE=DATA+0x2c3000
POSTGRAPH_COUNT_RET=DATA+0x2c4000
MODEL_PARENT=DATA+0x2f0000
MODEL_CHILD=DATA+0x2f1000
MODEL_PARENT_VTABLE=0x40dc10
ORIGINAL_GETTER_VTABLE_SLOT=0x40dc38
ORIGINAL_GETTER=0x3448d0
MODEL_CHILD_STRIDE=0x80
MODEL_CHILD_PTRS=DATA+0x2f8000
MODEL_CHILD_COUNT=20
MODEL_CHILD_VTABLE=DATA+0x2f3000
MODEL_PARENT_GET=ORIGINAL_GETTER
MODEL_CHILD_30=DATA+0x2f5000
MODEL_CHILD_28=DATA+0x2f6000
MODEL_SAMPLES=DATA+0x2f7000
FOV_PREP=DATA+0x2d1000
FOV_GETTER=DATA+0x2d2000
FOV_FAKE_MODEL=DATA+0x2d3000
FOV_FAKE_VTABLE=DATA+0x2d4000
FOV_FOCAL=DATA+0x2d5000
TLS=DATA+0x2d6000
ESTIMATOR=DATA+0x10000
PAIR_HEADER=ESTIMATOR+0xf8
FOV_OWNER=DATA+0x20000
FOV_DEST=FOV_OWNER+0x48
GRAPH=PAIR_HEADER
STACK=DATA+0xe8000
MATRIX1=STACK+0x1a0
MATRIX2=STACK+0x170
TEMP=STACK+0xf0
SAVED=STACK+0x28
HEAP=DATA+0x120000
RETURN=DATA+0x2e0000
RET=bytes.fromhex("c0035fd6")

# each row: image index a,b; two camera yaw rotations in degrees
# The native pair constructor creates second_camera^T * first_camera.
def p(a,b,first=0,second=0):
    return (a,b,first,second)

CASES=[
 ("empty",[],10.),
 ("single_pair",[p(0,1)],10.),
 ("chain",[p(0,1),p(1,2)],10.),
 ("triangle_identity",[p(0,1),p(0,2),p(1,2)],10.),
 ("triangle_z30",[p(0,1),p(0,2),p(1,2,0,-30)],10.),
 ("triangle_z5_below_threshold",[p(0,1),p(0,2),p(1,2,0,-5)],10.),
 ("triangle_rotated_camera_a",[p(0,1,30,30),p(0,2),p(1,2,0,-30)],10.),
 ("triangle_rotated_camera_b",[p(0,1),p(0,2,-30,-30),p(1,2,0,-30)],10.),
 ("triangle_reverse_pair_order",[p(1,2,0,-30),p(0,2),p(0,1)],10.),
 ("triangle_duplicate_edge",[p(0,1),p(0,1,0,-90),p(0,2),p(1,2,0,-30)],10.),
 ("two_triangles_square",[p(0,1),p(0,2,0,-30),p(1,2),p(0,3),p(2,3)],10.),
 ("two_triangles_disjoint",[p(0,1),p(0,2),p(1,2,0,-30),
                             p(3,4),p(3,5),p(4,5,0,-30)],10.),
 ("two_disjoint_one_under",[p(0,1),p(0,2),p(1,2,0,-30),
                             p(3,4),p(3,5),p(4,5,0,-5)],10.),
 ("k4_four_triangles",[p(0,1),p(0,2,0,-30),p(0,3),p(1,2),
                        p(1,3,0,-30),p(2,3)],10.),
 ("sparse_vertices",[p(2,5),p(2,8),p(5,8,0,-30)],10.),
]

def f32(v):
    return struct.unpack("<f",struct.pack("<f",v))[0]
def bits(v):
    return struct.unpack("<I",struct.pack("<f",v))[0]
def unbits(v):
    return struct.unpack("<f",struct.pack("<I",v))[0]
def rotation(deg):
    t=math.radians(deg)
    c=f32(math.cos(t));s=f32(math.sin(t))
    return [c,-s,0.,s,c,0.,0.,0.,1.]
def data_graph_expected(pairs):
    # Independent graph reference: all source-constructed pairs have status5.
    edge={}
    for i,(a,b,_,_) in enumerate(pairs):
        if a==b:continue
        key=(min(a,b),max(a,b))
        edge.setdefault(key,i)
    n=max((max(a,b) for a,b,_,_ in pairs),default=-1)+1
    pair_tri=[];image_tri=[]
    for a,b,c in itertools.combinations(range(n),3):
        ab=edge.get((a,b));ac=edge.get((a,c));bc=edge.get((b,c))
        if None not in (ab,ac,bc):
            pair_tri.append([ab,ac,bc]);image_tri.append([a,b,c])
    return pair_tri,image_tri,n

def run_case(raw,c):
    name,pairs,threshold=c
    assert threshold==10.0,(name,"original finalizer hardcodes graph threshold 10")
    assert len(pairs)<32 and all(0<=a<b<20 for a,b,_,_ in pairs)
    vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    base=0x10000
    size=((len(raw)-base+0xfff)//0x1000)*0x1000
    vm.mem_map(base,size)
    vm.mem_write(base,raw[base:])
    vm.mem_map(DATA,0x300000)
    vm.mem_write(RETURN,RET)
    for pc in (FOV_PREP,FOV_GETTER,POSTGRAPH_COUNT_RET,
               MODEL_CHILD_30,MODEL_CHILD_28):vm.mem_write(pc,RET)
    vm.reg_write(UC_ARM64_REG_TPIDR_EL0,TLS)
    vm.mem_write(TLS+0x28,struct.pack("<Q",0x0d19a3b505b0e3f3))
    for addr in (ALLOC,FREE,MEMCPY,MEMMOVE,MEMSET,MEMBER_COPY,ACOS,SIN,POSTGRAPH_F64_MATH,0x3f2d5c,0x3cd2bc,0x124330,0x124510):
        vm.mem_write(addr,RET)
    vm.mem_write(PAIR_HEADER,bytes(24))
    vm.mem_write(FOV_DEST,bytes(24))
    vm.mem_write(ESTIMATOR+0x270,struct.pack("<Q",FOV_OWNER))
    vm.reg_write(UC_ARM64_REG_SP,STACK)
    vm.reg_write(UC_ARM64_REG_X30,RETURN)
    heap=HEAP
    pc_trace=[]
    producer_calls=[]
    graph_pc=[]
    scores=[]
    status6_pair_indices=[]
    fov_calls=[]
    aux24_calls=[]
    triplet_calls=[]
    candidate_list=[]
    native_vec=[]
    allocator_sizes=[]
    member_copy_count=0
    imported_math=[]
    invalid=[]
    phase="producer"
    postgraph_pcs=[]
    postgraph_pair_buffer_writes=[]
    postgraph_zero_model_count_calls=[]
    postgraph_math_shim_calls=[]
    solver_loop_pcs=[]
    solver_loop_rows=[]
    solver_loop_pair_buffer_writes=[]
    solver_callback_pcs=[]
    solver_callback_rows=[]
    solver_callback_call_events=[]
    solver_callback_pair_buffer_writes=[]
    original_getter_return_events=[]
    original_getter_pc_hook_counts=[]
    solver_empty_residual_pcs=[]
    solver_empty_residual_rows=[]
    solver_empty_residual_pair_writes=[]
    gate_pcs=[]
    gate_stops=[]
    gate_stub_calls=[]
    estimator_pair_begin=None
    def invalid_mem(u,access,address,size,value,_):
        invalid.append([access,hex(address),size,hex(pc_trace[-1] if pc_trace else 0),phase])
        return False
    def on_pair_write(u,access,address,size,value,_):
        if estimator_pair_begin is not None and address<end and address+size>start:
            if phase=="postgraph":
                postgraph_pair_buffer_writes.append([hex(address),size,hex(pc_trace[-1])])
            elif phase=="solver-loop":
                solver_loop_pair_buffer_writes.append([hex(address),size,hex(pc_trace[-1])])
            elif phase=="solver-callback":
                solver_callback_pair_buffer_writes.append([hex(address),size,hex(pc_trace[-1])])
            elif phase=="solver-empty-residual":
                solver_empty_residual_pair_writes.append([hex(address),size,hex(pc_trace[-1])])
    def on_code(u,pc,size,_):
        nonlocal heap,member_copy_count
        pc_trace.append(pc)
        if phase=="producer":
            if pc==PRODUCER_STOP:
                u.emu_stop()
                return
            if pc==PAIR_CONSTRUCT: producer_calls.append(PAIR_CONSTRUCT)
            if pc==PAIR_APPEND: producer_calls.append(PAIR_APPEND)
        if phase=="graph":
            graph_pc.append(pc)
            if pc==SCORE_RET:
                scores.append(u.reg_read(UC_ARM64_REG_S0)&0xffffffff)
            if pc==TRANSFER:
                sp=u.reg_read(UC_ARM64_REG_SP)
                begin=struct.unpack("<Q",bytes(u.mem_read(sp+0x20,8)))[0]
                end=u.reg_read(UC_ARM64_REG_X29)
                assert end>=begin and (end-begin)%4==0 and end-begin<10000,(name,"candidate vec",hex(begin),hex(end))
                candidate_list[:]=list(struct.unpack("<"+"i"*((end-begin)//4),bytes(u.mem_read(begin,end-begin)))) if end>begin else []
            if pc==STATUS6_WRITE:
                p=u.reg_read(UC_ARM64_REG_X9)
                assert estimator_pair_begin is not None and p>=estimator_pair_begin+0x40
                assert (p-estimator_pair_begin-0x40)%128==0,(name,"status writer not in estimator buffer",hex(p))
                k=(p-estimator_pair_begin-0x40)//128
                assert 0<=k<len(pairs),(name,"writer target",k)
                status6_pair_indices.append(k)
            if pc==NATURAL_GRAPH_RETURN:
                u.emu_stop()
                return
            if pc==RETURN:
                raise AssertionError((name,"graph unexpectedly jumped to test return sentinel"))
        if phase=="postgraph":
            postgraph_pcs.append(pc)
            if pc==POSTGRAPH_FINALIZER_STOP:
                u.emu_stop()
                return
            if pc==POSTGRAPH_COUNT_RET:
                postgraph_zero_model_count_calls.append(pc)
                u.reg_write(UC_ARM64_REG_X0,0)
            if pc==POSTGRAPH_F64_MATH:
                # Imported f64 math body is a TEST stub. No native status0
                # means its result does not affect the pair-buffer branch.
                postgraph_math_shim_calls.append(pc)
                u.reg_write(UC_ARM64_REG_D0,0)
        if phase=="solver-loop":
            solver_loop_pcs.append(pc)
            if pc in (SOLVER_LOOP_SELECTED_STOP,SOLVER_LOOP_SKIPPED_STOP,SOLVER_LOOP_EXHAUSTED_STOP):
                u.emu_stop()
                return
        if phase=="solver-callback":
            solver_callback_pcs.append(pc)
            if pc==CALLBACK_STATUS5_STOP:
                u.emu_stop()
                return
            if pc==0x128b5c:
                original_getter_return_events.append({
                    "first_index":u.reg_read(UC_ARM64_REG_X23),
                    "returned_child_pointer_x0":hex(u.reg_read(UC_ARM64_REG_X0)),
                    "original_getter_source_executed":True,
                })
            if pc in (MODEL_PARENT_GET,MODEL_CHILD_30,MODEL_CHILD_28):
                event={
                    "callback":("provider_get_plus_0x28" if pc==MODEL_PARENT_GET else
                                "returned_object_plus_0x30" if pc==MODEL_CHILD_30 else
                                "returned_object_plus_0x28"),
                    "target_pc":hex(pc),
                    "source_original_function_body_executed":pc==MODEL_PARENT_GET,
                    "test_stubbed_callee":pc!=MODEL_PARENT_GET,
                    "receiver_x0":hex(u.reg_read(UC_ARM64_REG_X0)),
                    "arg_w1":u.reg_read(UC_ARM64_REG_X1)&0xffffffff,
                }
                solver_callback_call_events.append(event)
                # Never alter native original provider getter X0; the real
                # 0x3448d0 source reads provider+0x28 vector and returns.
        if phase=="solver-empty-residual":
            solver_empty_residual_pcs.append(pc)
            if pc==RESIDUAL_EMPTY_STOP:
                u.emu_stop()
                return
        if phase=="gate":
            gate_pcs.append(pc)
            if pc in (FOV_ACCEPT,FOV_REJECT,REG_FAILED):
                gate_stops.append(pc)
                u.emu_stop()
                return
            if pc==FOV_PREP:
                gate_stub_calls.append("model_virtual_0x20")
            if pc==FOV_GETTER:
                gate_stub_calls.append("model_virtual_0x40")
                u.reg_write(UC_ARM64_REG_S0,0x42908000)
        if phase=="fov":
            if pc==FOV_COPY_STOP:
                u.emu_stop()
                return
            if pc==FOV_DEEP_COPY:
                fov_calls.append(FOV_DEEP_COPY)
            if pc==AUX_24_COPY:
                aux24_calls.append(AUX_24_COPY)
            if pc==TRIPLET_COPY:
                triplet_calls.append(TRIPLET_COPY)
        if pc==ALLOC:
            n=u.reg_read(UC_ARM64_REG_X0)
            assert 0<n<250000,(name,"malloc",n,phase)
            ptr=(heap+15)&~15
            heap=(ptr+n+15)&~15
            assert heap < DATA+0x2c0000,(name,"alloc overflow",hex(heap))
            u.reg_write(UC_ARM64_REG_X0,ptr)
            allocator_sizes.append(n)
        elif pc==FREE:
            pass
        elif pc in (MEMCPY,MEMMOVE):
            dest,src,n=(u.reg_read(r) for r in (UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2))
            assert n<250000,(name,"memcpy/memmove",n)
            if n:u.mem_write(dest,bytes(u.mem_read(src,n)))
        elif pc==MEMSET:
            dest,v,n=(u.reg_read(r) for r in (UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2))
            assert n<250000,(name,"memset",n)
            if n:u.mem_write(dest,bytes([v&255])*n)
        elif pc==MEMBER_COPY:
            member_copy_count+=1
        elif pc in (ACOS,SIN):
            v=unbits(u.reg_read(UC_ARM64_REG_S0)&0xffffffff)
            out=math.acos(v) if pc==ACOS and -1<=v<=1 else (math.sin(v) if pc==SIN else float("nan"))
            u.reg_write(UC_ARM64_REG_S0,bits(out))
            imported_math.append([hex(pc),bits(v),bits(out)])
    vm.hook_add(UC_HOOK_CODE,on_code)
    vm.hook_add(UC_HOOK_MEM_WRITE,on_pair_write)
    vm.hook_add(UC_HOOK_MEM_INVALID,invalid_mem)

    # Build the REAL estimator-owned pair buffer entirely via source AddImage
    # 0x11de1c..0x11de4c and original constructor/grower on this VM.
    for i,(a,b,r1,r2) in enumerate(pairs):
        phase="producer"
        vm.mem_write(MATRIX1,struct.pack("<9f",*rotation(r1)))
        vm.mem_write(MATRIX2,struct.pack("<9f",*rotation(r2)))
        vm.mem_write(SAVED,struct.pack("<Q",PAIR_HEADER))
        vm.reg_write(UC_ARM64_REG_SP,STACK)
        vm.reg_write(UC_ARM64_REG_X20,ESTIMATOR)
        vm.reg_write(UC_ARM64_REG_W26,a)
        vm.reg_write(UC_ARM64_REG_W21,b)
        try:
            vm.emu_start(PRODUCER_START,PRODUCER_STOP+4,timeout=3_000_000,count=60000)
        except Exception:
            print("CHECKPOINT344_PRODUCER_DIAGNOSTIC",name,i,"last",
                  [hex(x) for x in pc_trace[-40:]],"invalid",invalid[-5:],"malloc",allocator_sizes[-8:])
            raise
        assert pc_trace[-1]==PRODUCER_STOP,(name,i,"source producer did not reach stop")
        assert struct.unpack("<Iii",bytes(vm.mem_read(TEMP+0x40,12)))==(5,a,b),(name,i,"native creator")
    assert len(producer_calls)==len(pairs)*2,(name,"source constructor/append count",len(producer_calls))
    start,end,cap=struct.unpack("<QQQ",bytes(vm.mem_read(PAIR_HEADER,24)))
    assert end-start==len(pairs)*128,(name,"estimator record vector count",hex(start),hex(end))
    estimator_pair_begin=start
    before_records=bytes(vm.mem_read(start,len(pairs)*128)) if pairs else b""
    statuses_before=[struct.unpack_from("<I",before_records,128*i+0x40)[0] for i in range(len(pairs))]
    assert statuses_before==[5]*len(pairs),(name,"source AddImage initial status5",statuses_before)
    assert [list(struct.unpack_from("<ii",before_records,128*i+0x44)) for i in range(len(pairs))]==[
        [a,b] for a,b,_,_ in pairs],(name,"pair input image endpoints")
    assert [struct.unpack_from("<I",before_records,128*i+0x24)[0] for i in range(len(pairs))]==[
        bits(0.)]*len(pairs),(name,"source constructor initial score")

    # Natural original finalizer graph call:
    #   0x11e920 ADD X22,X19,#0xf8   (the estimator-owned member)
    #   0x11e928 FMOV S0,#10         (NOT arbitrary test threshold)
    #   0x11e92c MOV X0,X22
    #   0x11e930 BL #0x3172a4       (complete source-original graph)
    # The graph's +0x18/0x30/0x48 members ARE the estimator's
    # +0x110/+0x128/+0x140 owners. Synthetic graph-view copying is
    # deliberately forbidden by this checkpoint.
    assert GRAPH==PAIR_HEADER==ESTIMATOR+0xf8
    assert bytes(vm.mem_read(PAIR_HEADER,24))==struct.pack("<QQQ",start,end,cap)
    for off in (0x18,0x30,0x48):
        assert bytes(vm.mem_read(PAIR_HEADER+off,24))==bytes(24),(name,hex(off),"aux owner not empty before graph")
    phase="graph"
    vm.reg_write(UC_ARM64_REG_SP,STACK)
    vm.reg_write(UC_ARM64_REG_X19,ESTIMATOR)
    vm.reg_write(UC_ARM64_REG_X0,1)  # test-controlled upstream virtual success W0
    vm.reg_write(UC_ARM64_REG_X30,RETURN)
    try:
        vm.emu_start(NATURAL_GRAPH_CALL,NATURAL_GRAPH_RETURN+4,timeout=15_000_000,count=450000)
    except Exception:
        print("CHECKPOINT345_FINALIZER_GRAPH_DIAGNOSTIC",name,"last",
              [hex(x) for x in pc_trace[-50:]],"invalid",invalid[-5:],
              "scores",scores,"marks",status6_pair_indices)
        raise
    assert graph_pc[0]==NATURAL_GRAPH_CALL and graph_pc[-1]==NATURAL_GRAPH_RETURN,(name,"original finalizer graph call did not return",graph_pc[-20:])
    assert NATURAL_GRAPH_BL in graph_pc and GRAPH_START in graph_pc,(name,"source original natural graph caller not executed")
    assert GRAPH_PREP in graph_pc and GRAPH_BUILDER in graph_pc,(name,"original graph builder")
    ref_pairs,ref_images,vertex_count=data_graph_expected(pairs)
    assert graph_pc.count(SCORE)==len(ref_pairs),(name,"scorer count",graph_pc.count(SCORE),len(ref_pairs))
    assert len(scores)==len(ref_pairs),(name,"source triangle scores")
    native_header={}
    for off,key,expected,stride in [
        (0x18,"vertices",None,24),
        (0x30,"pair_triangles",ref_pairs,12),
        (0x48,"image_triangles",ref_images,12),
    ]:
        begin,vend,vcap=struct.unpack("<QQQ",bytes(vm.mem_read(GRAPH+off,24)))
        assert begin<=vend<=vcap and (vend-begin)%stride==0,(name,key)
        length=(vend-begin)//stride
        if expected is not None:
            payload=bytes(vm.mem_read(begin,vend-begin)) if length else b""
            actual=[list(struct.unpack_from("<iii",payload,12*i)) for i in range(length)]
            assert actual==expected,(name,key,actual,expected)
        else:
            assert length==vertex_count,(name,"source vertex table",length,vertex_count)
        native_header[key]=length
    expected_candidates=[i for i,word in enumerate(scores) if unbits(word)>f32(threshold)]
    if expected_candidates:
        assert candidate_list==expected_candidates,(name,"native source candidate vector",candidate_list,expected_candidates)
        assert graph_pc.count(LOOP_ENTRY)==len(expected_candidates)
        assert graph_pc.count(BACKEDGE)==len(expected_candidates)-1
    else:
        assert LOOP_ENTRY not in graph_pc,(name,"zero-candidate source unexpectedly processed a candidate")
    minima=[-1.]*len(pairs)
    degrees=[0]*len(pairs)
    for tri,scorebits in zip(ref_pairs,scores):
        angle=unbits(scorebits)
        for k in tri:
            if minima[k]<-0.5 or angle<minima[k]:minima[k]=angle
        if angle>f32(threshold):
            for k in tri:degrees[k]+=1
    expected_status=[5]*len(pairs)
    expected_score=[bits(0.)]*len(pairs)
    ref_marked=[]
    for tri_id in expected_candidates:
        selected=[k for k in ref_pairs[tri_id] if minima[k]>f32(threshold)]
        top=max([0]+[degrees[k] for k in selected])
        group=[k for k in selected if degrees[k]==top]
        if not group:continue
        winner=group[0]
        for k in group[1:]:
            if unbits(expected_score[k])<unbits(expected_score[winner]):winner=k
        if expected_status[winner] in (0,5,7,9,10):
            expected_status[winner]=6
            expected_score[winner]=0xbf800000
            ref_marked.append(winner)
    assert status6_pair_indices==ref_marked,(name,"original source group membership",status6_pair_indices,ref_marked)
    count=vm.reg_read(UC_ARM64_REG_X0)&0xffffffff
    assert count==len(ref_marked),(name,"original source graph return mark count",count,ref_marked)
    after_records=bytes(vm.mem_read(start,len(pairs)*128)) if pairs else b""
    statuses=[struct.unpack_from("<I",after_records,128*i+0x40)[0] for i in range(len(pairs))]
    score_words=[struct.unpack_from("<I",after_records,128*i+0x24)[0] for i in range(len(pairs))]
    assert statuses==expected_status and score_words==expected_score,(name,"original record mutation",statuses,score_words)
    for i in range(len(pairs)):
        orig=before_records[128*i:128*(i+1)]
        after=after_records[128*i:128*(i+1)]
        assert orig[:0x24]==after[:0x24],(name,i,"original pair camera matrix changed")
        assert orig[0x44:0x80]==after[0x44:0x80],(name,i,"original pair metadata changed")
        if i not in ref_marked:assert orig==after,(name,i,"unselected original record changed")
    assert bytes(vm.mem_read(PAIR_HEADER,24))==struct.pack("<QQQ",start,end,cap),(name,"graph corrupted estimator pair header")
    native_aux_headers={}
    for off,k in ((0x18,"graph_node_tree_headers"),(0x30,"graph_pair_triangles"),(0x48,"graph_image_triangles")):
        start_aux,end_aux,cap_aux=struct.unpack("<QQQ",bytes(vm.mem_read(ESTIMATOR+0xf8+off,24)))
        assert start_aux<=end_aux<=cap_aux,(name,k,"original native owner invalid")
        native_aux_headers[k]=[start_aux,end_aux,cap_aux]
    assert native_aux_headers["graph_pair_triangles"][1]-native_aux_headers["graph_pair_triangles"][0]==len(ref_pairs)*12,(name,"estimator source pair-triangle owner")
    assert native_aux_headers["graph_image_triangles"][1]-native_aux_headers["graph_image_triangles"][0]==len(ref_images)*12,(name,"estimator source image-triangle owner")

    # Execute the ORIGINAL next finalizer window at 0x11e934..0x11e954.
    # It calls SOURCE original postgraph 0x11ccfc (NOT a fabricated Rust
    # loop) over the SAME graph-mutated estimator+0xf8 pair records.
    # Source pre-graph model callbacks are outside this bounded run:
    # only model virtual +0x18 COUNT is a zero-return test ABI stub.
    # Import 0x3fbcb0 f64 math is a stub with finite return D0=0.
    # No +0x40 pair status bytes or nested descriptor bytes are injected.
    vm.mem_write(POSTGRAPH_MODEL,struct.pack("<Q",POSTGRAPH_VTABLE))
    vm.mem_write(POSTGRAPH_VTABLE+0x18,struct.pack("<Q",POSTGRAPH_COUNT_RET))
    vm.mem_write(ESTIMATOR+0x68,struct.pack("<Q",POSTGRAPH_MODEL))
    phase="postgraph"
    vm.reg_write(UC_ARM64_REG_SP,STACK)
    vm.reg_write(UC_ARM64_REG_X19,ESTIMATOR)
    vm.reg_write(UC_ARM64_REG_X22,PAIR_HEADER)
    vm.reg_write(UC_ARM64_REG_X30,RETURN)
    try:
        vm.emu_start(POSTGRAPH_FINALIZER_START,POSTGRAPH_FINALIZER_STOP+4,
                     timeout=5_000_000,count=100000)
    except Exception:
        print("CHECKPOINT347_POSTGRAPH_DIAGNOSTIC",name,
              "pc_trace",[hex(x) for x in postgraph_pcs[-80:]],
              "invalid",invalid[-7:],
              "pair_writes",postgraph_pair_buffer_writes[-8:])
        raise
    assert postgraph_pcs[0]==POSTGRAPH_FINALIZER_START and postgraph_pcs[-1]==POSTGRAPH_FINALIZER_STOP,(
        name,"native original finalizer/postgraph not returned")
    assert POSTGRAPH_BL in postgraph_pcs and POSTGRAPH_HELPER in postgraph_pcs,(
        name,"original postgraph helper not reached")
    assert postgraph_zero_model_count_calls==[POSTGRAPH_COUNT_RET],(
        name,"source virtual count callback not reached exactly once")
    assert postgraph_math_shim_calls==[POSTGRAPH_F64_MATH],(
        name,"source imported f64 math body expected exactly once")
    assert postgraph_pcs.count(POSTGRAPH_STATUS_LOAD)==len(pairs),(
        name,"native loop did not READ every source-produced +0x40 status")
    assert postgraph_pcs.count(POSTGRAPH_STATUS_BRANCH)==len(pairs),(
        name,"native loop did not FILTER every original pair status")
    assert POSTGRAPH_WEIGHT_WRITE not in postgraph_pcs,(
        name,"source helper unexpectedly modified nested weight for status5/6")
    assert not postgraph_pair_buffer_writes,(
        name,"source postgraph modified pair payload",postgraph_pair_buffer_writes)
    assert bytes(vm.mem_read(start,len(pairs)*128))==after_records,(
        name,"original postgraph changed source pair record statuses/scores")
    # Status0 is an INPUT prerequisite here, not produced from 5/6 by
    # this bounded original helper. Other unexecuted stages may change
    # statuses; no global registration conclusion follows.

    # Original source concrete solver method 0x1287c0 uses the exact
    # original estimator+0xf8 pair vector from this SAME Unicorn VM.
    # Here we execute its bounded per-record loop+status gate:
    #    0x128b10: read pair vector header and increment index
    #    0x128b20: unsigned bounds check on native stride 128
    #    0x128b30: BL original 0x31701c status predicate
    #    0x128b34: TBZ return bit0 -> skip status6
    #    0x128b38: load i32 endpoints ONLY when eligible (status5)
    # Each invocation is an ABI-controlled join at a real record
    # boundary, never the full 1252-instruction original solver.
    phase="solver-loop"
    for idx in range(len(pairs)+1):
        solver_loop_pcs.clear()
        vm.reg_write(UC_ARM64_REG_SP,STACK)
        vm.reg_write(UC_ARM64_REG_X25,PAIR_HEADER)
        vm.reg_write(UC_ARM64_REG_X20,(idx-1)&0xffffffffffffffff)
        vm.reg_write(UC_ARM64_REG_W19,0)
        vm.reg_write(UC_ARM64_REG_X28,0)
        vm.reg_write(UC_ARM64_REG_X30,RETURN)
        try:
            vm.emu_start(SOLVER_LOOP_START,RETURN+4,
                         timeout=2_000_000,count=90)
        except Exception:
            print("CHECKPOINT349_SOLVER_LOOP_DIAGNOSTIC",name,"index",idx,
                  "pcs",[hex(x) for x in solver_loop_pcs[-30:]],
                  "invalid",invalid[-5:])
            raise
        expected_status=statuses[idx] if idx<len(pairs) else None
        eligible=expected_status in (0,5,7,9,10) if expected_status is not None else False
        stop=(SOLVER_LOOP_SELECTED_STOP if eligible else
              SOLVER_LOOP_SKIPPED_STOP if expected_status is not None else
              SOLVER_LOOP_EXHAUSTED_STOP)
        assert solver_loop_pcs and solver_loop_pcs[-1]==stop,(
            name,idx,expected_status,"source original solver loop stop",
            hex(solver_loop_pcs[-1]),hex(stop))
        assert solver_loop_pcs[0]==SOLVER_LOOP_START,(name,idx,"original loop entry")
        assert solver_loop_pcs.count(SOLVER_LOOP_PREDICATE)==(1 if expected_status is not None else 0),(
            name,idx,"original 0x31701c call")
        assert solver_loop_pcs.count(SOLVER_LOOP_PREDICATE_BL)==(1 if expected_status is not None else 0),(
            name,idx,"original 0x128b30 BL call")
        assert solver_loop_pcs.count(SOLVER_LOOP_BRANCH)==(1 if expected_status is not None else 0),(
            name,idx,"original source bit0 predicate")
        assert solver_loop_pcs.count(SOLVER_LOOP_ENDPOINT)==(1 if eligible else 0),(
            name,idx,"original source endpoints only when eligible")
        if expected_status is None:
            assert len(solver_loop_pcs)==7,(name,idx,"native empty/exhausted count")
        elif eligible:
            assert len(solver_loop_pcs)==19,(name,idx,"eligible native loop length")
            actual_endpoints=(vm.reg_read(UC_ARM64_REG_X23),vm.reg_read(UC_ARM64_REG_X22))
            assert actual_endpoints==tuple(pairs[idx][:2]),(
                name,idx,"native original eligible source signed-i32 endpoints",actual_endpoints)
        else:
            assert len(solver_loop_pcs)==18,(name,idx,"excluded native loop length")
        solver_loop_rows.append({
            "index":idx,"source_original_status_u32":expected_status,
            "source_original_entry_pc":hex(SOLVER_LOOP_START),
            "source_original_stop_pc":hex(stop),
            "source_original_predicate_called":expected_status is not None,
            "source_original_predicate_w0":int(eligible),
            "source_original_endpoint_load_executed":eligible,
            "source_original_image_endpoints":list(pairs[idx][:2]) if eligible else None,
            "source_original_executed_instruction_count":len(solver_loop_pcs),
        })
    assert not solver_loop_pair_buffer_writes,(
        name,"solver's original eligibility loop must be read-only",solver_loop_pair_buffer_writes)
    assert bytes(vm.mem_read(start,len(pairs)*128))==after_records,(
        name,"solver eligibility loop unexpectedly modified original pair records")
    assert sum(r["source_original_predicate_called"] for r in solver_loop_rows)==len(pairs)
    assert sum(r["source_original_endpoint_load_executed"] for r in solver_loop_rows)==sum(s==5 for s in statuses)

    # Execute the original 0x128b3c..0x128b90 *eligible* branch
    # immediately after native 0x128b38 LDPSW loaded signed endpoints.
    # Original concrete solver body 0x1287c0 receives X4=model provider;
    # its first callback reads [X24 vptr+0x28] with W1=first endpoint
    # and returns X27=child model object. Source original then calls
    # [X27 vptr+0x30] and [X27 vptr+0x28] with X0=X27.
    # Only those THREE virtual implementations are test stubs.
    # The ORIGINAL caller instructions, pair source and branch are
    # source-executed; no mock callback is represented as source truth.
    # Source constructor 0x343e74 writes vptr=0x40dc10. Relocate the
    # exact ELF R_AARCH64_RELATIVE slot 0x40dc38 -> 0x3448d0.
    # The provider child pointer array itself is TEST-SUPPLIED, with
    # 20 DIFFERENT child receivers to verify native indexing.
    vm.mem_write(MODEL_PARENT,struct.pack("<Q",MODEL_PARENT_VTABLE))
    vm.mem_write(ORIGINAL_GETTER_VTABLE_SLOT,struct.pack("<Q",ORIGINAL_GETTER))
    vm.mem_write(MODEL_PARENT+0x28,struct.pack("<QQQ",
        MODEL_CHILD_PTRS,MODEL_CHILD_PTRS+8*MODEL_CHILD_COUNT,
        MODEL_CHILD_PTRS+8*MODEL_CHILD_COUNT))
    for child_index in range(MODEL_CHILD_COUNT):
        child=MODEL_CHILD+child_index*MODEL_CHILD_STRIDE
        vm.mem_write(MODEL_CHILD_PTRS+child_index*8,struct.pack("<Q",child))
        vm.mem_write(child,struct.pack("<Q",MODEL_CHILD_VTABLE))
    vm.mem_write(MODEL_CHILD_VTABLE+0x30,struct.pack("<Q",MODEL_CHILD_30))
    vm.mem_write(MODEL_CHILD_VTABLE+0x28,struct.pack("<Q",MODEL_CHILD_28))
    vm.mem_write(MODEL_SAMPLES,bytes((i*11+7)&255 for i in range(20*32)))
    for idx,(a,b,_,_) in enumerate(pairs):
        if statuses[idx]!=5:
            continue
        solver_callback_pcs.clear()
        solver_callback_call_events.clear()
        original_getter_return_events.clear()
        vm.reg_write(UC_ARM64_REG_SP,STACK)
        vm.mem_write(STACK+0x4c8,struct.pack("<Q",MODEL_SAMPLES))
        vm.reg_write(UC_ARM64_REG_X24,MODEL_PARENT)
        vm.reg_write(UC_ARM64_REG_X26,start+128*idx)
        vm.reg_write(UC_ARM64_REG_X21,start)
        vm.reg_write(UC_ARM64_REG_X20,idx)
        vm.reg_write(UC_ARM64_REG_X23,a)
        vm.reg_write(UC_ARM64_REG_X22,b)
        vm.reg_write(UC_ARM64_REG_X30,RETURN)
        phase="solver-callback"
        try:
            vm.emu_start(CALLBACK_START,CALLBACK_STATUS5_STOP+4,
                         timeout=2_000_000,count=100)
        except Exception:
            print("CHECKPOINT350_CALLBACK_DIAGNOSTIC",name,"pair",idx,
                  "pcs",[hex(x) for x in solver_callback_pcs],
                  "events",solver_callback_call_events,
                  "invalid",invalid[-5:])
            raise
        assert solver_callback_pcs[0]==CALLBACK_START and solver_callback_pcs[-1]==CALLBACK_STATUS5_STOP,(
            name,idx,"original callback caller returned wrong path",solver_callback_pcs)
        assert [r["target_pc"] for r in solver_callback_call_events]==[
            hex(MODEL_PARENT_GET),hex(MODEL_CHILD_30),hex(MODEL_CHILD_28)
        ],(name,idx,"source original called wrong model vtable functions")
        assert [r["receiver_x0"] for r in solver_callback_call_events]==[
            hex(MODEL_PARENT),
            hex(MODEL_CHILD+a*MODEL_CHILD_STRIDE),
            hex(MODEL_CHILD+a*MODEL_CHILD_STRIDE)
        ],(name,idx,"original model receiver provenance")
        assert solver_callback_call_events[0]["arg_w1"]==a,(
            name,idx,"original model provider W1 first image index")
        assert [r["source_original_function_body_executed"] for r in solver_callback_call_events]==[
            True,False,False
        ],(name,idx,"real provider getter executed, child models not executed")
        assert [r["test_stubbed_callee"] for r in solver_callback_call_events]==[
            False,True,True
        ],(name,idx,"only child callbacks are stubbed")
        assert len(original_getter_return_events)==1,(name,idx,"getter returned once")
        assert original_getter_return_events[0]["first_index"]==a,(name,idx,"native first image index preserved")
        assert original_getter_return_events[0]["returned_child_pointer_x0"]==hex(MODEL_CHILD+a*MODEL_CHILD_STRIDE),(
            name,idx,"native source getter indexed wrong child")
        assert all(solver_callback_pcs.count(pc)==1 for pc in range(0x3448d0,0x344900+4,4)),(
            name,idx,"all 13 genuine native getter instructions executed once")
        original_getter_pc_hook_counts.append(solver_callback_pcs.count(ORIGINAL_GETTER))
        assert solver_callback_pcs.count(CALLBACK_FIRST_CALL)==1,(
            name,idx,"source virtual provider +0x28")
        assert solver_callback_pcs.count(CALLBACK_SECOND_CALL)==1,(
            name,idx,"source returned object virtual +0x30")
        assert solver_callback_pcs.count(CALLBACK_THIRD_CALL)==1,(
            name,idx,"source returned object virtual +0x28")
        assert solver_callback_pcs.count(CALLBACK_STATUS_RELOAD)==1,(
            name,idx,"source native original status reread after callbacks")
        assert solver_callback_pcs.count(CALLBACK_STATUS_BRANCH)==1,(
            name,idx,"original status9 decision branch")
        assert vm.reg_read(UC_ARM64_REG_X23)==MODEL_SAMPLES+a*32,(
            name,idx,"native computed first model sample pointer")
        assert vm.reg_read(UC_ARM64_REG_X22)==MODEL_SAMPLES+b*32,(
            name,idx,"native computed second model sample pointer")
        assert struct.unpack("<I",bytes(vm.mem_read(start+128*idx+0x40,4)))[0]==5,(
            name,idx,"native callbacks changed original pair status")
        solver_callback_rows.append({
            "pair_index":idx,
            "source_original_full_status":5,
            "source_original_input_endpoints":[a,b],
            "source_original_first_sample_offset_bytes":a*32,
            "source_original_second_sample_offset_bytes":b*32,
            "source_original_provider_vtable_slot":"0x28",
            "source_original_child_vtable_slots":["0x30","0x28"],
            "original_callback_implementations_test_stubbed":False,
            "original_provider_getter_native_executed":True,
            "original_provider_getter_function_pc":"0x3448d0",
            "original_provider_vtable_original_va":"0x40dc10",
            "original_provider_vtable_getter_slot_va":"0x40dc38",
            "original_provider_getter_selected_child_index":a,
            "original_provider_getter_child_stride_synthetic":MODEL_CHILD_STRIDE,
            "original_provider_getter_returned_child":hex(MODEL_CHILD+a*MODEL_CHILD_STRIDE),
            "original_child_two_virtual_implementations_test_stubbed":True,
            "source_original_three_callback_call_events":list(solver_callback_call_events),
            "source_original_status_reloaded_after_callbacks":True,
            "source_original_status9_branch_taken":True,
            "source_original_stop_pc":hex(CALLBACK_STATUS5_STOP),
            "source_original_pc_count_including_stop":len(solver_callback_pcs),
        })
        # 0x128b90 B.NE → 0x128d84, immediately continue original
        # source instructions with live X21/X19/X29 from the callback
        # caller. Source producer +0x50 and +0x68 both contain empty
        # native three-QWORD std::vector headers for these synthetic
        # AddImage pairs. Actual model callbacks were RET stubs.
        begin_28,end_28,cap_28=struct.unpack("<QQQ",bytes(vm.mem_read(start+idx*128+0x50,24)))
        begin_36,end_36,cap_36=struct.unpack("<QQQ",bytes(vm.mem_read(start+idx*128+0x68,24)))
        assert begin_28==end_28 and begin_36==end_36,(
            name,idx,"test-only virtual callbacks unexpectedly produced residual rows")
        assert vm.reg_read(UC_ARM64_REG_X21)==start+idx*128,(
            name,idx,"original caller status branch did not retain pair base")
        assert vm.reg_read(UC_ARM64_REG_X19)==start+idx*128+0x50,(
            name,idx,"original native 28-byte residual vector receiver")
        assert vm.reg_read(UC_ARM64_REG_X29)==start+idx*128+0x68,(
            name,idx,"original native 36-byte residual vector receiver")
        phase="solver-empty-residual"
        solver_empty_residual_pcs.clear()
        try:
            vm.emu_start(RESIDUAL_EMPTY_START,RESIDUAL_EMPTY_STOP+4,
                         timeout=2_000_000,count=80)
        except Exception:
            print("CHECKPOINT351_RESIDUAL_DIAGNOSTIC",name,idx,
                  [hex(x) for x in solver_empty_residual_pcs],
                  "invalid",invalid[-5:])
            raise
        expected_pcs=[
            0x128d84,0x128d88,0x128d8c,0x128d90,
            0x128d94,0x128d98,0x128d9c,0x128da0,
            0x128da4,0x128ed4,0x128ed8,0x128edc,0x128b10,
        ]
        assert solver_empty_residual_pcs==expected_pcs,(
            name,idx,"source original residual early-empty branch instructions",
            [hex(x) for x in solver_empty_residual_pcs])
        assert vm.reg_read(UC_ARM64_REG_X28)==0,(
            name,idx,"native residual loop accumulator unexpectedly nonzero")
        assert vm.reg_read(UC_ARM64_REG_X21)==start+idx*128+0x58,(
            name,idx,"original 0x128d9c updates x21 to pair nested 28-byte end address")
        solver_empty_residual_rows.append({
            "pair_index":idx,
            "source_original_pair_status":5,
            "source_original_28byte_vector_empty":True,
            "source_original_36byte_vector_empty":True,
            "source_original_first_empty_branch_taken":False,
            "source_original_second_empty_branch_taken":True,
            "source_original_residual_ceres_rows_constructed":0,
            "source_original_branch_stop_pc":hex(RESIDUAL_EMPTY_STOP),
            "source_original_instruction_pcs_including_hook_stop":[hex(p) for p in solver_empty_residual_pcs],
            "source_original_source_pair_record_write_count":0,
            "source_original_callbacks_real_implementation_executed":False,
        })
        phase="solver-loop"
    assert len(solver_callback_rows)==sum(s==5 for s in statuses),(name,"eligible pair callback count")
    assert original_getter_pc_hook_counts==[1]*len(solver_callback_rows),(
        name,"native original getter entry exactly once per eligible pair")
    assert not solver_callback_pair_buffer_writes,(name,"original callback dispatch wrote pair buffers")
    assert len(solver_empty_residual_rows)==len(solver_callback_rows),(
        name,"every status5 source callback path must be followed by empty residual branch")
    assert not solver_empty_residual_pair_writes,(
        name,"original source empty-residual branch wrote pair memory")
    assert bytes(vm.mem_read(start,len(pairs)*128))==after_records,(
        name,"native caller after callbacks modified original source pair record")

    # ORIGINAL finalizer reads estimator+0x270 -> FOV owner.
    # Now execute source ORIGINAL FOUR independent vector transfers
    # from 0x11ec00 through next instruction 0x11ec3c.
    # No intermediate source record/node/triple memory is injected.
    phase="fov"
    vm.reg_write(UC_ARM64_REG_SP,STACK)
    vm.reg_write(UC_ARM64_REG_X19,ESTIMATOR)
    vm.reg_write(UC_ARM64_REG_X22,0)
    vm.reg_write(UC_ARM64_REG_X30,RETURN)
    try:
        vm.emu_start(FOV_COPY_START,FOV_COPY_STOP+4,timeout=7_000_000,count=180000)
    except Exception:
        print("CHECKPOINT344_FOV_DIAGNOSTIC",name,"last",
              [hex(x) for x in pc_trace[-35:]],"invalid",invalid[-5:],"malloc",allocator_sizes[-8:])
        raise
    assert pc_trace[-1]==FOV_COPY_STOP,(name,"FOV deep-copy caller not reached")
    assert fov_calls==[FOV_DEEP_COPY],(name,"original pair copy not called once")
    assert aux24_calls==[AUX_24_COPY],(name,"original aux24 copy not called once")
    assert triplet_calls==[TRIPLET_COPY]*2,(name,"original two triple copy calls not reached")
    fbegin,fend,fcap=struct.unpack("<QQQ",bytes(vm.mem_read(FOV_DEST,24)))
    assert fend-fbegin==len(pairs)*128,(name,"FOV copied source count",hex(fbegin),hex(fend))
    if pairs: assert fbegin != start,(name,"FOV aliases estimator")
    fov_payload=bytes(vm.mem_read(fbegin,len(pairs)*128)) if pairs else b""
    for i in range(len(pairs)):
        source=after_records[128*i:128*(i+1)]
        copied=fov_payload[128*i:128*(i+1)]
        assert source[:0x28]==copied[:0x28],(name,i,"FOV matrix/score differs")
        assert source[0x40:0x4c]==copied[0x40:0x4c],(name,i,"FOV status/endpoints differs")
        assert copied[0x50:0x80]==bytes(48),(name,i,"FOV nested copy descriptor unexpectedly nonempty")
    assert bytes(vm.mem_read(start,len(pairs)*128))==after_records,(name,"FOV deep-copy modified estimator")
    assert bytes(vm.mem_read(PAIR_HEADER,24))==struct.pack("<QQQ",start,end,cap),(name,"FOV copy corrupted estimator header")

    # The original estimator's three graph vector fields are transferred
    # to FOV owner+0x60/+0x78/+0x90. Exact first/second node record
    # semantics are opaque: original native 24-byte nodes can contain
    # pointer-like C++ ordered-tree members. Check count/owner separation
    # and copy by-value fields only where source proves element layout.
    source_aux_counts={}
    dest_aux_counts={}
    for off,src_offset,dst_offset,key,stride in (
        (0x18,0x110,0x60,"node_24",24),
        (0x30,0x128,0x78,"pair_triplets",12),
        (0x48,0x140,0x90,"image_triplets",12),
    ):
        srcbegin,srcend,srccap=struct.unpack("<QQQ",bytes(vm.mem_read(ESTIMATOR+src_offset,24)))
        destbegin,destend,destcap=struct.unpack("<QQQ",bytes(vm.mem_read(FOV_OWNER+dst_offset,24)))
        assert srcbegin<=srcend<=srccap,(name,key,"source aux owner invalid")
        assert destbegin<=destend<=destcap,(name,key,"dest aux owner invalid")
        assert (srcend-srcbegin)%stride==0 and (destend-destbegin)%stride==0,(name,key,"aux stride")
        assert destend-destbegin==srcend-srcbegin,(name,key,"source/dest counts",srcend-srcbegin,destend-destbegin)
        n=(srcend-srcbegin)//stride
        source_aux_counts[key]=n
        dest_aux_counts[key]=(destend-destbegin)//stride
        if n:
            assert srcbegin!=destbegin,(name,key,"FOV native owner aliases estimator")
            if stride==12:
                assert bytes(vm.mem_read(srcbegin,n*stride))==bytes(vm.mem_read(destbegin,n*stride)),(
                    name,key,"source original byte-exact triplet copy")
        if key=="pair_triplets":
            assert n==len(ref_pairs),(name,key,"source graph triplet count")
        if key=="image_triplets":
            assert n==len(ref_images),(name,key,"source graph image triplet count")
        if key=="node_24":
            assert n==vertex_count,(name,key,"source graph node count")
    assert source_aux_counts==dest_aux_counts,(name,"FOV source aux transferred entirely")

    # This source collector is invoked AFTER the registration 0xf1d48
    # would return. We supply ONLY its return W0 and a model vtable
    # stub. Crucially it reads the original finalizer-copy FOV vector
    # constructed on this same native VM, not synthetic gate records.
    phase="gate"
    vm.mem_write(FOV_FAKE_MODEL,struct.pack("<Q",FOV_FAKE_VTABLE))
    vm.mem_write(FOV_FAKE_VTABLE+0x20,struct.pack("<Q",FOV_PREP))
    vm.mem_write(FOV_FAKE_VTABLE+0x40,struct.pack("<Q",FOV_GETTER))
    vm.mem_write(FOV_FOCAL,bytes(4))
    vm.mem_write(STACK+0x70,struct.pack("<Q",FOV_FAKE_MODEL))
    vm.reg_write(UC_ARM64_REG_SP,STACK)
    vm.reg_write(UC_ARM64_REG_X0,1)
    vm.reg_write(UC_ARM64_REG_X21,FOV_OWNER)
    vm.reg_write(UC_ARM64_REG_X19,FOV_FOCAL)
    vm.reg_write(UC_ARM64_REG_X30,RETURN)
    try:
        vm.emu_start(POST_REGISTRATION,FOV_REJECT+4,timeout=4_000_000,count=100000)
    except Exception:
        print("CHECKPOINT345_GATE_DIAGNOSTIC",name,
              "last",[hex(x) for x in gate_pcs[-65:]],
              "invalid",invalid[-5:],"malloc",allocator_sizes[-8:])
        raise
    selected_source=[
        (statuses[i],a,b) for i,(a,b,_,_) in enumerate(pairs)
        if a==0 or b==0
    ]
    # The source-created AddImage status is 5, and graph mutation
    # changes selected native records to 6. Neither satisfies the
    # all-u32-zero FOV acceptance gate.
    expected_accept=not selected_source
    expected_gate_pc=FOV_ACCEPT if expected_accept else FOV_REJECT
    assert gate_stops and gate_stops[-1]==expected_gate_pc,(name,"gate stop",gate_stops,selected_source)
    assert (FOV_COLLECTOR in gate_pcs) and FOV_GATE in gate_pcs,(name,"original collector/gate not run")
    ob,oe,oc=struct.unpack("<QQQ",bytes(vm.mem_read(STACK+0x18,24)))
    assert (oe-ob)%128==0 and (oe-ob)//128==len(selected_source),(name,"native FOV selected count")
    source_output=[
        struct.unpack("<Iii",bytes(vm.mem_read(ob+i*128+0x40,12)))
        for i in range(len(selected_source))
    ]
    assert source_output==selected_source,(name,"original collector statuses",source_output,selected_source)
    assert gate_stub_calls==(["model_virtual_0x20","model_virtual_0x40"] if expected_accept else []),(name,"getter shortcircuit",gate_stub_calls)
    assert struct.unpack("<I",bytes(vm.mem_read(FOV_FOCAL,4)))[0]==(0x42908000 if expected_accept else 0),(name,"FOV gate output")
    assert bytes(vm.mem_read(start,len(pairs)*128))==after_records,(name,"collector modified estimator")
    assert bytes(vm.mem_read(fbegin,len(pairs)*128))==fov_payload,(name,"collector modified FOV source")
    # Repeat registration-W0 FAILED case with the already-created FOV
    # records to confirm native tbz skips the collector/gate entirely.
    if name=="triangle_z30":
        before_count=gate_pcs.count(FOV_COLLECTOR)
        vm.mem_write(FOV_FOCAL,bytes(4))
        vm.reg_write(UC_ARM64_REG_SP,STACK)
        vm.reg_write(UC_ARM64_REG_X0,0)
        vm.reg_write(UC_ARM64_REG_X21,FOV_OWNER)
        vm.reg_write(UC_ARM64_REG_X19,FOV_FOCAL)
        vm.reg_write(UC_ARM64_REG_X30,RETURN)
        vm.emu_start(POST_REGISTRATION,FOV_REJECT+4,timeout=4_000_000,count=100000)
        assert gate_stops[-1]==REG_FAILED,(name,"source failed registration branch")
        assert gate_pcs.count(FOV_COLLECTOR)==before_count,(name,"source collector called despite failed registration")
        assert struct.unpack("<I",bytes(vm.mem_read(FOV_FOCAL,4)))[0]==0,(name,"source failure branch focal mutation")
    return {
        "name":name,
        "synthetic_image_pairs":[list(p) for p in pairs],
        "threshold_float32_bits":bits(threshold),
        "source_original_pair_count":len(pairs),
        "source_original_producer_calls":len(producer_calls)//2,
        "source_original_producer_abi_window_executed":True,
        "source_original_graph_input_aliases_estimator_pair_storage":True,
        "source_original_graph_member_owner_is_estimator_plus_f8":True,
        "source_original_natural_finalizer_graph_bl_executed":True,
        "source_original_graph_struct_not_separate_synthetic_object":True,
        "source_original_graph_threshold_from_caller_f32_bits":bits(10.),
        "source_original_estimator_auxiliary_graph_field_element_counts":{"node_headers":native_header["vertices"],"pair_triangles":native_header["pair_triangles"],"image_triangles":native_header["image_triangles"]},
        "source_original_graph_builder_executed":True,
        "source_original_scorer_executed":bool(ref_pairs),
        "source_graph_pair_record_index_triangles":ref_pairs,
        "source_graph_image_vertex_triangles":ref_images,
        "source_graph_vertex_count":vertex_count,
        "source_original_scorer_float32_bits":scores,
        "source_original_candidate_triangles":expected_candidates,
        "source_original_status6_record_indices":status6_pair_indices,
        "source_original_estimator_statuses":statuses,
        "source_original_estimator_score_bits":score_words,
        "source_original_graph_return_mark_count":count,
        "source_original_fov_copied_statuses":[
            struct.unpack_from("<I",fov_payload,128*i+0x40)[0] for i in range(len(pairs))],
        "source_original_fov_copied_score_bits":[
            struct.unpack_from("<I",fov_payload,128*i+0x24)[0] for i in range(len(pairs))],
        "source_original_source_unchanged_by_fov_copy":True,
        "source_original_estimator_and_fov_storage_separate":bool(pairs),
        "source_original_fov_copy_helper_executed":bool(fov_calls),
        "source_original_solver_per_pair_loop_native_executed":True,
        "source_original_solver_full_0x1287c0_not_executed":True,
        "source_original_solver_loop_reuses_estimator_plus_f8":True,
        "source_original_solver_loop_rows":solver_loop_rows,
        "source_original_solver_eligible_callback_caller_executed":True,
        "source_original_solver_callback_virtual_implementations_test_stubbed":False,
        "source_original_provider_getter_real_arm64_executed":True,
        "source_original_provider_vtable_relocated_from_original_elf":True,
        "source_original_provider_getter_returns_distinct_test_child_pointers":True,
        "source_original_remaining_two_child_methods_test_stubbed":True,
        "source_original_solver_three_virtual_dispatches_per_status5":True,
        "source_original_solver_eligible_callback_rows":solver_callback_rows,
        "source_original_empty_residual_native_arm64_executed":True,
        "source_original_empty_residual_rows":solver_empty_residual_rows,
        "source_original_empty_residual_case_count":len(solver_empty_residual_rows),
        "source_original_empty_residual_pair_memory_writes":len(solver_empty_residual_pair_writes),
        "source_original_empty_residual_callbacks_test_stubbed":True,
        "source_original_empty_residual_child_callbacks_test_stubbed":True,
        "source_original_solver_eligible_callback_count":len(solver_callback_rows),
        "source_original_solver_callback_pair_record_writes":len(solver_callback_pair_buffer_writes),
        "source_original_solver_loop_status5_eligible_count":sum(s==5 for s in statuses),
        "source_original_solver_loop_status6_excluded_count":sum(s==6 for s in statuses),
        "source_original_solver_loop_record_writes":len(solver_loop_pair_buffer_writes),
        "source_original_postgraph_native_function_executed":True,
        "source_original_finalizer_postgraph_direct_bl_executed":True,
        "source_original_postgraph_virtual_model_count_test_stubbed_zero":True,
        "source_original_postgraph_status_field_reads":postgraph_pcs.count(POSTGRAPH_STATUS_LOAD),
        "source_original_postgraph_nonzero_status_filter_taken_count":len(pairs),
        "source_original_postgraph_nested_weight_write_executed":False,
        "source_original_postgraph_pair_record_write_count":len(postgraph_pair_buffer_writes),
        "source_original_postgraph_no_status_5_6_to_zero_on_bounded_path":True,
        "source_original_postgraph_real_camera_model_callbacks_executed":False,
        "source_original_all_four_finalizer_vector_copies_executed":True,
        "source_original_node_24_copy_helper_calls":len(aux24_calls),
        "source_original_triplet_copy_helper_calls":len(triplet_calls),
        "source_original_estimator_aux_counts":source_aux_counts,
        "source_original_fov_aux_counts":dest_aux_counts,
        "source_original_triplet_12byte_copy_byte_exact":True,
        "source_original_full_finalizer_not_executed":True,
        "source_original_imported_member_copy_stubs":member_copy_count,
        "source_original_imported_libm_calls":len(imported_math),
        "source_original_alloc_bytes":allocator_sizes,
        "source_original_total_instruction_count":len(pc_trace),
        "source_original_registration_w0_test_supplied":True,
        "source_original_fov_collector_and_gate_joined_on_source_copy":True,
        "source_original_gate_requested_index":0,
        "source_original_gate_selected_statuses":[q[0] for q in selected_source],
        "source_original_gate_selected_image_pairs":[[q[1],q[2]] for q in selected_source],
        "source_original_gate_accepts":expected_accept,
        "source_original_gate_stop_pc":hex(expected_gate_pc),
        "source_original_gate_focal_result_bits":0x42908000 if expected_accept else 0,
        "source_original_gate_getter_calls":gate_stub_calls,
        "source_original_failed_registration_shortcircuit_executed":name=="triangle_z30",
        "source_original_stop_pc":hex(pc_trace[-1]),
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("elf",type=Path)
    ap.add_argument("--output",type=Path,default=Path("checkpoint352-original-provider-getter.json"))
    args=ap.parse_args()
    raw=args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pins={
        0x11de34:("bl","#0x316e24"),
        0x11de44:("str","w8, [sp, #0x130]"),
        0x11de48:("bl","#0x3171cc"),
        0x316e4c:("stp","w8, w1, [x0, #0x40]"),
        0x3172a4:("sub","sp, sp, #0x130"),
        0x3172e0:("bl","#0x317b28"),
        0x317b48:("bl","#0x318354"),
        0x317428:("bl","#0x318084"),
        0x317574:("ldr","x28, [sp, #0x20]"),
        0x3179d8:("str","w8, [x9]"),
        0x317a2c:("b","#0x3175b0"),
        0x11ec00:("ldr","x21, [x19, #0x270]"),
        0x11ec10:("ldp","x1, x2, [x19, #0xf8]"),
        0x11ec14:("bl","#0x124098"),
        0x11ec18:("ldp","x1, x2, [x19, #0x110]"),
        0x11ec1c:("add","x0, x21, #0x60"),
        0x11ec20:("bl","#0x124880"),
        0x11ec24:("ldp","x1, x2, [x19, #0x128]"),
        0x11ec28:("add","x0, x21, #0x78"),
        0x11ec2c:("bl","#0x12512c"),
        0x11ec30:("ldp","x1, x2, [x19, #0x140]"),
        0x11ec34:("add","x0, x21, #0x90"),
        0x11ec38:("bl","#0x12512c"),
        0x11e920:("add","x22, x19, #0xf8"),
        0x11e928:("fmov","s0, #10.00000000"),
        0x11e92c:("mov","x0, x22"),
        0x11e930:("bl","#0x3172a4"),
        0x11e940:("ldr","x0, [x19, #0x68]"),
        0x11e944:("mov","x1, x22"),
        0x11e950:("bl","#0x11ccfc"),
        0x11cd68:("blr","x8"),
        0x11cd6c:("cmp","w0, #1"),
        0x11cf10:("ldr","w11, [x10, #0x40]"),
        0x11cf14:("cbnz","w11, #0x11cefc"),
        0x128b10:("ldp","x21, x8, [x25]"),
        0x128b14:("add","w28, w19, w28"),
        0x128b18:("add","x20, x20, #1"),
        0x128b1c:("sub","x8, x8, x21"),
        0x128b20:("cmp","x20, x8, asr #7"),
        0x128b24:("b.hs","#0x128ee0"),
        0x128b28:("add","x26, x21, x20, lsl #7"),
        0x128b2c:("mov","x0, x26"),
        0x128b30:("bl","#0x31701c"),
        0x128b34:("tbz","w0, #0, #0x128b0c"),
        0x128b38:("ldpsw","x23, x22, [x26, #0x44]"),
        0x128b3c:("ldr","x8, [x24]"),
        0x128b40:("mov","x0, x24"),
        0x128b44:("add","x19, x26, #0x50"),
        0x128b48:("add","x29, x26, #0x68"),
        0x128b4c:("ldr","x8, [x8, #0x28]"),
        0x128b50:("mov","w1, w23"),
        0x128b54:("blr","x8"),
        0x128b58:("ldr","x8, [sp, #0x4c8]"),
        0x128b5c:("mov","x27, x0"),
        0x128b60:("ldr","x9, [x0]"),
        0x128b64:("add","x23, x8, x23, lsl #5"),
        0x128b68:("add","x22, x8, x22, lsl #5"),
        0x128b6c:("ldr","x8, [x9, #0x30]"),
        0x128b70:("blr","x8"),
        0x128b74:("ldr","x8, [x27]"),
        0x128b78:("mov","x0, x27"),
        0x128b7c:("ldr","x8, [x8, #0x28]"),
        0x128b80:("blr","x8"),
        0x128b84:("ldr","w8, [x26, #0x40]"),
        0x128b88:("add","x21, x21, x20, lsl #7"),
        0x128b8c:("cmp","w8, #9"),
        0x128b90:("b.ne","#0x128d84"),
        0x128d84:("ldr","x8, [x21, #0x70]"),
        0x128d88:("ldr","x9, [x29]"),
        0x128d8c:("subs","x8, x8, x9"),
        0x128d90:("b.ne","#0x129a64"),
        0x128d94:("str","w28, [sp, #0x3c]"),
        0x128d98:("ldr","x28, [x19]"),
        0x128d9c:("ldr","x8, [x21, #0x58]!"),
        0x128da0:("cmp","x8, x28"),
        0x128da4:("b.eq","#0x128ed4"),
        0x128ed4:("mov","w19, wzr"),
        0x128ed8:("ldr","w28, [sp, #0x3c]"),
        0x128edc:("b","#0x128b10"),
        0x3448d0:("sub","sp, sp, #0x40"),
        0x3448d4:("str","x30, [sp, #0x30]"),
        0x3448d8:("tbnz","w1, #0x1f, #0x344904"),
        0x3448dc:("ldp","x8, x9, [x0, #0x28]"),
        0x3448e0:("mov","w0, w1"),
        0x3448e4:("sub","x9, x9, x8"),
        0x3448e8:("lsr","x10, x9, #3"),
        0x3448ec:("cmp","w10, w1"),
        0x3448f0:("b.le","#0x34493c"),
        0x3448f4:("ldr","x0, [x8, x0, lsl #3]"),
        0x3448f8:("ldr","x30, [sp, #0x30]"),
        0x3448fc:("add","sp, sp, #0x40"),
        0x344900:("ret",""),
        0x31701c:("ldr","w9, [x0, #0x40]"),
        0x317020:("mov","w8, #0x6a1"),
        0x317024:("cmp","w9, #0xb"),
        0x317028:("lsr","w8, w8, w9"),
        0x31702c:("cset","w10, lo"),
        0x317030:("and","w0, w10, w8"),
        0x317034:("ret",""),
        0x11cfa8:("str","s0, [x10, x29]"),
        0xf10cc:("tbz","w0, #0, #0xf11e0"),
        0xf10d0:("add","x0, x21, #0x48"),
        0xf10e8:("bl","#0x318770"),
        0xf1100:("ldr","w8, [x9, #0x40]"),
    }
    for pc,expected in pins.items():
        ins=list(cs.disasm(raw[pc:pc+4],pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==expected,(hex(pc),expected,ins)
    results=[run_case(raw,c) for c in CASES]
    report={
        "checkpoint":352,"original_elf_sha256":SHA,
        "source_original_opcode_pins":len(pins),
        "source_original_addimage_graph_and_fov_one_memory_join":True,
        "source_original_real_camera_features_executed":False,
        "source_original_complete_addimage_function_executed":False,
        "source_original_graph_source_input_pair_records_not_synthetically_written":True,
        "source_original_imported_libc_and_libm_stubbed":True,
        "source_original_fov_optimizer_executed":False,
        "source_original_fov_postregistration_gate_source_executed":True,
        "source_original_four_vector_finalizer_complete":True,
        "source_original_postgraph_status_filter_live_join_executed":True,
        "source_original_postgraph_model_count_and_libm_stubbed":True,
        "source_original_solver_pair_status5_6_loop_source_executed":True,
        "source_original_complete_virtual_solver_source_executed":False,
        "source_original_solver_callback_dispatch_original_ARM64_executed":True,
        "source_original_real_solver_model_vtable_targets_executed":False,
        "source_original_solver_empty_nested_residual_shortcircuit_executed":True,
        "source_original_device_pixels_verified":False,
        "cases":results,
    }
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    for r in results:
        print("CHECKPOINT352_CASE_PASS",r["name"],"pairs",r["source_original_pair_count"],
              "triangles",r["source_graph_pair_record_index_triangles"],
              "candidates",r["source_original_candidate_triangles"],
              "mark",r["source_original_status6_record_indices"])
    print("CHECKPOINT352_REAL_PROVIDER_GETTER_SOURCE_PASS",len(results),len(pins))
if __name__=="__main__":
    main()
