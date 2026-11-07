#!/usr/bin/env python3
"""Checkpoint341 bounded original ARM64 candidate triangle -> pair-index bridge.

Execute original Google Camera 8.8.225 liblightcycle.so instructions
0x317574..0x3177c4 for ONE candidate triangle, with SYNTHETIC triangle-index candidates, 12-byte
pair-index triplets and per-pair minimum f32 scores. Original ARM64
selection/vector growth runs unmodified up to 0x3177c4. The later outer\nloop over additional triangles is NOT executed here. Only libc malloc/free/memcpy
are TEST-ONLY stubs. Not the complete graph function, not cameras.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_INVALID
from unicorn.arm64_const import (
    UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2,
    UC_ARM64_REG_X24, UC_ARM64_REG_X27, UC_ARM64_REG_X28,
    UC_ARM64_REG_X29, UC_ARM64_REG_SP, UC_ARM64_REG_S8,
)

SHA256="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0x317574
SUCCESS=0x3177c4
NO_PAIRS=0x317a0c
EMPTY_CANDIDATES=0x317a34
OTHER_EARLY=(0x317a18,0x317aa0)
ALLOC=0x3f19f4
FREE=0x3f1a98
MEMCPY=0x3fbb60
RET=bytes.fromhex("c0035fd6")
DATA=0x20000000
TRIPLES=DATA+0x10000
CANDIDATES=DATA+0x20000
MINIMA=DATA+0x30000
SP=DATA+0x90000
HEAP=DATA+0xb0000

# name, list of pair-index triples, candidate triangle indices,
# per-pair MIN f32 score, native threshold
CASES=[
    ("empty_candidates",[(0,1,2)],[],[30.,30.,30.],10.),
    ("one_all_above",[(0,1,2)],[0],[30.,20.,40.],10.),
    ("one_all_below",[(0,1,2)],[0],[1.,5.,10.],10.),
    ("first_only",[(0,1,2)],[0],[11.,10.,3.],10.),
    ("second_only",[(0,1,2)],[0],[5.,11.,10.],10.),
    ("third_only",[(0,1,2)],[0],[10.,5.,11.],10.),
    ("first_second",[(0,1,2)],[0],[11.,12.,10.],10.),
    ("first_third",[(0,1,2)],[0],[11.,10.,12.],10.),
    ("second_third",[(0,1,2)],[0],[10.,11.,12.],10.),
    ("all_equal",[(0,1,2)],[0],[10.,10.,10.],10.),
    ("reordered_members",[(2,0,1)],[0],[30.,20.,40.],10.),
    ("two_triangles",[(0,1,2),(0,2,3)],[0,1],[11.,12.,13.,14.],10.),
    ("two_reversed_candidates",[(0,1,2),(0,2,3)],[1,0],[11.,12.,13.,14.],10.),
    ("overlap_duplicates",[(0,1,2),(2,1,0)],[0,1],[20.,20.,20.],10.),
    ("subset_indices",[(0,1,2),(3,4,5),(6,7,8)],[2,0],[11.,12.,13.,14.,15.,16.,17.,18.,19.],10.),
    ("near_positive_boundary",[(0,1,2)],[0],[10.000000953674316,10.0,9.999999046325684],10.),
    ("negative_zero",[(0,1,2)],[0],[0.,-0.,1.],0.),
    ("low_score_high_index",[(7,0,4)],[0],[12.,0.,0.,0.,14.,0.,0.,15.],10.),
]

def bits(value):
    return struct.unpack("<I",struct.pack("<f",value))[0]

def f32(value):
    return struct.unpack("<f",struct.pack("<f",value))[0]

def expected(triangles,candidates,minima,threshold):
    # This bounded window runs ONE candidate triangle only. The original
    # 0x3177c4 continuation is outside the probe and may iterate later.
    return [pair for pair in triangles[candidates[0]] if f32(minima[pair])>f32(threshold)] if candidates else []

def execute(raw,case):
    name,triples,candidates,minima,threshold=case
    assert all(0<=i<len(triples) for i in candidates)
    assert all(0<=k<len(minima) for tri in triples for k in tri)
    vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    vm.mem_map(0x317000,0x2000)
    vm.mem_write(0x317000,raw[0x317000:0x319000])
    vm.mem_map(0x3f1000,0x2000)
    vm.mem_map(0x3fb000,0x2000)
    vm.mem_map(DATA,0x200000)
    for pc in (ALLOC,FREE,MEMCPY):
        vm.mem_write(pc,RET)
    packed_tri=b"".join(struct.pack("<iii",*t) for t in triples)
    packed_candidates=struct.pack("<"+"i"*len(candidates),*candidates) if candidates else b""
    packed_minima=struct.pack("<"+"f"*len(minima),*minima)
    vm.mem_write(TRIPLES,packed_tri)
    if candidates:
        vm.mem_write(CANDIDATES,packed_candidates)
    vm.mem_write(MINIMA,packed_minima)
    vm.mem_write(SP+0x20,struct.pack("<Q",CANDIDATES))
    vm.mem_write(SP+0x80,struct.pack("<Q",MINIMA))
    vm.mem_write(SP+0x50,bytes(24))
    vm.reg_write(UC_ARM64_REG_SP,SP)
    vm.reg_write(UC_ARM64_REG_X27,TRIPLES)
    vm.reg_write(UC_ARM64_REG_X28,CANDIDATES)
    vm.reg_write(UC_ARM64_REG_X29,CANDIDATES+4*len(candidates))
    vm.reg_write(UC_ARM64_REG_X24,CANDIDATES+4*len(candidates))
    vm.reg_write(UC_ARM64_REG_S8,bits(threshold))
    statistics={"alloc":[],"copies":[],"free":[],"heap":HEAP}
    pcs=[]
    invalid=[]
    def invalid_hook(u,access,addr,size,value,unused):
        invalid.append([access,hex(addr),size,hex(pcs[-1] if pcs else 0)])
        return False
    def hook(u,pc,size,unused):
        pcs.append(pc)
        if pc in (SUCCESS,NO_PAIRS,EMPTY_CANDIDATES,*OTHER_EARLY):
            u.emu_stop()
            return
        if pc==ALLOC:
            amount=u.reg_read(UC_ARM64_REG_X0)
            assert 0<amount<=4096,(name,amount)
            address=(statistics["heap"]+15)&~15
            statistics["heap"]=(address+amount+15)&~15
            assert statistics["heap"]<DATA+0x180000
            statistics["alloc"].append(amount)
            u.reg_write(UC_ARM64_REG_X0,address)
        elif pc==FREE:
            statistics["free"].append(u.reg_read(UC_ARM64_REG_X0))
        elif pc==MEMCPY:
            dst,src,count=(u.reg_read(r) for r in (UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2))
            assert 0<count<=4096,(name,"memcpy",count)
            u.mem_write(dst,bytes(u.mem_read(src,count)))
            statistics["copies"].append(count)
    vm.hook_add(UC_HOOK_CODE,hook)
    vm.hook_add(UC_HOOK_MEM_INVALID,invalid_hook)
    try:
        vm.emu_start(ENTRY,0x317b28,timeout=2_000_000,count=2500)
    except Exception:
        print("CHECKPOINT341_DYNAMIC_DIAGNOSTIC",name,"pcs",[hex(x) for x in pcs[-35:]],"invalid",invalid[-5:],"alloc",statistics["alloc"])
        raise
    assert pcs and pcs[0]==ENTRY,(name,pcs)
    a,b=struct.unpack("<QQ",bytes(vm.mem_read(SP+0x50,16)))
    selected=[]
    if a:
        assert b>=a and (b-a)%4==0 and (b-a)//4<=3*len(candidates),(name,hex(a),hex(b))
        if b>a:
            selected=list(struct.unpack("<"+"i"*((b-a)//4),bytes(vm.mem_read(a,b-a))))
    want=expected(triples,candidates,minima,threshold)
    assert selected==want,(name,selected,want,"pcs",[hex(x) for x in pcs[-16:]])
    if want:
        assert pcs[-1]==SUCCESS,(name,hex(pcs[-1]))
    elif not candidates:
        assert pcs[-1]==EMPTY_CANDIDATES,(name,hex(pcs[-1]))
    else:
        assert pcs[-1] in (NO_PAIRS,0x317a18),(name,hex(pcs[-1]))
    assert bytes(vm.mem_read(TRIPLES,len(packed_tri)))==packed_tri
    if candidates:
        assert bytes(vm.mem_read(CANDIDATES,len(packed_candidates)))==packed_candidates
    assert bytes(vm.mem_read(MINIMA,len(packed_minima)))==packed_minima
    return {
        "name":name,
        "synthetic_triangle_pair_indices":[list(t) for t in triples],
        "synthetic_candidate_triangle_indices":candidates,
        "synthetic_record_minimum_score_bits":[bits(s) for s in minima],
        "threshold_f32_bits":bits(threshold),
        "original_output_pair_record_indices":selected,
        "original_stop_pc":hex(pcs[-1]),
        "original_source_instruction_count":len(pcs),
        "original_source_malloc_bytes":statistics["alloc"],
        "original_source_memcpy_bytes":statistics["copies"],
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint341-original-index-transfer.json"))
    args=p.parse_args()
    data=args.elf.read_bytes()
    assert hashlib.sha256(data).hexdigest()==SHA256
    decoder=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pins={
        0x317574:("ldr","x28, [sp, #0x20]"),
        0x3175b0:("ldrsw","x20, [x28, x29, lsl #2]"),
        0x3175c0:("madd","x19, x20, x23, x27"),
        0x3175c8:("ldr","s0, [x21, x8, lsl #2]"),
        0x3175cc:("fcmp","s0, s8"),
        0x3175d0:("b.le","#0x317610"),
        0x3175f8:("ldr","s0, [x21, x8, lsl #2]"),
        0x3176e4:("ldr","s0, [x9, x8, lsl #2]"),
        0x3177c0:("b.eq","#0x317a0c"),
    }
    for pc,exp in pins.items():
        rows=list(decoder.disasm(data[pc:pc+4],pc))
        assert len(rows)==1 and (rows[0].mnemonic,rows[0].op_str)==exp,(hex(pc),exp,rows)
    results=[execute(data,c) for c in CASES]
    report={
        "checkpoint":341,
        "original_elf_sha256":SHA256,
        "original_opcode_pins":len(pins),
        "source_original_index_transfer_executed":True,
        "source_original_full_graph_partition_executed":False,\n        "source_original_all_candidate_iteration_executed":False,
        "source_original_candidate_triplets_synthetic":True,
        "source_original_imported_allocator_memcpy_stubbed":True,
        "cases":results,
    }
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    for row in results:
        print("CHECKPOINT341_TRANSFER_CASE_PASS",row["name"],row["original_output_pair_record_indices"],row["original_stop_pc"])
    print("CHECKPOINT341_ORIGINAL_INDEX_TRANSFER_PASS",len(results),len(pins))

if __name__=="__main__":
    main()
