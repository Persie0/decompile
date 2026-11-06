#!/usr/bin/env python3
"""Checkpoint338: source-execute real original caller→pair vector copy join.

Execute original 0x11ec00–0x11ec18 (finalization) and
0x11ee4c–0x11ee68 (camera update) including the call and
return from original 0x124098, with identical estimator/owner
memory field layout. Also test original pointer-equality
short circuits and the camera-update null-owner guard.

This runs unchanged original ARM64 code, record constructor,
and 128-byte vector assignment; only opaque C++ member copy and
external allocator/memcpy imports are test stubs. No full finalizer,
Ceres, AddImage, image capture or device pixel output is executed.
"""
import argparse,hashlib,json,struct,sys
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_X19,UC_ARM64_REG_X21,UC_ARM64_REG_X22,UC_ARM64_REG_X0
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import native_original_pair_transfer as transfer
SHA=transfer.SHA
MODEL=0x248000
FOV_OWNER=0x249000
DEST=FOV_OWNER+0x48
FINALIZE_START=0x11ec00
FINALIZE_RETURN=0x11ec18
FINALIZE_SKIP=0x11ec3c
UPDATE_START=0x11ee4c
UPDATE_RETURN=0x11ee68
UPDATE_SKIP=0x11ee8c
# name, route, source statuses, prior dest statuses, prior capacity, short circuit
CASES=[
 ("finalize_empty","finalize",[],[],0,None),
 ("finalize_one_zero","finalize",[0],[],0,None),
 ("finalize_highbit","finalize",[0x80000001],[],0,None),
 ("finalize_three","finalize",[0,6,0xffffffff],[],0,None),
 ("finalize_reserved_reassign","finalize",[5,9],[0,1],3,None),
 ("finalize_shrink","finalize",[7],[0,1,6],3,None),
 ("finalize_skip_alias","finalize",[0xffffffff],[0x12345678],1,"alias"),
 ("update_empty","update",[],[],0,None),
 ("update_one_zero","update",[0],[],0,None),
 ("update_full_status","update",[0x12345678,0xffffffff],[],0,None),
 ("update_reserved_reassign","update",[5],[0,6],2,None),
 ("update_shrink","update",[],[1,6],2,None),
 ("update_skip_alias","update",[0x80000000],[0x12345678],1,"alias"),
 ("update_skip_null_owner","update",[0xffffffff],[],0,"null"),
]
def run(original,case):
    name,route,statuses,prior,capacity,skip=case
    vm,stats=transfer.newvm(original)
    vm.mem_map(0x11e000,0x2000)
    vm.mem_write(0x11e000,original[0x11e000:0x120000])
    source_records=[]
    for j,s in enumerate(statuses):
        b=transfer.record(s,-12+j,8+j,11+j)
        vm.mem_write(transfer.SRC+j*128,bytes(b))
        source_records.append(bytes(b))
    original_input=b"".join(source_records)
    if capacity:
        for j,s in enumerate(prior):
            b=transfer.record(s,31+j,51+j,31+j)
            vm.mem_write(transfer.OLD+j*128,bytes(b))
        old_header=struct.pack("<QQQ",transfer.OLD,transfer.OLD+len(prior)*128,transfer.OLD+capacity*128)
    else:
        assert not prior
        old_header=bytes(24)
    vm.mem_write(DEST,old_header)
    vm.mem_write(MODEL+0xf8,struct.pack("<QQQ",transfer.SRC,transfer.SRC+len(statuses)*128,transfer.SRC+len(statuses)*128))
    vm.mem_write(MODEL+0x270,struct.pack("<Q",0 if skip=="null" else FOV_OWNER))
    vm.reg_write(UC_ARM64_REG_X19,MODEL)
    stops={FINALIZE_RETURN,FINALIZE_SKIP} if route=="finalize" else {UPDATE_RETURN,UPDATE_SKIP}
    entry=FINALIZE_START if route=="finalize" else UPDATE_START
    if route=="finalize":
        vm.reg_write(UC_ARM64_REG_X22,DEST if skip=="alias" else 0)
    else:
        vm.reg_write(UC_ARM64_REG_X21,DEST if skip=="alias" else 0)
    trace=[]
    def hook(u,pc,size,ud):
        trace.append(pc)
        if pc in stops:
            u.emu_stop()
    vm.hook_add(UC_HOOK_CODE,hook)
    try:
        vm.emu_start(entry,max(stops)+4,timeout=2_000_000,count=12000)
    except Exception:
        print("CHECKPOINT338_JOIN_DIAGNOSTIC",name,"last",[hex(pc) for pc in stats["pcs"][-30:]],"trace",[hex(pc) for pc in trace[-30:]],"invalid",stats["invalid"])
        raise
    assert trace[0]==entry and trace[-1] in stops,(name,trace[-10:])
    copied=skip is None
    assert trace[-1]==(FINALIZE_RETURN if copied and route=="finalize" else
                       UPDATE_RETURN if copied else
                       FINALIZE_SKIP if route=="finalize" else UPDATE_SKIP),(name,hex(trace[-1]))
    if copied:
        assert transfer.ENTRY in stats["pcs"],(name,"original transfer helper missing")
    else:
        assert transfer.ENTRY not in stats["pcs"],(name,"skip unexpectedly copied")
    begin,end,cap=struct.unpack("<QQQ",bytes(vm.mem_read(DEST,24)))
    if skip:
        assert bytes(vm.mem_read(DEST,24))==old_header,(name,"skipped transfer mutated vector")
        actual=prior
    else:
        assert end-begin==128*len(statuses),(name,begin,end,len(statuses))
        actual=[]
        for j,source in enumerate(source_records):
            dest=bytes(vm.mem_read(begin+j*128,128))
            assert dest[:0x28]==source[:0x28],(name,"source first40 mismatch",j)
            assert dest[0x40:0x4c]==source[0x40:0x4c],(name,"status/endpoints mismatch",j)
            assert dest[0x50:0x80]==bytes(0x30),(name,"empty nested vectors",j)
            actual.append(struct.unpack_from("<I",dest,0x40)[0])
        assert actual==statuses,(name,actual,statuses)
        assert begin!=transfer.SRC,(name,"source dest pointer alias")
    if original_input:
        assert bytes(vm.mem_read(transfer.SRC,len(original_input)))==original_input,(name,"source input mutated")
    return {
        "name":name,"original_route":route,"source_input_statuses":statuses,
        "old_destination_statuses":prior,"old_destination_capacity_records":capacity,
        "original_caller_skip_reason":skip,
        "original_pair_transfer_called":copied,
        "original_stop_pc":hex(trace[-1]),
        "original_source_statuses_unchanged":True,
        "original_output_statuses":actual,
        "source_output_capacity_records":(cap-begin)//128 if begin else 0,
        "source_full_record_copy_constructor_calls":stats["pcs"].count(transfer.CTOR),
        "source_allocator_bytes":stats["alloc"],
        "source_memcpy_bytes":stats["memcpy"],
        "source_original_instruction_count":len(stats["pcs"]),
    }
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("elf",type=Path)
    parser.add_argument("--output",type=Path,default=Path("checkpoint338-original-caller-join.json"))
    args=parser.parse_args()
    original=args.elf.read_bytes()
    assert hashlib.sha256(original).hexdigest()==SHA
    dis=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pins={
        0x11ec00:("ldr","x21, [x19, #0x270]"),
        0x11ec04:("add","x0, x21, #0x48"),
        0x11ec08:("cmp","x0, x22"),
        0x11ec0c:("b.eq","#0x11ec3c"),
        0x11ec10:("ldp","x1, x2, [x19, #0xf8]"),
        0x11ec14:("bl","#0x124098"),
        0x11ee4c:("ldr","x22, [x19, #0x270]"),
        0x11ee50:("cbz","x22, #0x11ee8c"),
        0x11ee54:("add","x0, x22, #0x48"),
        0x11ee58:("cmp","x0, x21"),
        0x11ee5c:("b.eq","#0x11ee8c"),
        0x11ee60:("ldp","x1, x2, [x19, #0xf8]"),
        0x11ee64:("bl","#0x124098"),
    }
    for pc,expected in pins.items():
        ins=list(dis.disasm(original[pc:pc+4],pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==expected,(hex(pc),expected,ins)
    rows=[run(original,c) for c in CASES]
    args.output.write_text(json.dumps({
        "checkpoint":338,"elf_sha256":SHA,"opcode_pins":len(pins),
        "original_source_caller_to_transfer_join_executed":True,
        "original_transfer_full_helper_executed_for_non_skipped_cases":True,
        "source_original_complete_finalizer_executed":False,
        "source_original_camera_producer_executed":False,
        "source_actual_android_device_executed":False,
        "cases":rows,
    },sort_keys=True,indent=2)+"\n")
    for r in rows:
        print("CHECKPOINT338_CALLER_JOIN_CASE_PASS",r["name"],
              "skip",r["original_caller_skip_reason"],
              "statuses",r["original_output_statuses"],
              "stop",r["original_stop_pc"])
    print("CHECKPOINT338_CALLER_JOIN_PASS",len(rows),len(pins))
if __name__=="__main__":main()
