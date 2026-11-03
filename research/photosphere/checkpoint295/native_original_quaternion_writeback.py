#!/usr/bin/env python3
"""Checkpoint295: execute original GCam ARM64 quaternion-to-pose-matrix writeback.

Executes original instructions 0x129868..0x12980c (including normalization)
and original StandardRosette+0x88 setter 0x34565c. Stops at the first
post-setter instruction 0x129810, before camera focal correction, extra
virtual calls, next-image loop and Ceres/Android error handling.

Synthetic bounded double quaternions, not original Ceres solutions or camera.
"""
import hashlib
import json
import math
import struct
import sys
from pathlib import Path

from unicorn.arm64_const import (
    UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_S8,
    UC_ARM64_REG_X21, UC_ARM64_REG_X22, UC_ARM64_REG_X23,
)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "research/photosphere/checkpoint292"))
from native_original_pose_vector_assign import VM, SHA, STRIDE, initialize, triple, payload

EXPECTED_SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
assert SHA == EXPECTED_SHA


def execute(name, quaternion, count=1, index=0, capacity=None):
    assert len(quaternion) == 4 and all(math.isfinite(x) for x in quaternion)
    capacity = count if capacity is None else capacity
    assert 0 < count <= capacity <= 8 and 0 <= index < count
    vm = VM()
    rosette = vm.alloc(0x40)
    vm.uc.mem_write(rosette, bytes(0x40))
    vm.uc.mem_write(rosette, struct.pack("<Q", 0x40dc10))
    header = initialize(vm, count, capacity, 0x67)
    vm.uc.mem_write(rosette + 0x10, bytes(vm.uc.mem_read(header, 24)))
    before_ptrs = triple(vm, rosette + 0x10)
    original_before = bytes(vm.uc.mem_read(before_ptrs[0], count * STRIDE))
    qp = vm.alloc(32)
    quat_bytes = struct.pack("<4d", *quaternion)
    vm.uc.mem_write(qp, quat_bytes)

    reached = []
    def after_native_setter(v):
        reached.append(True)
        sp = v.uc.reg_read(UC_ARM64_REG_SP)
        matrix = bytes(v.uc.mem_read(sp + 0x70, STRIDE))
        vector = bytes(v.uc.mem_read(before_ptrs[0], count * STRIDE))
        assert vector[index*STRIDE:(index+1)*STRIDE] == matrix, name
        v.uc.reg_write(UC_ARM64_REG_PC, v.ns["RET"])
    vm.overrides[0x129810] = after_native_setter

    # 0x129868 loads quaternion f64 pairs from [x22-16] and [x22],
    # converts each to f32, computes the *native* f32 norm, then
    # constructs nine f32 matrix elements and calls actual rosette+0x88.
    vm.uc.reg_write(UC_ARM64_REG_X22, qp + 16)
    vm.uc.reg_write(UC_ARM64_REG_X23, rosette)
    vm.uc.reg_write(UC_ARM64_REG_X21, index)
    vm.uc.reg_write(UC_ARM64_REG_S8, 0x3f800000)
    vm.call(0x129868)
    assert reached == [True], (name, "native setter not reached")
    after_ptrs = triple(vm, rosette + 0x10)
    assert after_ptrs == before_ptrs, (name, "original native vector resized")
    after = bytes(vm.uc.mem_read(before_ptrs[0], count * STRIDE))
    result = after[index*STRIDE:(index+1)*STRIDE]
    assert after[:index*STRIDE] == original_before[:index*STRIDE], name
    assert after[(index+1)*STRIDE:] == original_before[(index+1)*STRIDE:], name
    assert bytes(vm.uc.mem_read(qp, 32)) == quat_bytes, name
    return {
        "name": name,
        "original_f64_quaternion_wxyz_bits_hex": quat_bytes.hex(),
        "original_f64_quaternion_wxyz_decimal": list(quaternion),
        "original_native_record_index": index,
        "original_native_record_count": count,
        "original_native_capacity": capacity,
        "original_before_all_poses_hex": original_before.hex(),
        "original_after_all_poses_hex": after.hex(),
        "original_matrix_9_f32_bits_hex": result.hex(),
        "original_matrix_9_f32_u32_words": list(struct.unpack("<9I", result)),
        "original_wrote_only_target_index": True,
        "original_rosette_vector_pointers_preserved": True,
    }


def main():
    cases = [
        execute("identity", [1.0,0.0,0.0,0.0]),
        execute("zero_quaternion", [0.0,0.0,0.0,0.0]),
        execute("x_180", [0.0,1.0,0.0,0.0]),
        execute("y_180", [0.0,0.0,1.0,0.0]),
        execute("z_180", [0.0,0.0,0.0,1.0]),
        execute("z_90", [math.sqrt(0.5),0.0,0.0,math.sqrt(0.5)]),
        execute("x_90", [math.sqrt(0.5),math.sqrt(0.5),0.0,0.0]),
        execute("y_90", [math.sqrt(0.5),0.0,math.sqrt(0.5),0.0]),
        execute("mixed_nonunit", [0.3,0.2,-0.4,0.5],count=3,index=1,capacity=5),
        execute("mixed_sign_negated", [-0.3,-0.2,0.4,-0.5],count=3,index=2),
        execute("nonunit_large", [4.0,-3.0,2.0,-1.0],count=2,index=0),
        execute("four_equal", [1.0,1.0,1.0,1.0],count=2,index=1),
        execute("finite_tiny", [1e-8,2e-8,-3e-8,4e-8]),
        execute("finite_mid", [0.0005,-0.0002,0.0003,0.0007]),
        execute("rounding_mix", [0.1234567890123456,-0.9876543210987654,0.00012345678,-0.3141592653589793]),
        execute("all_negative", [-1.0,-0.0,0.0,-0.0]),
    ]
    result = {
        "checkpoint": 295,
        "original_elf_sha256": SHA,
        "original_executed_arm64_entry": "0x129868",
        "original_executed_arm64_range_end": "0x129810 (halted after indexed rosette+0x88)",
        "original_executed_rosette_setter": "0x34565c",
        "original_quaternion_order": "wxyz (four f64; each downcast to f32)",
        "normalization": "f32 length (sequential squared sums) sqrt, if nonzero reciprocal multiply; zero norm left zero",
        "record_stride_bytes": STRIDE,
        "cases": cases,
        "actual_ceres_solver_executed": False,
        "real_capture_image_pose_order_verified": False,
        "source": "Original ARM64 code with bounded synthetic quaternion inputs and host substitutes for memory allocation",
    }
    Path("checkpoint295-original-quaternion-matrix-fixtures.json").write_text(json.dumps(result, indent=2)+"\n")
    print("CHECKPOINT295_NATIVE_QUATERNION_BEGIN")
    print(json.dumps(result, separators=(",",":")))
    print("CHECKPOINT295_NATIVE_QUATERNION_END")
    print("CHECKPOINT295_NATIVE_QUATERN_CASES_PASSED",len(cases))


if __name__ == "__main__":
    main()
