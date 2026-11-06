#!/usr/bin/env python3
"""Checkpoint337 source-original graph-preparation entry+empty fast path.

Attempt full source execution of original 0x317b28–0x318038 including
UNSTUBBED original helper 0x318354 for an empty 128-byte pair-vector.
Only imported allocator/free/memcpy routines are test-only stubs. We
inspect original +0x18 tree-vector, +0x30 triangle output, and +0x48
temporary-vector fields; never claim nonempty graph preparation parity.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE,UC_HOOK_MEM_INVALID
from unicorn.arm64_const import UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X30,UC_ARM64_REG_SP

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
PREP=0x317b28
BUILD=0x318354
RET=0x201f0000
ALLOC=0x3f19f4
FREE=0x3f1a98
MEMCPY=0x3fbb60
DATA=0x20000000
GRAPH=DATA+0x10000
PAIRS=DATA+0x20000
STACK=DATA+0x98000
HEAP=DATA+0xb0000
RETURN_OPCODE=bytes.fromhex("c0035fd6")

def execute(raw,variant):
    vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    start=0x10000
    length=((len(raw)-start+4095)//4096)*4096
    vm.mem_map(start,length)
    vm.mem_write(start,raw[start:])
    vm.mem_map(DATA,0x200000)
    vm.mem_write(RET,RETURN_OPCODE)
    for pc in (ALLOC,FREE,MEMCPY):
        vm.mem_write(pc,RETURN_OPCODE)
    if variant=="zero_null":
        begin=0
    elif variant=="zero_nonnull":
        begin=PAIRS
    else:
        raise AssertionError(variant)
    vm.mem_write(GRAPH,struct.pack("<QQQ",begin,begin,begin))
    vm.mem_write(GRAPH+0x18,struct.pack("<QQQ",0,0,0))
    vm.mem_write(GRAPH+0x30,struct.pack("<QQQ",0,0,0))
    vm.mem_write(GRAPH+0x48,struct.pack("<QQQ",0,0,0))
    before=bytes(vm.mem_read(GRAPH,0x90))
    vm.reg_write(UC_ARM64_REG_X0,GRAPH)
    vm.reg_write(UC_ARM64_REG_X30,RET)
    vm.reg_write(UC_ARM64_REG_SP,STACK)
    stats={"pcs":[],"alloc":[],"memcpy":[],"frees":[],"heap":HEAP,"invalid":[]}
    def unmapped(u,type_,address,size,value,ud):
        stats["invalid"].append([type_,hex(address),size,value,hex(stats["pcs"][-1] if stats["pcs"] else 0)])
        return False
    def hook(u,pc,size,ud):
        stats["pcs"].append(pc)
        if pc==RET:u.emu_stop();return
        if pc==ALLOC:
            size=u.reg_read(UC_ARM64_REG_X0)
            assert 0<size<20000,(variant,size)
            at=(stats["heap"]+15)&~15
            stats["heap"]=at+size+16
            assert stats["heap"]<DATA+0x1f0000
            u.reg_write(UC_ARM64_REG_X0,at)
            stats["alloc"].append(size)
        if pc==FREE:
            stats["frees"].append(u.reg_read(UC_ARM64_REG_X0))
        if pc==MEMCPY:
            dst,src,n=(u.reg_read(r) for r in [UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2])
            assert n>0 and n<20000,(variant,n)
            u.mem_write(dst,bytes(u.mem_read(src,n)))
            stats["memcpy"].append(n)
    vm.hook_add(UC_HOOK_CODE,hook)
    vm.hook_add(UC_HOOK_MEM_INVALID,unmapped)
    try:vm.emu_start(PREP,RET+4,timeout=3_000_000,count=10000)
    except Exception:
        print("CHECKPOINT337_PREP_DIAGNOSTIC",variant,"last",[hex(p) for p in stats["pcs"][-35:]],"invalid",stats["invalid"][-5:],"alloc",stats["alloc"][-5:])
        raise
    assert stats["pcs"] and stats["pcs"][0]==PREP and stats["pcs"][-1]==RET,variant
    assert BUILD in stats["pcs"],(variant,"original build source not executed")
    assert 0x317b70 in stats["pcs"],variant
    assert 0x318038 in stats["pcs"],(variant,"whole preparation did not return")
    after=bytes(vm.mem_read(GRAPH,0x90))
    triplets=struct.unpack_from("<QQQ",after,0x30)
    nodes=struct.unpack_from("<QQQ",after,0x18)
    assert triplets[0]==triplets[1],(variant,triplets)
    assert nodes[0]==nodes[1],(variant,nodes)
    return {
        "case":variant,"input_graph_vector_begin":hex(begin),
        "source_original_builder_executed":True,
        "source_original_preparation_executed_through_return":True,
        "source_original_triangle_output_empty":True,
        "original_builder_pc_0x318354":BUILD in stats["pcs"],
        "original_preparation_pc_0x317b70":0x317b70 in stats["pcs"],
        "original_prepare_return_pc_0x318038":0x318038 in stats["pcs"],
        "original_graph_changed_bytes":[i for i in range(0x90) if before[i]!=after[i]],
        "original_node_vector_header":[hex(x) for x in nodes],
        "original_triangle_vector_header":[hex(x) for x in triplets],
        "original_alloc_sizes":stats["alloc"],
        "original_copy_sizes":stats["memcpy"],
        "original_instruction_count":len(stats["pcs"]),
        "source_original_last_pc":hex(stats["pcs"][-1]),
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint337-graph-preparation.json"))
    args=p.parse_args()
    binary=args.elf.read_bytes()
    assert hashlib.sha256(binary).hexdigest()==SHA
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pins={
        0x317b28:("sub","sp, sp, #0xe0"),
        0x317b48:("bl","#0x318354"),
        0x317b50:("ldr","x10, [x12, #0x30]!"),
        0x317b70:("b.eq","#0x317f48"),
        0x317f48:("mov","x8, x10"),
        0x318018:("b.ne","#0x31803c"),
        0x318038:("ret",""),
    }
    for pc,expected in pins.items():
        ins=list(cs.disasm(binary[pc:pc+4],pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==expected,(hex(pc),expected,ins)
    results=[execute(binary,v) for v in ["zero_null","zero_nonnull"]]
    args.output.write_text(json.dumps({"checkpoint":337,"original_elf_sha256":SHA,
        "opcode_pins":len(pins),"original_complete_empty_graph_preparation_source_executed":True,
        "original_nonempty_graph_preparation_source_executed":False,
        "original_fov_pair_producer_executed":False,
        "original_bionic_allocator_source_executed":False,
        "cases":results},indent=2,sort_keys=True)+"\n")
    for row in results:
        print("CHECKPOINT337_GRAPH_PREP_PASS",row["case"],row["original_instruction_count"],row["original_graph_changed_bytes"])
    print("CHECKPOINT337_GRAPH_PREPARATION_PASS",len(results),len(pins))
if __name__=="__main__":main()
