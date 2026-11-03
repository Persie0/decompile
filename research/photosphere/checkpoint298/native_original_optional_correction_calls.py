#!/usr/bin/env python3
"""Execute original LinearCamera optional correction project/unproject ABI.

Original GCam 8.8.225 SHA-pinned ARM64 methods 0x331b54 and 0x331c38
run unmodified. A declared synthetic callback object supplies only the
optional correction virtual +0x20 / +0x28 implementation. It is NOT a
claimed original correction class or real-lens distortion formula.
The original constructor uses a host tanf proxy, not Bionic math.
"""
import json,math,struct,sys
from pathlib import Path
from unicorn.arm64_const import (
    UC_ARM64_REG_S0,UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
)
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"research/photosphere/checkpoint218"))
from native_linear_clone_probe import VM,SHA,bits,value
assert SHA=="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
VPTR=0x40d540
PROJECT=0x331b54
UNPROJECT=0x331c38
Q=struct.Struct("<2f")
R=struct.Struct("<3f")
I=struct.Struct("<2I")
J=struct.Struct("<3I")
SENTINEL2=[0xa1a2a3a4,0xb1b2b3b4]
SENTINEL3=[0xa1a2a3a4,0xb1b2b3b4,0xc1c2c3c4]

def one(name,operation,input_data,behavior,correction=True,correction_success=True):
    vm=VM()
    assert vm.u64(VPTR+0x80)==PROJECT
    assert vm.u64(VPTR+0x88)==UNPROJECT
    tanf_stub=vm.ns["RET"]+0x480
    vm.uc.mem_write(0x415188,struct.pack("<Q",tanf_stub))
    def tanf(v):
        arg=v.uc.reg_read(UC_ARM64_REG_S0)
        v.uc.reg_write(UC_ARM64_REG_S0,bits(math.tan(value(arg))))
        v.ret()
    vm.overrides[tanf_stub]=tanf
    camera=vm.alloc(0x38)
    vm.uc.reg_write(UC_ARM64_REG_S0,bits(62.0))
    vm.call(0x331344,camera,1600,1200)
    assert vm.u64(camera)==VPTR
    assert vm.u64(camera+0x30)==0
    camera_before=bytes(vm.uc.mem_read(camera,0x38))
    calls=[]

    correction_ptr=vm.alloc(0x20)
    correction_vtable=vm.alloc(0x60)
    project_stub=vm.ns["RET"]+0x580
    unproject_stub=vm.ns["RET"]+0x5a0
    if correction:
        vm.uc.mem_write(correction_ptr,struct.pack("<Q",correction_vtable))
        vm.uc.mem_write(correction_vtable+0x20,struct.pack("<Q",project_stub))
        vm.uc.mem_write(correction_vtable+0x28,struct.pack("<Q",unproject_stub))
        vm.uc.mem_write(camera+0x30,struct.pack("<Q",correction_ptr))
    correction_object_before=bytes(vm.uc.mem_read(correction_ptr,0x20))
    correction_vtable_before=bytes(vm.uc.mem_read(correction_vtable,0x60))
    camera_with_optional_ptr=bytes(vm.uc.mem_read(camera,0x38))

    def callback(v,kind):
        this_ptr=v.uc.reg_read(UC_ARM64_REG_X0)
        in_ptr=v.uc.reg_read(UC_ARM64_REG_X1)
        out_ptr=v.uc.reg_read(UC_ARM64_REG_X2)
        assert this_ptr==correction_ptr,(name,kind,hex(this_ptr))
        inp=list(I.unpack(v.uc.mem_read(in_ptr,8)))
        out_before=list(I.unpack(v.uc.mem_read(out_ptr,8)))
        if kind=="project":
            # Deliberately nonphysical controlled output. A real correction
            # implementation and its coefficients have NOT been located.
            if behavior=="offset":out=(value(inp[0])+23.25,value(inp[1])-7.125)
            elif behavior=="outside":out=(2000.0,1400.0)
            elif behavior=="signed_zero":out=(-0.0,0.0)
            else:out=(value(inp[0]),value(inp[1]))
        else:
            if behavior=="offset":out=(value(inp[0])+31.5,value(inp[1])-17.25)
            elif behavior=="signed_zero":out=(-0.0,0.0)
            else:out=(value(inp[0]),value(inp[1]))
        output_bits=[bits(a) for a in out]
        if correction_success:
            v.uc.mem_write(out_ptr,I.pack(*output_bits))
        calls.append({
            "kind":kind,
            "receiver_is_installed_correction":True,
            "input_f32_bits":inp,
            "output_words_before_call":out_before,
            "output_f32_bits_supplied":output_bits,
            "returned_success":bool(correction_success),
            "input_output_alias":in_ptr==out_ptr,
        })
        v.ret(1 if correction_success else 0)
    vm.overrides[project_stub]=lambda v:callback(v,"project")
    vm.overrides[unproject_stub]=lambda v:callback(v,"unproject")

    if operation=="project":
        source=vm.alloc(12)
        result=vm.alloc(8)
        vm.uc.mem_write(source,R.pack(*input_data))
        vm.uc.mem_write(result,I.pack(*SENTINEL2))
        src_original=bytes(vm.uc.mem_read(source,12))
        valid=bool(vm.call(PROJECT,camera,source,result)&1)
        assert bytes(vm.uc.mem_read(source,12))==src_original
        raw_result=list(I.unpack(vm.uc.mem_read(result,8)))
    elif operation=="unproject":
        source=vm.alloc(8)
        result=vm.alloc(12)
        vm.uc.mem_write(source,Q.pack(*input_data))
        vm.uc.mem_write(result,J.pack(*SENTINEL3))
        src_original=bytes(vm.uc.mem_read(source,8))
        valid=bool(vm.call(UNPROJECT,camera,source,result)&1)
        assert bytes(vm.uc.mem_read(source,8))==src_original
        raw_result=list(J.unpack(vm.uc.mem_read(result,12)))
        if correction and not correction_success:
            assert raw_result==SENTINEL3,(name,"failed inverse wrote output")
    else:raise AssertionError(operation)
    assert bytes(vm.uc.mem_read(camera,0x38))==camera_with_optional_ptr,(
        name,"project or unproject changed camera state")
    assert bytes(vm.uc.mem_read(correction_ptr,0x20))==correction_object_before
    assert bytes(vm.uc.mem_read(correction_vtable,0x60))==correction_vtable_before
    if correction and (operation!="project" or input_data[2]<=0):
        assert len(calls)==1,(name,calls)
    else:
        assert not calls,(name,calls)
    return {
        "name":name,
        "method":operation,
        "source_input_f32_bits":[bits(x) for x in input_data],
        "camera_original_before_optional_hook_raw_56_hex":camera_before.hex(),
        "camera_original_intrinsic_f32_i32_words":list(struct.unpack("<9I",camera_before[8:44])),
        "correction_installed_in_controlled_VM":correction,
        "controlled_callback_behavior":behavior,
        "controlled_callback_success":correction_success if correction else None,
        "original_arm64_return_success":valid,
        "original_arm64_return_output_bits":raw_result,
        "controlled_virtual_calls":calls,
        "native_camera_mem_unchanged":True,
        "source_buffer_unchanged":True,
        "correction_is_synthetic_not_a_real_GCam_calibration":True,
    }

