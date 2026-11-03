#!/usr/bin/env python3
"""Execute original GCam 8.8.225 ARM64 0x124510 / rosette +0x70.

The source/destination vector objects and 36-byte element payloads are
synthetic and bounded; native allocation branches, copy, vector bookkeeping,
and rosette adapter execute from the SHA-pinned original ELF. The inherited VM
replaces allocator/free/memmove imports with controlled host memory services.
This is not whole-AddImage or physical-device pixel parity.
"""
import hashlib
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/photosphere/checkpoint211"))
from native_worker_probe import VM, SHA

ORIGINAL_SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
assert SHA == ORIGINAL_SHA

STRIDE = 36

def payload(prefix, count):
    return b"".join(struct.pack("<9I", *(
        ((prefix * 0x1010101 + i * 0x1093 + j * 0x110101) & 0xffffffff)
        for j in range(9))) for i in range(count))

def triple(vm, p):
    return list(struct.unpack("<QQQ", bytes(vm.uc.mem_read(p, 24))))

def initialize(vm, count, capacity, prefix):
    assert 0 <= count <= capacity <= 10
    obj = vm.alloc(24)
    if capacity == 0:
        vm.uc.mem_write(obj, bytes(24))
    else:
        data = vm.alloc(capacity * STRIDE)
        vm.uc.mem_write(data, payload(prefix, count) + bytes([0xab])*((capacity-count)*STRIDE))
        vm.uc.mem_write(obj, struct.pack("<3Q",data,data+count*STRIDE,data+capacity*STRIDE))
    return obj

def run_case(name, src_count, dst_count, dst_cap, via_rosette=False):
    vm = VM()
    src = payload(0x29, src_count)
    source = vm.alloc(max(STRIDE, len(src)))
    vm.uc.mem_write(source, src + bytes(STRIDE if not src else 0))
    destination = initialize(vm, dst_count, dst_cap, 0x77)
    old_owner = triple(vm, destination)
    source_before = bytes(vm.uc.mem_read(source, max(STRIDE,len(src))))
    old_bytes = (bytes(vm.uc.mem_read(old_owner[0],dst_count*STRIDE))
                 if dst_count else b"")
    if via_rosette:
        rosette = vm.alloc(0x40)
        vm.uc.mem_write(rosette,bytes(0x40))
        vm.uc.mem_write(rosette,struct.pack("<Q",0x40dc10))
        vm.uc.mem_write(rosette+0x10,struct.pack("<QQ",source,source+len(src)))
        vm.call(0x3454ec,rosette,destination)
    else:
        vm.call(0x124510,destination,source,source+len(src))
    after = triple(vm,destination)
    assert after[0] <= after[1] <= after[2], (name,after)
    if after[0] == 0: assert after == [0,0,0], (name,after)
    else: assert (after[1]-after[0])%STRIDE==0 and (after[2]-after[0])%STRIDE==0
    output = bytes(vm.uc.mem_read(after[0],after[1]-after[0])) if after[0] else b""
    assert output == src, (name,output.hex(),src.hex())
    assert bytes(vm.uc.mem_read(source,max(STRIDE,len(src))))==source_before,(name,"source mutated")
    assert len(output)==src_count*STRIDE,(name,"length")
    result={
        "name":name,"entry":"0x3454ec" if via_rosette else "0x124510",
        "source_count":src_count,"original_destination_count":dst_count,"original_destination_capacity":dst_cap,
        "source_payload_hex":src.hex(),"before_destination_payload_hex":old_bytes.hex(),
        "original_output_payload_hex":output.hex(),
        "original_output_count":len(output)//STRIDE,
        "original_output_capacity":0 if after[0]==0 else (after[2]-after[0])//STRIDE,
        "original_reused_destination_allocation":(old_owner[0]!=0 and after[0]==old_owner[0]),
        "source_preserved":True
    }
    return result

def run_alias_case():
    vm=VM()
    rosette=vm.alloc(0x40)
    vm.uc.mem_write(rosette,bytes(0x40))
    vm.uc.mem_write(rosette,struct.pack("<Q",0x40dc10))
    data=vm.alloc(STRIDE*2)
    src=payload(0x55,2)
    vm.uc.mem_write(data,src)
    vm.uc.mem_write(rosette+0x10,struct.pack("<QQQ",data,data+len(src),data+len(src)))
    before=bytes(vm.uc.mem_read(rosette,0x40))
    vm.call(0x3454ec,rosette,rosette+0x10)
    assert bytes(vm.uc.mem_read(rosette,0x40))==before
    assert bytes(vm.uc.mem_read(data,len(src)))==src
    return {"name":"rosette_self_assignment","entry":"0x3454ec",
            "alias_path_skipped_original_helper":True,"payload_hex":src.hex(),
            "source_unchanged":True}

def main():
    cases=[
        run_case("empty_to_two",2,0,0),
        run_case("two_to_two_reserved_four",2,2,4),
        run_case("one_to_three_reserved_four",3,1,4),
        run_case("four_to_one_reserved_four",1,4,4),
        run_case("one_to_four_reallocate",4,1,1),
        run_case("two_to_zero_reserved_four",0,2,4),
        run_case("empty_to_empty",0,0,0),
        run_case("two_to_two_exact_capacity",2,2,2),
        run_case("rosette_wrapper_two",2,1,1,True),
        run_alias_case()
    ]
    result={
        "checkpoint":292,"original_elf_sha256":SHA,
        "original_executed_native_entries":["0x124510","0x3454ec"],
        "source":"Original GCam 8.8.225 ARM64 on synthetic bounded 36-byte vector fixtures",
        "element_stride_bytes":STRIDE,
        "cases":cases,
        "allocator_free_memmove_imports": "Controlled host VM substitutes for imports; original ARM64 vector logic executes",
        "real_original_estimator_session_executed":False,
        "original_pose_values_calibration_rng_seams_pixels_verified":False
    }
    print("CHECKPOINT292_NATIVE_POSE_VECTOR_BEGIN")
    print(json.dumps(result,separators=(",",":")))
    print("CHECKPOINT292_NATIVE_POSE_VECTOR_END")
    print("CHECKPOINT292_NATIVE_POSE_VECTOR_CASES_PASSED",len(cases))
    Path("checkpoint292-native-pose-vector-fixtures.json").write_text(json.dumps(result,indent=2)+"\n")

if __name__ == "__main__":
    main()
