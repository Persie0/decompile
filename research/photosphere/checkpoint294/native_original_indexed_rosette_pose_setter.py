#!/usr/bin/env python3
"""Original GCam 8.8.225 StandardRosette +0x88 indexed 36-byte pose setter.

Execute actual original ARM64 0x34565c in a bounded Unicorn VM. Synthetic
rosette inputs; VM intercepts the original invalid-index error target before
Android exception handling. Does NOT execute the complete Ceres optimizer.
"""
import json
import struct
import sys
from pathlib import Path
from unicorn.arm64_const import UC_ARM64_REG_PC

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "research/photosphere/checkpoint292"))
from native_original_pose_vector_assign import VM, SHA, STRIDE, payload, initialize, triple

EXPECTED_SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
assert SHA == EXPECTED_SHA


def case(name, count, capacity, index, special=False):
    assert 0 <= count <= capacity <= 12 and 0 <= index < 0x8000_0000
    vm = VM()
    rosette = vm.alloc(0x40)
    vm.uc.mem_write(rosette, bytes(0x40))
    vm.uc.mem_write(rosette, struct.pack("<Q", 0x40dc10))
    previous_header = initialize(vm, count, capacity, 0x19)
    vm.uc.mem_write(rosette + 0x10, bytes(vm.uc.mem_read(previous_header,24)))
    before_header = triple(vm,rosette+0x10)
    before = bytes(vm.uc.mem_read(before_header[0],count*STRIDE)) if count else b""
    input_payload = payload(0x52,1)
    if special:
        input_payload = struct.pack("<9I",
            0x7fc01234,0x80000000,0x0,0x3f800000,0x7f800000,
            0xff800000,0x7f800001,0xffffffff,0x00000001)
    src = vm.alloc(STRIDE)
    vm.uc.mem_write(src,input_payload)
    error_hit=[]
    if index >= count:
        def stop_original_out_of_range(v):
            error_hit.append(True)
            v.uc.reg_write(UC_ARM64_REG_PC,v.ns["RET"])
        vm.overrides[0x3456b8]=stop_original_out_of_range
    vm.call(0x34565c,rosette,index,src)
    after_header=triple(vm,rosette+0x10)
    after=bytes(vm.uc.mem_read(after_header[0],count*STRIDE)) if count else b""
    if index < count:
        expected = before[:index*STRIDE]+input_payload+before[(index+1)*STRIDE:]
        assert after==expected,(name,after.hex(),expected.hex())
        assert not error_hit
    else:
        assert error_hit==[True],(name,error_hit)
        assert after==before,(name,"original invalid-index path modified payload")
    assert before_header==after_header, (name,"original indexed setter resized vector")
    assert bytes(vm.uc.mem_read(src,STRIDE))==input_payload,(name,"source changed")
    return {
      "name":name,
      "index":index,
      "count":count,
      "capacity":capacity,
      "original_before_pose_hex":before.hex(),
      "input_pose_hex":input_payload.hex(),
      "original_after_pose_hex":after.hex(),
      "original_error_branch_reached":bool(error_hit),
      "original_android_error_handler_executed":False,
      "rosette_header_preserved":True,
      "input_pose_preserved":True,
    }


def main():
    cases=[
        case("one_first",1,1,0),
        case("two_first",2,2,0),
        case("two_last",2,2,1),
        case("three_middle_capacity_five",3,5,1),
        case("three_first",3,3,0),
        case("three_last",3,4,2),
        case("five_middle",5,7,2),
        case("one_special_float_bits",1,3,0,True),
        case("zero_count_invalid_zero",0,0,0),
        case("count_equal_invalid",3,4,3),
        case("beyond_count_invalid",3,3,7),
        case("one_beyond_invalid",1,2,2),
    ]
    result={
        "checkpoint":294,
        "original_elf_sha256":SHA,
        "actual_original_arm64_method":"0x34565c",
        "vptr":"StandardRosette +0x88",
        "record_stride_bytes":STRIDE,
        "case_count":len(cases),
        "cases":cases,
        "original_android_error_handler_executed":False,
        "negative_index_tested":False,
        "native_global_focal_solver_executed":False,
        "actual_device_or_session_parity_proven":False,
    }
    Path("checkpoint294-original-indexed-pose-fixtures.json").write_text(json.dumps(result,indent=2)+"\n")
    print("CHECKPOINT294_ORIGINAL_INDEXED_SET_BEGIN")
    print(json.dumps(result,separators=(",",":")))
    print("CHECKPOINT294_ORIGINAL_INDEXED_SET_END")
    print("CHECKPOINT294_ORIGINAL_INDEXED_SET_CASES_PASSED",len(cases))


if __name__=="__main__":
    main()