def main():
    cases=[
        one("project_null_no_correction","project",(0.15,-0.10,-1.0),"identity",False),
        one("project_correction_identity","project",(0.15,-0.10,-1.0),"identity"),
        one("project_correction_offset","project",(0.25,-0.05,-1.0),"offset"),
        one("project_correction_false","project",(0.25,-0.05,-1.0),"offset",True,False),
        one("project_correction_outside","project",(0.25,-0.05,-1.0),"outside"),
        one("project_correction_positive_z_skipped","project",(0.15,-0.10,1.0),"offset"),
        one("project_correction_zero_center","project",(0.0,0.0,-1.0),"signed_zero"),
        one("unproject_null_no_correction","unproject",(150.25,450.75),"identity",False),
        one("unproject_correction_identity","unproject",(150.25,450.75),"identity"),
        one("unproject_correction_offset","unproject",(150.25,450.75),"offset"),
        one("unproject_correction_false","unproject",(150.25,450.75),"offset",True,False),
        one("unproject_correction_signed_zero","unproject",(0.0,0.0),"signed_zero"),
    ]
    assert len(cases)==12
    result={
        "checkpoint":298,
        "original_elf_sha256":SHA,
        "original_linear_camera_vptr":hex(VPTR),
        "original_linear_project_entry":hex(PROJECT),
        "original_linear_unproject_entry":hex(UNPROJECT),
        "original_correction_virtual_project_slot":"+0x20",
        "original_correction_virtual_unproject_slot":"+0x28",
        "synthetic_correction_call_stubs":True,
        "real_nonnull_correction_object_type_identified":False,
        "true_original_device_lens_correction_output_executed":False,
        "native_lens_parent_and_camera_methods_executed":True,
        "native_camera_constructor_tanf_is_host_f32_proxy":True,
        "cases":cases,
    }
    Path("checkpoint298-native-correction-abi-fixtures.json").write_text(json.dumps(result,indent=2)+"\n")
    print("CHECKPOINT298_ORIGINAL_CORRECTION_BEGIN",flush=True)
    print(json.dumps(result,separators=(",",":")),flush=True)
    print("CHECKPOINT298_ORIGINAL_CORRECTION_END",flush=True)
    print("CHECKPOINT298_NATIVE_OPTIONAL_CORRECTION_CASES_PASSED",len(cases),flush=True)

if __name__=="__main__":main()
