#!/usr/bin/env python3
"""Execute original StandardRosette+0x90 post-alignment pose update.

The original 0x3456f4 method checks equal pose-vector length and then tail-
calls original 0x124510. Synthetic 36-byte records and host-supplied
allocation/free/memmove imports. The mismatch case is intercepted at the
original failure target 0x345758 BEFORE Android exception/fatal handling.
No whole-session, camera, or device-output parity claims.
"""
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "research/photosphere/checkpoint292"))
from native_original_pose_vector_assign import VM, SHA, STRIDE, payload, triple, initialize

EXPECTED = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
assert SHA == EXPECTED


def case(name, dest_count, dest_cap, src_count, alias=False):
    assert 0 <= dest_count <= dest_cap <= 8 and 0 <= src_count <= 8
    vm = VM()
    rosette = vm.alloc(0x40)
    vm.uc.mem_write(rosette, bytes(0x40))
    vm.uc.mem_write(rosette, struct.pack("<Q", 0x40dc10))
    header = initialize(vm, dest_count, dest_cap, 0x44)
    vm.uc.mem_write(rosette + 0x10, bytes(vm.uc.mem_read(header, 24)))
    dest_before = triple(vm, rosette + 0x10)
    payload_before = (bytes(vm.uc.mem_read(dest_before[0], dest_count*STRIDE))
                      if dest_count else b"")
    if alias:
        assert dest_count == src_count
        source_header = rosette + 0x10
        source_payload = payload_before
    else:
        source_header = initialize(vm, src_count, src_count, 0x77)
        src_triple = triple(vm, source_header)
        source_payload = (bytes(vm.uc.mem_read(src_triple[0], src_count*STRIDE))
                          if src_count else b"")
    source_header_before = bytes(vm.uc.mem_read(source_header, 24))
    stopped_at_original_error = []
    if dest_count != src_count:
        # The native branch at 0x345734 transfers to 0x345758 for unequal
        # counts. Intercept there: do not invoke Android exception handlers.
        def stop_at_original_mismatch(v):
            stopped_at_original_error.append(True)
            v.uc.reg_write(v.ns["REG_PC"] if "REG_PC" in v.ns else __import__(
                "unicorn.arm64_const", fromlist=["UC_ARM64_REG_PC"]
            ).UC_ARM64_REG_PC, v.ns["RET"])
        vm.overrides[0x345758] = stop_at_original_mismatch
    vm.call(0x3456f4, rosette, source_header)
    after = triple(vm, rosette + 0x10)
    result_bytes = bytes(vm.uc.mem_read(after[0],after[1]-after[0])) if after[0] else b""
    if dest_count != src_count:
        assert stopped_at_original_error == [True], (name,"mismatch branch not taken")
        assert after == dest_before and result_bytes == payload_before
    else:
        assert not stopped_at_original_error
        assert result_bytes == source_payload,(name,"original copied payload mismatch")
        assert (after[1]-after[0])//STRIDE==src_count
        assert ((after[0] == dest_before[0]) or (not dest_before[0]))
    assert bytes(vm.uc.mem_read(source_header,24)) == source_header_before, name
    return {
        "name":name,
        "source_count":src_count,
        "original_destination_count":dest_count,
        "original_destination_capacity":dest_cap,
        "source_payload_hex":source_payload.hex(),
        "original_before_destination_payload_hex":payload_before.hex(),
        "original_output_payload_hex":result_bytes.hex(),
        "original_output_count":len(result_bytes)//STRIDE,
        "original_reused_destination_allocation":after[0] == dest_before[0] and after[0] != 0,
        "original_alias_source_and_destination":alias,
        "original_mismatch_error_branch_reached":bool(stopped_at_original_error),
        "original_mismatch_exception_handler_executed":False,
        "original_update_entry":"0x3456f4",
        "original_copy_entry_on_equal_count":"0x124510",
    }


def main():
    cases=[
        case("empty_to_empty",0,0,0),
        case("one_to_one",1,1,1),
        case("two_to_two_reserve_four",2,4,2),
        case("four_to_four",4,4,4),
        case("three_to_three",3,5,3),
        case("self_assignment_two",2,2,2,True),
        case("mismatch_two_dest_one_source",2,3,1),
        case("mismatch_one_dest_three_source",1,1,3),
        case("mismatch_empty_dest_nonempty",0,0,2),
        case("mismatch_two_dest_empty",2,2,0),
    ]
    result={
        "checkpoint":293,
        "original_elf_sha256":SHA,
        "source":"Actual original GCam ARM64 StandardRosette+0x90 with synthetic pose-vector data",
        "actual_original_method_executed":"0x3456f4",
        "actual_original_copy_helper_executed":"0x124510 on non-self equal-count cases",
        "element_stride_bytes":STRIDE,
        "cases":cases,
        "original_android_mismatch_error_handler_executed":False,
        "actual_original_finalizer_executed":False,
        "actual_real_session_or_device_parity_claimed":False,
    }
    Path("checkpoint293-original-postalign-update-fixtures.json").write_text(
        json.dumps(result,indent=2)+"\n")
    print("CHECKPOINT293_ORIGINAL_POSTALIGN_UPDATE_BEGIN")
    print(json.dumps(result,separators=(",",":")))
    print("CHECKPOINT293_ORIGINAL_POSTALIGN_UPDATE_END")
    print("CHECKPOINT293_ORIGINAL_POSTALIGN_UPDATE_CASES_PASSED",len(cases))

if __name__ == "__main__":
    main()
