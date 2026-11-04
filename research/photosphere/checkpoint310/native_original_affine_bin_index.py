#!/usr/bin/env python3
"""Execute original GCam 8.8 ARM64 line-bin affine projection 0x313524.

All mapped coefficients, signed coordinates, offsets, bound checks and
FCVTZS instructions execute from the unmodified SHA-pinned original
liblightcycle.so. The original diagnostic handlers are *not* executed:
we stop on their first instruction. No external library math is stubbed
or called along the successful valid-index path.

Original source-backed expression (for valid finite in-range samples):
  trunc_f32(f32(f32(coeff_x[bin]*f32(x))+
                f32(coeff_y[bin]*f32(y))) + offset)
The original native program performs each operation in a distinct
float32 instruction; do not fuse the multiplies and additions.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY = 0x313524
RETURN_SENTINEL = 0x240000
DIAGNOSTICS = {
    0x313598: "negative_bin_diagnostic",
    0x3135d0: "bin_out_of_bounds_diagnostic",
    0x313608: "negative_affine_index_diagnostic",
    0x313640: "affine_index_out_of_bounds_diagnostic",
}
CASES = [
    ("zero",0,100,0,0,0.0,0.0,0.0,0.0,"return_index",0),
    ("nonzero_x_bin1",1,100,3,4,1.0,2.0,0.0,0.0,"return_index",7),
    ("nonzero_y_bin2",2,100,3,4,0.0,0.0,1.25,0.0,"return_index",5),
    ("mixed_affine",1,100,5,3,2.0,1.5,-0.5,0.0,"return_index",8),
    ("positive_fraction_trunc",0,100,3,0,0.0,0.75,0.0,0.0,"return_index",2),
    ("negative_fraction_trunc_zero",0,100,-1,0,0.0,0.75,0.0,0.0,"return_index",0),
    ("negative_integer_result",0,100,-3,0,0.0,1.0,0.0,0.0,"negative_affine_index_diagnostic",None),
    ("upper_exact",0,9,3,0,0.0,3.0,0.0,0.0,"affine_index_out_of_bounds_diagnostic",None),
    ("upper_below",0,10,3,0,0.0,3.0,0.0,0.0,"return_index",9),
    ("upper_one_zero",0,1,0,0,0.0,0.0,0.0,0.0,"return_index",0),
    ("upper_zero_reject",0,0,0,0,0.0,0.0,0.0,0.0,"affine_index_out_of_bounds_diagnostic",None),
    ("bin_negative",-1,100,5,5,2.0,0.0,0.0,0.0,"negative_bin_diagnostic",None),
    ("bin_equal_count",3,100,5,5,2.0,0.0,0.0,0.0,"bin_out_of_bounds_diagnostic",None),
    ("bin_greater_than_count",4,100,5,5,2.0,0.0,0.0,0.0,"bin_out_of_bounds_diagnostic",None),
    ("negative_coords_negative_coeffs",1,100,-4,2,0.0,-2.0,0.5,0.0,"return_index",9),
    ("both_products_positive",2,100,-4,-3,0.0,-0.25,-0.5,0.0,"return_index",2),
    ("fractional_positive_bias",0,100,0,0,0.999,0.0,0.0,0.0,"return_index",0),
    ("negative_fractional_bias_zero",0,100,0,0,-0.9,0.0,0.0,0.0,"return_index",0),
    ("intmin_zero_coeff",0,100,-2147483648,4,0.0,0.0,0.0,0.0,"return_index",0),
    ("intmax_zero_coeff",0,100,2147483647,3,0.0,0.0,0.0,0.0,"return_index",0),
    ("large_finite_index",0,1000000,1000000,0,0.0,0.5,0.0,0.0,"return_index",500000),
    ("constant_positive_trunc",0,100,0,0,10.9,0.0,0.0,0.0,"return_index",10),
    ("second_bin_bias",2,100,5,4,7.0,0.25,0.5,0.0,"return_index",10),
    ("mixed_negative_to_negative",1,100,-7,3,2.0,0.25,-0.5,0.0,"negative_affine_index_diagnostic",None),
]
# Each entry: name, bin_index, exclusive upper index, xy, additive offset,
# current-bin coefficient_x/y, unused placeholder, expected outcome.
# Last placeholder is reserved to keep the native parameter layout explicit.


def run_case(binary, spec):
    from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
    from unicorn.arm64_const import (
        UC_ARM64_REG_SP, UC_ARM64_REG_X0, UC_ARM64_REG_X1,
        UC_ARM64_REG_X30, UC_ARM64_REG_W2, UC_ARM64_REG_W0,
        UC_ARM64_REG_W8, UC_ARM64_REG_PC,
    )
    (name,bin_index,upper,x,y,bias,cx,cy,_unused,expected_kind,expected_word) = spec
    assert -2147483648 <= x <= 2147483647
    assert -2147483648 <= y <= 2147483647
    n=3
    cx_values=[0.0]*n
    cy_values=[0.0]*n
    if 0<=bin_index<n:
        cx_values[bin_index]=cx
        cy_values[bin_index]=cy
    vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    vm.mem_map(0x313000,0x1000)
    vm.mem_write(0x313000,binary[0x313000:0x314000])
    vm.mem_map(0x210000,0x3000)
    vm.mem_map(0x220000,0x1000)
    vm.mem_map(0x230000,0x3000)
    vm.mem_map(0x240000,0x1000)
    vm.mem_write(RETURN_SENTINEL,bytes.fromhex("c0035fd6"))
    param=bytearray(0x50)
    struct.pack_into("<ii",param,0,n,upper)
    struct.pack_into("<f",param,0x10,bias)
    struct.pack_into("<Q",param,0x20,0x230000)
    struct.pack_into("<Q",param,0x38,0x231000)
    vm.mem_write(0x210000,bytes(param))
    vm.mem_write(0x211000,struct.pack("<ii",x,y))
    vm.mem_write(0x230000,struct.pack("<3f",*cx_values))
    vm.mem_write(0x231000,struct.pack("<3f",*cy_values))
    vm.reg_write(UC_ARM64_REG_SP,0x220800)
    vm.reg_write(UC_ARM64_REG_X0,0x210000)
    vm.reg_write(UC_ARM64_REG_X1,0x211000)
    vm.reg_write(UC_ARM64_REG_W2,bin_index & 0xffffffff)
    vm.reg_write(UC_ARM64_REG_X30,RETURN_SENTINEL)
    trace=[]
    end=[]
    def observe(uc,pc,sz,opaque):
        trace.append(pc)
        if pc in DIAGNOSTICS or pc==RETURN_SENTINEL:
            end.append(pc)
            uc.emu_stop()
    vm.hook_add(UC_HOOK_CODE,observe)
    vm.emu_start(ENTRY,0x314000,timeout=1_000_000,count=120)
    assert len(end)==1,(name,[hex(t) for t in trace])
    dest=end[0]
    kind="return_index" if dest==RETURN_SENTINEL else DIAGNOSTICS[dest]
    assert kind==expected_kind,(name,kind,expected_kind)
    raw_word=vm.reg_read(UC_ARM64_REG_W0)
    if kind=="return_index":
        assert raw_word==expected_word,(name,raw_word,expected_word)
        assert 0x313574 in trace and 0x313584 in trace
    report={
        "name":name,
        "bin_count":n,
        "bin_index":bin_index,
        "upper_exclusive":upper,
        "coordinate_x":x,
        "coordinate_y":y,
        "offset_f32_bits":struct.unpack("<I",struct.pack("<f",bias))[0],
        "coefficient_x_f32_bits":struct.unpack("<I",struct.pack("<f",cx))[0],
        "coefficient_y_f32_bits":struct.unpack("<I",struct.pack("<f",cy))[0],
        "original_result_kind":kind,
        "original_terminated_at_pc":hex(dest),
        "original_returned_index":raw_word if kind=="return_index" else None,
        "original_executed_pcs":[hex(v) for v in trace],
        "original_libc_or_other_external_call_executed":False,
    }
    return report

def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint310-original-affine-bin-index.json"))
    a=p.parse_args()
    b=a.elf.read_bytes()
    assert hashlib.sha256(b).hexdigest()==SHA
    result=[run_case(b,c) for c in CASES]
    report={
        "checkpoint":310,
        "original_elf_sha256":SHA,
        "original_lookup_function_pc":hex(ENTRY),
        "original_function_normal_return_sentinel":hex(RETURN_SENTINEL),
        "original_executed_case_count":len(result),
        "original_full_normal_affine_path_executed":True,
        "diagnostic_branch_destinations_entered_not_executed":True,
        "original_external_math_calls_executed":False,
        "original_device_capture_executed":False,
        "cases":result,
    }
    a.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print("CHECKPOINT310_ORIGINAL_AFFINE_EXECUTION_SUMMARY",json.dumps([
        (x["name"],x["original_result_kind"],x["original_returned_index"]) for x in result
    ]))
    print("CHECKPOINT310_ORIGINAL_AFFINE_EXECUTION_PASS",len(result))
if __name__=="__main__":
    main()
