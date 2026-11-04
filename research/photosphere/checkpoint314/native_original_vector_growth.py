#!/usr/bin/env python3
"""Checkpoint314: execute ORIGINAL Google Camera ARM64 vector growth/reallocation.

The original 0x3145c8..0x314864 multi-bin helper and 0x313524
affine callee run from the SHA-pinned original liblightcycle.so.

Unlike checkpoint312, the two native vector buffers start with small
or zero capacities, intentionally triggering the ORIGINAL
0x3146d0..0x314818 destination/source vector growth branches.

External imported `operator new`, `operator delete`, `memcpy`, and
`fmodf` are intercepted by test-only ABI-correct stubs. Memory
sizes and source/destination copy bytes are supplied by the actual
original ARM64 instructions; Python does not emulate the growth
algorithm itself. No actual Android Bionic libm or allocator executes.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY, EXIT = 0x3145C8, 0x270000
FMO_PLT, NEW_PLT, DELETE_PLT, MEMCPY_PLT = 0x3FBF70, 0x3F19F4, 0x3F1A98, 0x3FBB60
AFFINE = 0x313524
MAX_BINS = 12

# label, bin count, synthetic fmodf return pattern, tolerance,
# initial capacity of both vectors, original filled length,
# array choice, initial contents, original reset behavior.
CASES = [
    ("zero_unallocated",0,[],0.0,0,0,0,0),
    ("one_unallocated",1,[0.0],0.0,0,0,0,0),
    ("two_unallocated",2,[0.0,0.0],0.0,0,0,0,0),
    ("four_unallocated",4,[0.0]*4,0.0,0,0,0,0),
    ("eight_unallocated",8,[0.0]*8,0.0,0,0,0,0),
    ("twelve_unallocated",12,[0.0]*12,0.0,0,0,0,0),
    ("six_alternating_zero",6,[0.0,2.0,0.0,2.0,0.0,2.0],0.5,0,0,0,0),
    ("four_empty_prealloc_one",4,[0.0]*4,0.0,1,0,0,0),
    ("six_empty_prealloc_three",6,[0.0]*6,0.0,3,0,0,0),
    ("six_filled_prealloc_three",6,[0.0]*6,0.0,3,2,21,45),
    ("six_filled_prealloc_one",6,[0.0]*6,0.0,1,1,21,45),
    ("eight_all_rejected",8,[2.0]*8,0.0,0,0,0,0),
]
# Struct: vector { begin: ptr, end: ptr, cap: ptr }. Caller owns
# initial bytes; append and reallocation are executed by original.


def f32_bits(value):
    return struct.unpack("<I", struct.pack("<f",value))[0]


def run_case(elf,case):
    from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
    from unicorn.arm64_const import (
        UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2,
        UC_ARM64_REG_X3, UC_ARM64_REG_X30, UC_ARM64_REG_SP,
        UC_ARM64_REG_W0, UC_ARM64_REG_W23,
        UC_ARM64_REG_S0, UC_ARM64_REG_S1,
    )
    if len(case)==8:
        (name,n,rems,tolerance,initial_capacity,filled,prior_bin,prior_index)=case
        mapped_capacity,mapped_filled=initial_capacity,filled
    elif len(case)==10:
        (name,n,rems,tolerance,initial_capacity,filled,prior_bin,prior_index,
         mapped_capacity,mapped_filled)=case
    else:
        raise ValueError("expected original 8-field or asymmetric 10-field scenario")
    assert n<=MAX_BINS and len(rems)==n
    assert 0<=filled<=initial_capacity and 0<=mapped_filled<=mapped_capacity
    assert max(initial_capacity,mapped_capacity)<=12

    vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    vm.mem_map(0x313000,0x4000)
    vm.mem_write(0x313000,elf[0x313000:0x317000])
    for block in (0x3f1000,0x3fb000):
        vm.mem_map(block,0x1000)
    for plt in (FMO_PLT,NEW_PLT,DELETE_PLT,MEMCPY_PLT):
        vm.mem_write(plt,bytes.fromhex("c0035fd6"))
    vm.mem_map(0x210000,0x3000)
    vm.mem_map(0x230000,0x3000)
    vm.mem_map(0x250000,0x2000)
    vm.mem_map(EXIT,0x1000)
    vm.mem_write(EXIT,bytes.fromhex("c0035fd6"))
    vm.mem_map(0x500000,0x20000)

    source_vec,dest_vec=0x210000,0x210080
    heap_next=0
    allocations={}
    frees=[]
    new_calls=[]
    memcpy_calls=[]
    growth_events=[]
    input_allocations={}
    def allocate(byte_count,kind):
        nonlocal heap_next
        assert byte_count>0 and byte_count<=1024,(name,kind,byte_count)
        assert heap_next<32,(name,heap_next)
        ptr=0x500000+heap_next*0x1000
        heap_next+=1
        allocations[ptr]={"size":byte_count,"kind":kind,"freed":False}
        return ptr
    for vec,kind,val,capacity,old_length in [
        (source_vec,"bin",prior_bin,initial_capacity,filled),
        (dest_vec,"mapped",prior_index,mapped_capacity,mapped_filled),
    ]:
        if capacity:
            ptr=allocate(capacity*4,"initial_"+kind)
            for i in range(old_length):
                vm.mem_write(ptr+i*4,struct.pack("<i",val+i))
            vm.mem_write(vec,struct.pack("<QQQ",ptr,ptr+old_length*4,ptr+capacity*4))
            input_allocations[kind]=ptr
        else:
            vm.mem_write(vec,b"\0"*24)
            input_allocations[kind]=0

    params,coords,cx_ptr,cy_ptr=0x230000,0x230100,0x230200,0x230300
    cfg=bytearray(0x50)
    struct.pack_into("<ii",cfg,0,n,4096)
    struct.pack_into("<f",cfg,0x10,1.0)
    struct.pack_into("<f",cfg,0x14,0.0)  # All bins same phase.
    struct.pack_into("<Q",cfg,0x20,cx_ptr)
    struct.pack_into("<Q",cfg,0x38,cy_ptr)
    vm.mem_write(params,bytes(cfg))
    vm.mem_write(coords,struct.pack("<ii",2,3))
    vm.mem_write(cx_ptr,struct.pack("<"+"f"*max(n,1),*([2.0]*max(n,1))))
    vm.mem_write(cy_ptr,struct.pack("<"+"f"*max(n,1),*([1.0]*max(n,1))))
    vm.reg_write(UC_ARM64_REG_SP,0x250f00)
    vm.reg_write(UC_ARM64_REG_X0,params)
    vm.reg_write(UC_ARM64_REG_X1,coords)
    vm.reg_write(UC_ARM64_REG_X2,source_vec)
    vm.reg_write(UC_ARM64_REG_X3,dest_vec)
    vm.reg_write(UC_ARM64_REG_S0,f32_bits(-3.1415927410125732))
    vm.reg_write(UC_ARM64_REG_S1,f32_bits(tolerance))
    vm.reg_write(UC_ARM64_REG_X30,EXIT)

    observed={"fmod_bins":[],"accepted_bins":[],"mapped_values":[],"copy_events":[],"alloc_events":[],"free_events":[]}
    trace=[]
    ended=[]
    def vector_snapshot(vector):
        beg,end,cap=struct.unpack("<QQQ",vm.mem_read(vector,24))
        if not beg:
            assert end==cap==0,(name,beg,end,cap)
            return {"begin":0,"length":0,"capacity":0}
        assert end>=beg and cap>=end and (end-beg)%4==0 and (cap-beg)%4==0,(name,beg,end,cap)
        return {"begin":beg,"length":(end-beg)//4,"capacity":(cap-beg)//4}
    def hook(uc,pc,size,opaque):
        trace.append(pc)
        if pc==EXIT:
            ended.append(pc)
            uc.emu_stop()
        elif pc==FMO_PLT:
            bin_idx=int(uc.reg_read(UC_ARM64_REG_W23))
            assert bin_idx==len(observed["fmod_bins"]),(name,bin_idx,observed)
            assert uc.reg_read(UC_ARM64_REG_S1)==0x40c90fdb,name
            uc.reg_write(UC_ARM64_REG_S0,f32_bits(rems[bin_idx]))
            observed["fmod_bins"].append(bin_idx)
        elif pc==NEW_PLT:
            requested=uc.reg_read(UC_ARM64_REG_X0)
            # The original calls new once per vector growth branch;
            # record the vector state *before* original next instructions.
            which="mapped" if trace[-2]==0x31471c else "bin" if trace[-2]==0x3147c8 else "unknown"
            ptr=allocate(requested,"operator_new_"+which)
            new_calls.append({"pc":hex(trace[-2]),"bytes":requested,"ptr":ptr,"vector":which})
            uc.reg_write(UC_ARM64_REG_X0,ptr)
        elif pc==MEMCPY_PLT:
            dest=uc.reg_read(UC_ARM64_REG_X0)
            source=uc.reg_read(UC_ARM64_REG_X1)
            count=uc.reg_read(UC_ARM64_REG_X2)
            assert 0<count<=MAX_BINS*4,(name,count)
            original=bytes(uc.mem_read(source,count))
            uc.mem_write(dest,original)
            memcpy_calls.append({"original_bl_pc":hex(trace[-2]),"bytes":count,
                                 "contents_i32":list(struct.unpack("<"+"i"*(count//4),original))})
        elif pc==DELETE_PLT:
            ptr=uc.reg_read(UC_ARM64_REG_X0)
            assert ptr in allocations and not allocations[ptr]["freed"],(name,hex(ptr),allocations)
            allocations[ptr]["freed"]=True
            frees.append(ptr)
            observed["free_events"].append({"ptr":ptr,"original_bl_pc":hex(trace[-2])})
        elif pc==0x3146a4:
            observed["accepted_bins"].append(int(uc.reg_read(UC_ARM64_REG_W23)))
        elif pc==0x3146b4:
            observed["mapped_values"].append(int(uc.reg_read(UC_ARM64_REG_W0)))
        # Observe AFTER the original begin/end and capacity header stores.
        elif pc in (0x31476c,0x31480c):
            which="mapped" if pc==0x31476c else "bin"
            vec=dest_vec if which=="mapped" else source_vec
            growth_events.append({"which":which,"original_pc":hex(pc),
                                  "vector":vector_snapshot(vec)})
    vm.hook_add(UC_HOOK_CODE,hook)
    vm.emu_start(ENTRY,0x317000,timeout=2_000_000,count=3000)
    assert ended==[EXIT],(name,[hex(x) for x in trace[-45:]])

    b=vector_snapshot(source_vec)
    m=vector_snapshot(dest_vec)
    assert b["length"]==m["length"]==len(observed["accepted_bins"]),(name,b,m,observed)
    out_bin=list(struct.unpack("<"+"i"*b["length"],vm.mem_read(b["begin"],4*b["length"]))) if b["length"] else []
    out_mapped=list(struct.unpack("<"+"i"*m["length"],vm.mem_read(m["begin"],4*m["length"]))) if m["length"] else []
    assert out_bin==observed["accepted_bins"],(name,out_bin,observed)
    assert out_mapped==observed["mapped_values"],(name,out_mapped,observed)
    assert len(observed["fmod_bins"])==n,(name,observed)
    assert len(new_calls)==len(growth_events),(name,new_calls,growth_events)

    live={ptr:info for ptr,info in allocations.items() if not info["freed"]}
    expected_live={snap["begin"] for snap in (b,m) if snap["begin"]}
    assert set(live)==expected_live,(name,live,expected_live)
    # Allocation stubs affect only addresses, NEVER original growth logic.
    for event in new_calls:
        assert event["vector"] in ("mapped","bin"),(name,event)
    result={
        "name":name,
        "bin_count":n,
        "initial_vector_capacity":initial_capacity,
        "initial_vector_length":filled,
        "tolerance_f32_bits":f32_bits(tolerance),
        "original_synthetic_fmodf_return_f32_bits":[f32_bits(x) for x in rems],
        "original_fmod_calls":len(observed["fmod_bins"]),
        "original_accepted_bins":out_bin,
        "original_mapped_indices":out_mapped,
        "original_new_calls":[{"vector":v["vector"],"requested_bytes":v["bytes"],"original_bl_pc":v["pc"]} for v in new_calls],
        "original_copy_calls":memcpy_calls,
        "original_deallocation_count":len(frees),
        "original_bin_vector_final_capacity":b["capacity"],
        "original_mapped_vector_final_capacity":m["capacity"],
        "original_growth_events":[{"which":g["which"],"original_pc":g["original_pc"],
                                   "capacity":g["vector"]["capacity"],
                                   "length":g["vector"]["length"]} for g in growth_events],
        "original_normal_return_pc":hex(EXIT),
        "original_full_arm64_vector_growth_instructions_executed":True,
        "original_new_delete_memcpy_were_test_stubs":True,
        "original_bionic_fmodf_executed":False,
    }
    # Keep the checkpoint314 JSON byte-for-byte compatible; the two
    # extra descriptors exist only in new asymmetric checkpoint315 cases.
    if len(case)==10:
        result["initial_mapped_vector_capacity"]=mapped_capacity
        result["initial_mapped_vector_length"]=mapped_filled
    return result

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("elf",type=Path)
    ap.add_argument("--output",type=Path,default=Path("checkpoint314-original-native-vector-growth.json"))
    args=ap.parse_args()
    elf=args.elf.read_bytes()
    assert hashlib.sha256(elf).hexdigest()==SHA
    rows=[run_case(elf,c) for c in CASES]
    total_alloc=sum(len(x["original_new_calls"]) for x in rows)
    total_copy=sum(len(x["original_copy_calls"]) for x in rows)
    total_free=sum(x["original_deallocation_count"] for x in rows)
    report={
        "checkpoint":314,
        "original_elf_sha256":SHA,
        "original_function_entry_pc":hex(ENTRY),
        "original_alloc_import":hex(NEW_PLT),
        "original_copy_import":hex(MEMCPY_PLT),
        "original_free_import":hex(DELETE_PLT),
        "original_fixture_count":len(rows),
        "original_total_allocation_calls":total_alloc,
        "original_total_memcpy_calls":total_copy,
        "original_total_deallocation_calls":total_free,
        "original_full_arm64_vector_growth_executed":True,
        "original_allocator_memcpy_and_fmodf_library_calls_stubbed":True,
        "original_android_device_execution":False,
        "cases":rows,
    }
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print("CHECKPOINT314_NATIVE_GROWTH_CASE_SUMMARY",
          json.dumps([(r["name"],r["original_accepted_bins"],r["original_new_calls"]) for r in rows]))
    print("CHECKPOINT314_NATIVE_VECTOR_GROWTH_PASS",len(rows),total_alloc,total_copy,total_free)

if __name__=="__main__":
    main()
