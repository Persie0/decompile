#!/usr/bin/env python3
"""Execute ORIGINAL GCam 8.8.225 ARM64 numerical angular filter fragment.

The original instructions 0x314668..0x3146a0 execute unmodified on a
SHA-pinned liblightcycle.so. Their imported fmodf() is replaced with a
RET-only stub that supplies a DECLARED synthetic single-precision remainder.
No Android Bionic fmodf, full vector-building helper, camera input or
physical device is executed.

This is the source-proven pre-fmod phase and *post-fmod* circular shortest
arc / tolerance branch. Fmod implementation parity is explicitly pending.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY = 0x314668
FMO_CALL = 0x31468C
FMO_PLT = 0x3FBF70
COMPARE_PC = 0x31469C
REJECT_PC = 0x314658
ACCEPT_PC = 0x3146A4
PI_NEG_BITS = 0xC0490FDB
TWO_PI_BITS = 0x40C90FDB

# name, bin index, angular step (f32), target (f32), injected
# fmodf remainder (f32, nonnegative), tolerance (f32), expected route.
CASES = [
    ("exact_zero_tie",0,0.0,-3.1415927410125732,0.0,0.0,"eligible"),
    ("zero_negative_tolerance",0,0.0,0.0,0.0,-0.1,"outside_tolerance"),
    ("small_below",0,1.0,0.0,0.25,0.3,"eligible"),
    ("small_above",0,1.0,0.0,0.25,0.2,"outside_tolerance"),
    ("one_equal_tolerance",1,1.0,-1.0,1.0,1.0,"eligible"),
    ("one_under_tolerance",1,1.0,-1.0,1.0,0.999,"outside_tolerance"),
    ("one_over_tolerance",1,1.0,-1.0,1.0,1.001,"eligible"),
    ("zero_tolerance_nonzero",2,0.25,-1.0,0.5,0.0,"outside_tolerance"),
    ("near_two_pi_accept",0,0.5,0.0,6.0,0.3,"eligible"),
    ("near_two_pi_reject",0,0.5,0.0,6.0,0.2,"outside_tolerance"),
    ("wrap_difference_five",3,0.25,-3.0,5.0,1.2,"outside_tolerance"),
    ("wrap_difference_five_pass",3,0.25,-3.0,5.0,1.3,"eligible"),
    ("pi_exact_equal",1,0.1,1.0,3.1415927410125732,3.1415927410125732,"eligible"),
    ("pi_exact_below",1,0.1,1.0,3.1415927410125732,3.14,"outside_tolerance"),
    ("wrapped_three_pi_over_two",3,0.125,2.5,4.71238899230957,1.6,"eligible"),
    ("wrapped_three_pi_over_two_below",3,0.125,2.5,4.71238899230957,1.5,"outside_tolerance"),
    ("large_bin",128,0.1,0.5,0.75,0.75,"eligible"),
    ("negative_target",2,0.2,-3.0,1.5,1.5,"eligible"),
    ("near_zero_strict_fail",4,0.1,1.0,0.0001,0.0,"outside_tolerance"),
    ("near_zero_small_pass",4,0.1,1.0,0.0001,0.0002,"eligible"),
]


def bits(value):
    return struct.unpack("<I",struct.pack("<f",value))[0]


def main():
    p=argparse.ArgumentParser()
    p.add_argument("elf",type=Path)
    p.add_argument("--output",type=Path,default=Path("checkpoint311-original-angular-filter.json"))
    a=p.parse_args()
    binary=a.elf.read_bytes()
    assert hashlib.sha256(binary).hexdigest()==SHA
    from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
    from unicorn.arm64_const import (
        UC_ARM64_REG_X22,UC_ARM64_REG_W23,UC_ARM64_REG_W29,
        UC_ARM64_REG_S0,UC_ARM64_REG_S1,UC_ARM64_REG_S8,
        UC_ARM64_REG_S9,UC_ARM64_REG_S10,UC_ARM64_REG_S11,
        UC_ARM64_REG_PC, UC_ARM64_REG_Q10, UC_ARM64_REG_Q1,
    )
    expected_pc=[hex(pc) for pc in range(ENTRY,0x3146A4,4)]
    results=[]
    for name,index,step,target,rem,tol,expected_route in CASES:
        assert 0<=index<=1000
        vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
        vm.mem_map(0x314000,0x2000)
        vm.mem_write(0x314000,binary[0x314000:0x316000])
        vm.mem_map(0x3FB000,0x1000)
        vm.mem_write(FMO_PLT,bytes.fromhex("c0035fd6"))  # RET X30
        vm.mem_map(0x210000,0x1000)
        vm.mem_write(0x210014,struct.pack("<f",step))
        vm.reg_write(UC_ARM64_REG_X22,0x210000)
        vm.reg_write(UC_ARM64_REG_W23,index)
        vm.reg_write(UC_ARM64_REG_W29,PI_NEG_BITS)
        vm.reg_write(UC_ARM64_REG_S10,TWO_PI_BITS)
        vm.reg_write(UC_ARM64_REG_S11,bits(0.5))
        vm.reg_write(UC_ARM64_REG_S9,bits(target))
        vm.reg_write(UC_ARM64_REG_S8,bits(tol))
        if name=="exact_zero_tie":
            print("CHECKPOINT311_DEBUG_INITIAL",repr((
                vm.reg_read(UC_ARM64_REG_S10),
                vm.reg_read(UC_ARM64_REG_Q10),
                vm.reg_read(UC_ARM64_REG_S11),
                vm.reg_read(UC_ARM64_REG_S9),
                vm.reg_read(UC_ARM64_REG_S8),
            )))
        seen=[]
        state={"calls":0}
        ended=[]
        def observe(uc,pc,size,ignored):
            seen.append(hex(pc))
            if pc==FMO_PLT:
                state["calls"]+=1
                state["original_fmod_argument_bits"]=uc.reg_read(UC_ARM64_REG_S0)
                state["original_fmod_modulus_bits"]=uc.reg_read(UC_ARM64_REG_S1)
                if name=="exact_zero_tie":
                    print("CHECKPOINT311_DEBUG_IMPORTED",repr((
                        uc.reg_read(UC_ARM64_REG_S0),
                        uc.reg_read(UC_ARM64_REG_S1),
                        uc.reg_read(UC_ARM64_REG_Q1),
                        uc.reg_read(UC_ARM64_REG_S10),
                        uc.reg_read(UC_ARM64_REG_Q10),
                    )))
                uc.reg_write(UC_ARM64_REG_S0,bits(rem))
            elif pc==COMPARE_PC:
                state["original_shortest_arc_bits"]=uc.reg_read(UC_ARM64_REG_S0)
            elif pc in (ACCEPT_PC,REJECT_PC):
                ended.append(pc)
                uc.emu_stop()
        vm.hook_add(UC_HOOK_CODE,observe)
        vm.emu_start(ENTRY,0x315000,timeout=1_000_000,count=30)
        assert len(ended)==1 and state["calls"]==1,(name,ended,state)
        route="eligible" if ended[0]==ACCEPT_PC else "outside_tolerance"
        assert route==expected_route,(name,route,expected_route)
        assert state["original_fmod_modulus_bits"]==TWO_PI_BITS,(name,state)
        assert seen==[hex(pc) for pc in range(ENTRY,FMO_CALL+4,4)]+[hex(FMO_PLT)]+[
            hex(pc) for pc in range(FMO_CALL+4,0x3146A4,4)
        ]+[hex(ended[0])],(name,seen)
        shortest=struct.unpack("<f",struct.pack("<I",state["original_shortest_arc_bits"]))[0]
        assert shortest>=0, (name,shortest)
        results.append({
            "name":name,
            "original_bin_index":index,
            "step_f32_bits":bits(step),
            "target_f32_bits":bits(target),
            "mock_fmod_remainder_f32_bits":bits(rem),
            "tolerance_f32_bits":bits(tol),
            "original_fmod_argument_f32_bits":state["original_fmod_argument_bits"],
            "original_fmod_modulus_f32_bits":state["original_fmod_modulus_bits"],
            "original_shortest_arc_f32_bits":state["original_shortest_arc_bits"],
            "original_route":route,
            "original_next_pc":hex(ended[0]),
            "original_executed_pcs":seen,
            "original_imported_fmodf_stubbed":True,
        })
    report={
        "checkpoint":311,
        "original_elf_sha256":SHA,
        "original_fragment_pc":"0x314668",
        "original_imported_fmodf_call_pc":"0x31468c",
        "original_fmodf_plt_pc":"0x3fbf70",
        "original_shortest_arc_compare_pc":"0x31469c",
        "original_tolerance_rejection_pc":"0x314658",
        "original_eligible_affine_lookup_pc":"0x3146a4",
        "original_native_executed_cases":len(results),
        "original_unmodified_arm64_phase_and_tolerance_executed":True,
        "original_fmodf_import_mocked_with_test_values":True,
        "original_android_bionic_fmodf_executed":False,
        "original_full_geometry_helper_executed":False,
        "original_actual_device_capture_executed":False,
        "cases":results,
    }
    a.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print("CHECKPOINT311_ORIGINAL_ANGULAR_ORACLE",json.dumps([
        (r["name"],r["original_route"],r["original_shortest_arc_f32_bits"])
        for r in results
    ]))
    print("CHECKPOINT311_ORIGINAL_ANGULAR_NATIVE_PASS",len(results))

if __name__=="__main__":main()
