#!/usr/bin/env python3
"""Checkpoint337 exploratory source-original nonempty graph preparation.

Executes original 0x317b28 and original builder 0x318354 on a
synthetic array of 128-byte pair records. Exact ARM64 instruction
stream unchanged; only libc allocation/memcpy/free are test stubs.

A bounded failure is an explicit diagnostic and is NOT a native
parity proof. The script asserts byte-preserving output only on
source-executed paths that fully return without exception.
"""
import argparse,hashlib,struct,json
from pathlib import Path
from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE,UC_HOOK_MEM_INVALID
from unicorn.arm64_const import UC_ARM64_REG_SP,UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X30
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0x317b28
BUILD=0x318354
FINAL_RET=0x318038
RETURN=0x201f0000
ALLOC=0x3f19f4
FREE=0x3f1a98
MEMCPY=0x3fbb60
RET=bytes.fromhex("c0035fd6")
DATA=0x20000000
CTX=DATA+0x10000
PAIRS=DATA+0x20000
STACK=DATA+0x98000
HEAP=DATA+0xb0000
# name, 128-byte pair record list: (status, first image, second image)
CASES=[
 ("one_0_1",[(0,0,1)]),
 ("two_chain",[(0,0,1),(0,1,2)]),
 ("triangle_3",[(0,0,1),(0,1,2),(0,0,2)]),
 ("triangle_reverse",[(0,0,2),(0,1,2),(0,0,1)]),
 ("triangle_invalid_status",[(0,0,1),(0,1,2),(6,0,2)]),
 ("triangle_reversed_endpoints",[(0,1,0),(0,2,1),(0,2,0)]),
 ("triangle_offset_nodes",[(0,2,5),(0,5,8),(0,2,8)]),
 ("four_square_no_diagonal",[(0,0,1),(0,1,2),(0,2,3),(0,0,3)]),
 ("four_square_one_diagonal",[(0,0,1),(0,1,2),(0,2,3),(0,0,3),(0,0,2)]),
 ("four_clique",[(0,0,1),(0,0,2),(0,0,3),(0,1,2),(0,1,3),(0,2,3)]),
 ("two_disjoint_triangles",[(0,0,1),(0,1,2),(0,0,2),(0,3,4),(0,4,5),(0,3,5)]),
 ("triangle_status1",[(0,0,1),(0,1,2),(1,0,2)]),
 ("triangle_status5",[(0,0,1),(0,1,2),(5,0,2)]),
 ("triangle_status7",[(0,0,1),(0,1,2),(7,0,2)]),
 ("triangle_status9",[(0,0,1),(0,1,2),(9,0,2)]),
 ("triangle_status10",[(0,0,1),(0,1,2),(10,0,2)]),
 ("duplicate_edges",[(0,0,1),(0,0,1),(0,1,2),(0,0,2)]),
 ("triangle_status2",[(0,0,1),(0,1,2),(2,0,2)]),
 ("triangle_status3",[(0,0,1),(0,1,2),(3,0,2)]),
 ("triangle_status4",[(0,0,1),(0,1,2),(4,0,2)]),
 ("triangle_status8",[(0,0,1),(0,1,2),(8,0,2)]),
 ("triangle_status11",[(0,0,1),(0,1,2),(11,0,2)]),
 ("triangle_status12",[(0,0,1),(0,1,2),(12,0,2)]),
 ("triangle_status31",[(0,0,1),(0,1,2),(31,0,2)]),
 ("triangle_high_bit",[(0,0,1),(0,1,2),(0x80000000,0,2)]),
 ("triangle_status_max",[(0,0,1),(0,1,2),(0xffffffff,0,2)]),
 ("duplicate_first_invalid",[(6,0,1),(0,0,1),(0,1,2),(0,0,2)]),
 ("duplicate_second_invalid",[(0,0,1),(6,0,1),(0,1,2),(0,0,2)]),
 ("status7_on_first_edge",[(7,0,1),(0,1,2),(0,0,2)]),
]

