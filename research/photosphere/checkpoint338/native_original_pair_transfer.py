#!/usr/bin/env python3
"""Checkpoint338: execute ORIGINAL ARM64 estimator→FOV 128-byte vector assignment.

Source-original 0x124098–0x12429c accepts X0=FOV owner+0x48 vector header,
X1=estimator+0xf8.begin, X2=estimator+0xf8.end (original caller
0x11ec00..14 and 0x11ee4c..64). Execute unchanged native assignment,
record constructor 0x1246e8, destructor 0x12429c, nested vector assign
helpers and capacity branch. Synthetic pair records only.

Test-only ABI boundaries:
- imported operator new/malloc 0x3f19f4, delete 0x3f1a98,
  memcpy 0x3fbb60, STL opaque +0x28 record member copy
  0x3f1e70 or 0x3f2b70.
Unlike these imports, all native record/vector branch instructions,
nested 28/36 deep-copy functions and output memory are source-executed.
No original registration, pair generation, Ceres or device output runs.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE,UC_HOOK_MEM_INVALID
from unicorn.arm64_const import (
 UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X30,UC_ARM64_REG_SP
)
SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0x124098
CTOR=0x1246e8
DESTROY=0x12429c
ALLOC=0x3f19f4
FREE=0x3f1a98
MEMCPY=0x3fbb60
OPAQUE_COPY=0x3f1e70
OPAQUE_ASSIGN=0x3f2b70
RETURN=0x230100
RET=bytes.fromhex("c0035fd6")
SRC=0x241000
HEADER=0x243000
OLD=0x244000
STACK=0x250800
HEAP=0x260000
CHILD_28=0x270000
CHILD_36=0x271000

def record(status,first,second,seed):
    b=bytearray(128)
    for i in range(0x28):
        b[i]=(i*19+seed)&0xff
    struct.pack_into("<Iii",b,0x40,status,first,second)
    return b

def newvm(original):
    vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    vm.mem_map(0x124000,0x3000)
    vm.mem_write(0x124000,original[0x124000:0x127000])
    for page in (0x3f1000,0x3f2000,0x3fb000):
        vm.mem_map(page,0x1000)
    for pc in (ALLOC,FREE,MEMCPY,OPAQUE_COPY,OPAQUE_ASSIGN):
        vm.mem_write(pc,RET)
    vm.mem_map(0x230000,0x1000)
    vm.mem_write(RETURN,RET)
    vm.mem_map(0x240000,0x10000)
    vm.mem_map(0x250000,0x1000)
    vm.mem_map(0x260000,0x10000)
    vm.mem_map(0x270000,0x3000)
    vm.reg_write(UC_ARM64_REG_SP,STACK)
    vm.reg_write(UC_ARM64_REG_X30,RETURN)
    stats={"pcs":[],"alloc":[],"free":[],"memcpy":[],"opaque_copy":0,
           "opaque_assign":0,"heap":HEAP,"invalid":[]}
    def invalid(u,access,address,size,value,ud):
        stats["invalid"].append([access,hex(address),size,hex(stats["pcs"][-1] if stats["pcs"] else 0)])
        return False
    def hook(u,pc,size,ud):
        stats["pcs"].append(pc)
        if pc==RETURN:
            u.emu_stop()
        elif pc==ALLOC:
            n=u.reg_read(UC_ARM64_REG_X0)
            assert 0<n<16384,n
            at=(stats["heap"]+15)&~15
            stats["heap"]=(at+n+15)&~15
            assert stats["heap"]<0x270000,(at,n)
            u.reg_write(UC_ARM64_REG_X0,at)
            stats["alloc"].append(n)
        elif pc==FREE:
            stats["free"].append(u.reg_read(UC_ARM64_REG_X0))
        elif pc==MEMCPY:
            dest,src,size=(u.reg_read(r) for r in (UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2))
            assert 0<size<=16384,size
            u.mem_write(dest,bytes(u.mem_read(src,size)))
            stats["memcpy"].append(size)
        elif pc==OPAQUE_COPY:
            stats["opaque_copy"]+=1
        elif pc==OPAQUE_ASSIGN:
            stats["opaque_assign"]+=1
    vm.hook_add(UC_HOOK_CODE,hook)
    vm.hook_add(UC_HOOK_MEM_INVALID,invalid)
    return vm,stats

# name, input status list, destination pre-existing count, destination capacity,
# source child row counts for the FIRST source record
CASES=[
 ("empty_to_empty",[],0,0,0,0),
 ("empty_to_reserve2",[],0,2,0,0),
 ("one_new_zero", [0],0,0,0,0),
 ("one_new_status1", [1],0,0,0,0),
 ("one_new_status6", [6],0,0,0,0),
 ("one_new_status_high", [0x80000001],0,0,0,0),
 ("one_new_max_status", [0xffffffff],0,0,0,0),
 ("two_new", [0,5],0,0,0,0),
 ("three_new", [0,6,0xffffffff],0,0,0,0),
 ("one_reserved", [0x12345678],0,3,0,0),
 ("two_reserved", [7,9],0,3,0,0),
 ("one_overwrite", [0x87654321],1,1,0,0),
 ("two_overwrite", [10,0],2,2,0,0),
 ("one_shrink", [5],3,3,0,0),
 ("empty_shrink", [],2,2,0,0),
 ("three_grow_from_one", [0,9,0xffffffff],1,1,0,0),
 ("three_grow_from_two", [0,9,0xffffffff],2,2,0,0),
 ("nested28_new", [0xabcdef01],0,0,2,0),
 ("nested36_new", [5],0,0,0,2),
 ("nested_both_new", [0xffffffff],0,0,2,1),
 ("nested_both_reserved", [0x80000002],0,2,1,2),
 ("nested_both_overwrite", [0x12345678],1,1,2,1),
 ("nested_both_shrink", [9],3,3,1,2),
 ("nested_both_grow_from_one", [0,5],1,1,1,2),
 ("nested_36_expand_reuse", [0,6,9],2,3,0,2),
]

def run(original,case):
    name,statuses,oldn,cap,n28,n36=case
    vm,s=newvm(original)
    before=[]
    for j,status in enumerate(statuses):
        b=record(status,-3+j,11+j,31+j)
        if j==0 and n28:
            payload=bytes((i*17+3)&255 for i in range(n28*28))
            vm.mem_write(CHILD_28,payload)
            struct.pack_into("<QQQ",b,0x50,CHILD_28,CHILD_28+len(payload),CHILD_28+len(payload))
        if j==0 and n36:
            payload=bytes((i*13+7)&255 for i in range(n36*36))
            vm.mem_write(CHILD_36,payload)
            struct.pack_into("<QQQ",b,0x68,CHILD_36,CHILD_36+len(payload),CHILD_36+len(payload))
        vm.mem_write(SRC+j*128,bytes(b))
        before.append(bytes(b))
    original_source=b"".join(before)
    prior=[]
    if cap:
        for j in range(oldn):
            b=record(0x80000000+j,101+j,202+j,9+j)
            prior.append(bytes(b))
            vm.mem_write(OLD+j*128,bytes(b))
        vm.mem_write(HEADER,struct.pack("<QQQ",OLD,OLD+oldn*128,OLD+cap*128))
    else:
        assert oldn==0
        vm.mem_write(HEADER,bytes(24))
    vm.reg_write(UC_ARM64_REG_X0,HEADER)
    vm.reg_write(UC_ARM64_REG_X1,SRC)
    vm.reg_write(UC_ARM64_REG_X2,SRC+128*len(statuses))
    try:
        vm.emu_start(ENTRY,RETURN+4,timeout=2_000_000,count=10000)
    except Exception:
        print("CHECKPOINT338_EXEC_DIAGNOSTIC",name,
              "pcs",[hex(pc) for pc in s["pcs"][-28:]],
              "invalid",s["invalid"][-3:],"alloc",s["alloc"],"free",[hex(x) for x in s["free"]])
        raise
    assert s["pcs"] and s["pcs"][0]==ENTRY and s["pcs"][-1]==RETURN,(name,s["pcs"][-20:])
    if statuses:
        assert vm.mem_read(SRC,len(original_source))==original_source,(name,"source mutated")
    begin,end,end_cap=struct.unpack("<QQQ",bytes(vm.mem_read(HEADER,24)))
    assert end-begin==len(statuses)*128,(name,begin,end,statuses)
    assert end_cap>=end,(name,"dest capacity")
    if cap>=len(statuses):
        assert begin==OLD if cap else begin==end==end_cap==0,(name,begin,cap)
        assert end_cap-begin==cap*128,(name,begin,end_cap,cap)
    else:
        assert begin!=OLD and begin!=SRC and end_cap-begin>=len(statuses)*128
    out=[]
    for i,source in enumerate(before):
        dest=bytes(vm.mem_read(begin+i*128,128))
        assert dest[:0x28]==source[:0x28],(name,i,"f32/pre 40")
        assert dest[0x40:0x4c]==source[0x40:0x4c],(name,i,"status/endpoints")
        for off,source_ptr,n,row_bytes in ((0x50,CHILD_28,n28 if i==0 else 0,28),
                                          (0x68,CHILD_36,n36 if i==0 else 0,36)):
            a,b,c=struct.unpack_from("<QQQ",dest,off)
            if n:
                assert a!=source_ptr and b-a==n*row_bytes and c>=b,(name,i,off,"nested ownership",a,b,c)
                assert bytes(vm.mem_read(a,n*row_bytes))==bytes(vm.mem_read(source_ptr,n*row_bytes)),(name,i,off,"nested payload")
            else:
                assert (a,b,c)==(0,0,0),(name,i,off,a,b,c)
        out.append({"status":struct.unpack_from("<I",dest,0x40)[0],
                    "endpoints":list(struct.unpack_from("<ii",dest,0x44)),
                    "prefix40_hex":dest[:0x28].hex(),
                    "child28_count":n28 if i==0 else 0,"child36_count":n36 if i==0 else 0})
    # Ensure the source record vector and the newly allocated output do NOT
    # alias: this is an assign/deep-copy operation, not a pointer transfer.
    assert begin!=SRC,(name,"original FOV dest aliased estimator source")
    if len(statuses)>cap:
        assert s["opaque_copy"]==len(statuses),(name,s["opaque_copy"],len(statuses))
    else:
        assert s["opaque_copy"]+s["opaque_assign"]>=len(statuses),(name,s["opaque_copy"],s["opaque_assign"])
    if oldn>len(statuses):
        assert 0x12425c in s["pcs"],(name,"surplus record destructor branch")
    return {
        "name":name,"input_source_statuses":statuses,
        "source_existing_destination_count":oldn,
        "source_existing_destination_capacity":cap,
        "source_nested28_count_first":n28,
        "source_nested36_count_first":n36,
        "original_source_record_bytes_unchanged":True,
        "original_source_and_fov_destination_alias":False,
        "source_output_records":out,
        "source_output_capacity_records":(end_cap-begin)//128,
        "source_calls_record_ctor":s["pcs"].count(CTOR),
        "source_calls_vector_destructor":s["pcs"].count(DESTROY),
        "source_calls_opaque_copy":s["opaque_copy"],
        "source_calls_opaque_assign":s["opaque_assign"],
        "source_allocator_bytes":s["alloc"],
        "source_memcpy_bytes":s["memcpy"],
        "source_old_dest_buffer_released":OLD in s["free"],
        "source_surplus_destruction_branch":0x12425c in s["pcs"],
        "source_original_executed_instructions":len(s["pcs"]),
    }

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("elf",type=Path)
    parser.add_argument("--output",type=Path,default=Path("checkpoint338-original-transfer-execution.json"))
    a=parser.parse_args()
    raw=a.elf.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==SHA
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pins={
        0x124098:("stp","x29, x30, [sp, #-0x60]!"),
        0x1240b4:("sub","x22, x2, x1"),
        0x1240c8:("asr","x24, x22, #7"),
        0x1240d4:("b.ls","#0x12415c"),
        0x1240dc:("bl","#0x12429c"),
        0x124140:("bl","#0x1246e8"),
        0x124154:("str","x22, [x19, #8]"),
        0x1241b4:("bl","#0x3f2b70"),
        0x1241d8:("bl","#0x124330"),
        0x1241e4:("bl","#0x124510"),
        0x12420c:("bl","#0x1246e8"),
        0x12424c:("ret",""),
        0x11ec04:("add","x0, x21, #0x48"),
        0x11ec10:("ldp","x1, x2, [x19, #0xf8]"),
        0x11ec14:("bl","#0x124098"),
        0x11ee54:("add","x0, x22, #0x48"),
        0x11ee60:("ldp","x1, x2, [x19, #0xf8]"),
        0x11ee64:("bl","#0x124098"),
    }
    for pc,exp in pins.items():
        inst=list(cs.disasm(raw[pc:pc+4],pc))
        assert len(inst)==1 and (inst[0].mnemonic,inst[0].op_str)==exp,(hex(pc),exp,inst)
    rows=[run(raw,c) for c in CASES]
    result={
        "checkpoint":338,"elf_sha256":SHA,"opcode_pins":len(pins),
        "original_transfer_helper_source_executed":True,
        "original_record_copy_constructor_executed":True,
        "original_source_estimator_to_fov_ownership_bridge_resolved":True,
        "original_registration_producer_executed":False,
        "original_full_alignment_finalizer_executed":False,
        "original_opaque_member_copy_stubbed":True,
        "original_bionic_memory_allocators_stubbed":True,
        "actual_camera_optimizer_executed":False,
        "actual_device_panorama_pixels_executed":False,
        "cases":rows,
    }
    a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    for row in rows:
        print("CHECKPOINT338_TRANSFER_CASE_PASS",row["name"],"statuses",[x["status"] for x in row["source_output_records"]],
              "capacity",row["source_output_capacity_records"],
              "alloc",row["source_allocator_bytes"],"memcpy",row["source_memcpy_bytes"])
    print("CHECKPOINT338_TRANSFER_SOURCE_PASS",len(rows),len(pins))
if __name__=="__main__":main()
