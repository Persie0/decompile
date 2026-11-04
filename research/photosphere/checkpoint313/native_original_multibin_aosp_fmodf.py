#!/usr/bin/env python3
"""Checkpoint313 — source-execute GCam multi-bin with original AOSP C fmodf.

Unmodified original ARM64 instruction path from 0x3145c8 through
0x314864 RET and the *actual original* affine projection at 0x313524.
Uses caller-owned preallocated vector buffers, avoiding allocation.
Imported Bionic fmodf() PLT is stubbed to return computed values from the
pinned original Android 13/14 AOSP libm e_fmodf.c source, compiled as a
host-only C reference. The original device's libm binary and any real
physical capture are NOT executed.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ENTRY=0x3145c8
RETURN=0x270000
FMO_PLT=0x3fbf70
AFFINE=0x313524
MAX_BINS=12
SCENARIOS=[
    # label, bin count, original per-bin injected remainders, tolerance,
    # bin step, target phase, x/y, bias, x/y affine coefficients.
    ("zero_bins",0,[],0.5,0.1,0.0,(2,3),0.0,1.0,1.0),
    ("one_eligible",1,[0.0],0.0,0.0,-3.1415927410125732,(2,3),1.0,2.0,1.0),
    ("one_rejected",1,[1.0],0.5,0.0,0.0,(2,3),1.0,2.0,1.0),
    ("three_all_rejected",3,[1.0,2.0,3.0],0.5,0.2,0.0,(3,4),0.0,1.0,2.0),
    ("three_all_eligible",3,[0.0,0.25,0.5],0.5,0.2,0.0,(3,4),0.0,1.0,2.0),
    ("five_first_last",5,[0.0,1.0,2.0,1.0,0.0],0.1,0.2,0.0,(3,4),2.0,1.0,1.0),
    ("six_alternating",6,[0.0,2.0,0.1,3.0,0.2,4.0],0.5,0.3,0.0,(1,2),0.0,2.0,1.0),
    ("six_wrap_favorites",6,[6.2,6.0,5.0,4.0,3.0,0.0],1.4,0.25,1.0,(2,1),1.0,1.0,2.0),
    ("four_equal_boundaries",4,[0.5,0.5001,5.7831854820251465,5.783],0.5,0.0,0.0,(4,3),2.0,0.5,0.5),
    ("eight_all_eligible",8,[0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0],0.0,0.2,-1.0,(3,1),2.0,1.0,0.5),
    ("twelve_mixed",12,[0.0,0.1,1.0,0.2,2.0,0.3,3.0,0.4,4.0,0.5,5.0,0.6],0.6,0.1,0.25,(2,3),0.0,1.0,1.0),
    ("negative_tolerance",3,[0.0,0.1,6.0],-0.1,0.1,0.0,(1,1),1.0,2.0,1.0),
]


def fbits(v):
    return struct.unpack("<I",struct.pack("<f",v))[0]


def valbits(v):
    return struct.unpack("<f",struct.pack("<I",v))[0]


def run_case(binary,scenario,reference_fn):
    from unicorn import Uc,UC_ARCH_ARM64,UC_MODE_ARM,UC_HOOK_CODE
    from unicorn.arm64_const import (
        UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
        UC_ARM64_REG_X3,UC_ARM64_REG_X30,UC_ARM64_REG_SP,
        UC_ARM64_REG_S0,UC_ARM64_REG_S1,UC_ARM64_REG_W0,
        UC_ARM64_REG_W23,UC_ARM64_REG_PC,
    )
    (label,n,rems,tolerance,step,target,xy,bias,cx,cy)=scenario
    assert n<=MAX_BINS and len(rems)==n
    vm=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    vm.mem_map(0x313000,0x4000)
    vm.mem_write(0x313000,binary[0x313000:0x317000])
    vm.mem_map(0x3fb000,0x1000)
    vm.mem_write(FMO_PLT,bytes.fromhex("c0035fd6"))
    vm.mem_map(0x210000,0x3000)
    vm.mem_map(0x230000,0x3000)
    vm.mem_map(0x250000,0x2000)
    vm.mem_map(RETURN,0x1000)
    vm.mem_write(RETURN,bytes.fromhex("c0035fd6"))
    source_vector=0x210000
    dest_vector=0x210080
    source_data=0x211000
    dest_data=0x211800
    for vector,data in [(source_vector,source_data),(dest_vector,dest_data)]:
        vm.mem_write(vector,struct.pack("<QQQ",data,data,data+MAX_BINS*4+64))
    param=0x230000
    coords=0x230100
    cx_base=0x230200
    cy_base=0x230300
    cfg=bytearray(0x50)
    struct.pack_into("<ii",cfg,0,n,4096)
    struct.pack_into("<f",cfg,0x10,bias)
    struct.pack_into("<f",cfg,0x14,step)
    struct.pack_into("<Q",cfg,0x20,cx_base)
    struct.pack_into("<Q",cfg,0x38,cy_base)
    vm.mem_write(param,bytes(cfg))
    vm.mem_write(coords,struct.pack("<ii",*xy))
    vm.mem_write(cx_base,struct.pack("<"+"f"*max(n,1),*([cx]*max(n,1))))
    vm.mem_write(cy_base,struct.pack("<"+"f"*max(n,1),*([cy]*max(n,1))))
    vm.reg_write(UC_ARM64_REG_SP,0x250f00)
    vm.reg_write(UC_ARM64_REG_X0,param)
    vm.reg_write(UC_ARM64_REG_X1,coords)
    vm.reg_write(UC_ARM64_REG_X2,source_vector)
    vm.reg_write(UC_ARM64_REG_X3,dest_vector)
    vm.reg_write(UC_ARM64_REG_S0,fbits(target))
    vm.reg_write(UC_ARM64_REG_S1,fbits(tolerance))
    vm.reg_write(UC_ARM64_REG_X30,RETURN)
    observed={"original_fmod_calls":[],"original_eligible_bins":[],"original_affine_calls":[],"original_affine_returns":[],"original_skipped_bins":[]}
    ended=[]
    pc_trace=[]
    def hook(uc,pc,size,opaque):
        pc_trace.append(hex(pc))
        if pc==RETURN:
            ended.append(pc)
            uc.emu_stop()
        elif pc==FMO_PLT:
            bin_index=int(uc.reg_read(UC_ARM64_REG_W23))
            assert bin_index==len(observed["original_fmod_calls"]),(label,bin_index,observed)
            original_argument=uc.reg_read(UC_ARM64_REG_S0)
            original_modulus=uc.reg_read(UC_ARM64_REG_S1)
            assert original_modulus==0x40c90fdb,(label,hex(original_modulus))
            injected=reference_fn(valbits(original_argument),valbits(original_modulus))
            observed["original_fmod_calls"].append({
                "bin_index":bin_index,
                "original_fmod_argument_f32_bits":original_argument,
                "original_modulus_f32_bits":original_modulus,
                "injected_fmod_return_f32_bits":injected,
            })
            uc.reg_write(UC_ARM64_REG_S0,injected)
        elif pc==0x3146a4:
            observed["original_eligible_bins"].append(uc.reg_read(UC_ARM64_REG_W23))
        elif pc==AFFINE:
            observed["original_affine_calls"].append(uc.reg_read(UC_ARM64_REG_W23))
        elif pc==0x3146b4:
            observed["original_affine_returns"].append(uc.reg_read(UC_ARM64_REG_W0))
        elif pc==0x314658 and len(observed["original_fmod_calls"]):
            # This can be reached from either rejection or after append.
            latest=int(uc.reg_read(UC_ARM64_REG_W23))
            if latest not in observed["original_eligible_bins"]:
                observed["original_skipped_bins"].append(latest)
    vm.hook_add(UC_HOOK_CODE,hook)
    vm.emu_start(ENTRY,0x317000,timeout=2_000_000,count=2000)
    assert ended==[RETURN],(label,pc_trace[-90:])
    assert len(observed["original_fmod_calls"])==n,(label,observed)
    assert observed["original_eligible_bins"]==observed["original_affine_calls"],(label,observed)
    src_begin,src_end,src_capacity=struct.unpack("<QQQ",vm.mem_read(source_vector,24))
    dst_begin,dst_end,dst_capacity=struct.unpack("<QQQ",vm.mem_read(dest_vector,24))
    assert src_begin==source_data and dst_begin==dest_data,(label,src_begin,dst_begin)
    assert src_end<=src_capacity and dst_end<=dst_capacity
    src_len=(src_end-src_begin)//4
    dst_len=(dst_end-dst_begin)//4
    assert src_len==dst_len==len(observed["original_eligible_bins"]),(label,src_len,dst_len,observed)
    src_words=list(struct.unpack("<"+"i"*src_len,vm.mem_read(src_begin,src_len*4))) if src_len else []
    dst_words=list(struct.unpack("<"+"i"*dst_len,vm.mem_read(dst_begin,dst_len*4))) if dst_len else []
    assert src_words==observed["original_eligible_bins"],(label,src_words,observed)
    assert dst_words==observed["original_affine_returns"],(label,dst_words,observed)
    assert set(src_words).isdisjoint(set(observed["original_skipped_bins"])),label
    assert all(0<=v<4096 for v in dst_words)
    return {
        "name":label,
        "bin_count":n,
        "step_f32_bits":fbits(step),
        "target_f32_bits":fbits(target),
        "tolerance_f32_bits":fbits(tolerance),
        "bias_f32_bits":fbits(bias),
        "coefficient_x_f32_bits":fbits(cx),
        "coefficient_y_f32_bits":fbits(cy),
        "coordinates":list(xy),
        "injected_fmod_remainders_f32_bits":[event["injected_fmod_return_f32_bits"] for event in observed["original_fmod_calls"]],
        **observed,
        "original_stored_bin_indices":src_words,
        "original_stored_affine_indices":dst_words,
        "original_completed_at_pc":hex(RETURN),
        "original_executed_instruction_count":len(pc_trace),
        "original_external_allocation_performed":False,
        "original_android_libc_fmodf_executed":False,
    }


def main():
    import ctypes
    ap=argparse.ArgumentParser()
    ap.add_argument("--compiled-aosp-libm",type=Path,required=True)
    ap.add_argument("elf",type=Path)
    ap.add_argument("--output",type=Path,default=Path("checkpoint313-original-multibin-aosp.json"))
    args=ap.parse_args()
    binary=args.elf.read_bytes()
    assert hashlib.sha256(binary).hexdigest()==SHA
    ref=ctypes.CDLL(str(args.compiled_aosp_libm.resolve())).__ieee754_fmodf
    ref.argtypes=[ctypes.c_float,ctypes.c_float]
    ref.restype=ctypes.c_float
    def aosp_fmodf(dividend,divisor):
        return fbits(ref(ctypes.c_float(dividend),ctypes.c_float(divisor)))
    cases=[run_case(binary,s,aosp_fmodf) for s in SCENARIOS]
    total_fmod=sum(len(c["original_fmod_calls"]) for c in cases)
    total_affine=sum(len(c["original_affine_calls"]) for c in cases)
    report={
        "checkpoint":313,
        "original_elf_sha256":SHA,
        "original_function_entry_pc":hex(ENTRY),
        "original_normal_return_sentinel":hex(RETURN),
        "original_angular_fmodf_import_plt_pc":hex(FMO_PLT),
        "original_affine_callee_pc":hex(AFFINE),
        "original_native_full_helper_executed_for_preallocated_vectors":True,
        "original_bionic_fmodf_executed":False,
        "aosp_android13_14_original_c_fmodf_reference_executed":True,
        "aosp_source_git_blob_sha":"1b6bf36f9cba5eeb45bb61943c288310b21248e8",
        "original_actual_device_capture_executed":False,
        "original_native_scenario_count":len(cases),
        "original_total_fmod_calls":total_fmod,
        "original_total_affine_calls":total_affine,
        "cases":cases,
    }
    args.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    compact={
        "checkpoint":313,
        "original_elf_sha256":SHA,
        "original_function_entry_pc":hex(ENTRY),
        "original_normal_return_sentinel":hex(RETURN),
        "original_angular_fmodf_import_plt_pc":hex(FMO_PLT),
        "original_affine_callee_pc":hex(AFFINE),
        "original_native_full_helper_executed_for_preallocated_vectors":True,
        "original_bionic_fmodf_executed":False,
        "aosp_android13_14_original_c_fmodf_reference_executed":True,
        "aosp_source_git_blob_sha":"1b6bf36f9cba5eeb45bb61943c288310b21248e8",
        "original_actual_device_capture_executed":False,
        "original_native_scenario_count":len(cases),
        "original_total_fmod_calls":total_fmod,
        "original_total_affine_calls":total_affine,
        "cases":[{
            k:v for k,v in case.items()
            if k not in ("original_executed_instruction_count",)
        } for case in cases],
    }
    Path("checkpoint313-original-multibin-aosp-compact.json").write_text(
        json.dumps(compact,sort_keys=True,indent=2)+"\n"
    )
    print("CHECKPOINT313_ORIGINAL_AOSP_FMODF_COMPACT_PASS",len(cases),total_fmod,total_affine)

    print("CHECKPOINT313_ORIGINAL_AOSP_FMODF_MULTIBIN_SUMMARY",json.dumps([
        (c["name"],c["bin_count"],c["original_stored_bin_indices"],c["original_stored_affine_indices"])
        for c in cases
    ]))
    print("CHECKPOINT313_ORIGINAL_AOSP_FMODF_MULTIBIN_PASS",len(cases),total_fmod,total_affine)


if __name__=="__main__":
    main()