def run(raw,c):
    name,pairs=c
    vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    start=0x10000
    length=((len(raw)-start+4095)//4096)*4096
    vm.mem_map(start,length)
    vm.mem_write(start,raw[start:])
    vm.mem_map(DATA,0x200000)
    vm.mem_write(RETURN,RET)
    for addr in (ALLOC,FREE,MEMCPY):vm.mem_write(addr,RET)
    buf=bytearray(128*len(pairs))
    for i,(status,first,second) in enumerate(pairs):
        struct.pack_into("<Iii",buf,128*i+0x40,status,first,second)
    vm.mem_write(PAIRS,bytes(buf))
    vm.mem_write(CTX,struct.pack("<QQQ",PAIRS,PAIRS+len(buf),PAIRS+len(buf)))
    for off in (0x18,0x30,0x48):
        vm.mem_write(CTX+off,struct.pack("<QQQ",0,0,0))
    vm.reg_write(UC_ARM64_REG_X0,CTX)
    vm.reg_write(UC_ARM64_REG_X30,RETURN)
    vm.reg_write(UC_ARM64_REG_SP,STACK)
    heap=HEAP
    pcs=[]; alloc=[]; free=[];memcpy=[];invalid=[]
    def bad(u,access,address,size,value,ud):
        invalid.append([access,hex(address),size,hex(pcs[-1] if pcs else 0)])
        return False
    def hook(u,pc,size,ud):
        nonlocal heap
        pcs.append(pc)
        if pc==RETURN:
            u.emu_stop()
            return
        if pc==ALLOC:
            n=u.reg_read(UC_ARM64_REG_X0)
            assert 0<n<=200000,(name,n)
            dst=(heap+15)&~15
            heap=dst+n+16
            assert heap<DATA+0x1f0000,(name,heap)
            u.reg_write(UC_ARM64_REG_X0,dst)
            alloc.append(n)
        if pc==FREE:
            free.append(u.reg_read(UC_ARM64_REG_X0))
        if pc==MEMCPY:
            dst,src,n=(u.reg_read(r) for r in (UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2))
            assert 0<n<200000,(name,n)
            vm.mem_write(dst,bytes(vm.mem_read(src,n)))
            memcpy.append(n)
    vm.hook_add(UC_HOOK_CODE,hook)
    vm.hook_add(UC_HOOK_MEM_INVALID,bad)
    try:
        vm.emu_start(ENTRY,RETURN+4,timeout=3_000_000,count=30000)
    except Exception:
        print("CHECKPOINT337_NONEMPTY_DIAGNOSTIC",name,"pcs",[hex(x) for x in pcs[-25:]],"invalid",invalid[-5:],"malloc",alloc[-5:])
        raise
    assert pcs[0]==ENTRY and pcs[-1]==RETURN and BUILD in pcs and FINAL_RET in pcs,(name,pcs[-10:])
    pairs_after=bytes(vm.mem_read(PAIRS,len(buf)))
    assert pairs_after==bytes(buf),(name,"source original input pairs overwritten")
    headers={}
    for off,key in [(0x18,"nodes"),(0x30,"triangles"),(0x48,"aux")]:
        begin,end,cap=struct.unpack("<QQQ",bytes(vm.mem_read(CTX+off,24)))
        assert end>=begin and cap>=end,(name,key,begin,end,cap)
        assert end-begin<50000,(name,key)
        headers[key]={"begin":hex(begin),"end":hex(end),"capacity":hex(cap),
          "length_bytes":end-begin,"payload_hex":bytes(vm.mem_read(begin,end-begin)).hex() if end>begin else ""}
    return {"name":name,"source_original_full_graph_prep_executed":True,
        "original_source_input_pair_metadata":pairs,"headers":headers,
        "source_original_alloc_sizes":alloc,"source_original_memcpy_sizes":memcpy,
        "source_original_free_calls":[hex(x) for x in free],
        "source_original_instruction_count":len(pcs),
        "source_original_return_pc":hex(pcs[-1])}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint337-nonempty-preparation.json"))
    args=p.parse_args()
    raw=args.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    c=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,expected in {0x317b48:("bl","#0x318354"),0x317b70:("b.eq","#0x317f48"),0x317ca0:("stp","w11, w10, [x9]")}.items():
        x=list(c.disasm(raw[pc:pc+4],pc))
        assert len(x)==1 and (x[0].mnemonic,x[0].op_str)==expected,(hex(pc),expected,x)
    rows=[run(raw,c) for c in CASES]
    args.output.write_text(json.dumps({"checkpoint":337,"source_elf_sha256":SHA,
      "original_builder_and_preparation_source_executed":True,
      "actual_camera_input_pair_producer_executed":False,
      "original_bionic_allocator_source_executed":False,
      "cases":rows},indent=2,sort_keys=True)+"\n")
    for r in rows:print("CHECKPOINT337_NONEMPTY_PREP_PASS",r["name"],r["source_original_instruction_count"],{k:v["length_bytes"] for k,v in r["headers"].items()})
    print("CHECKPOINT337_NONEMPTY_GRAPH_PASS",len(rows))
if __name__=="__main__":main()
