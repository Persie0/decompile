#!/usr/bin/env python3
"""Execute original LinearCamera clone to prove null and preattached correction ownership.

Original Google Camera 8.8.225 ARM64:
  ctor 0x331344 -> [camera+0x30]=nullptr
  virtual clone +0x10 -> 0x3315f8
  on a preattached correction, clone calls virtual +0x10 then stores result
  in destination camera+0x30.
The *preexisting* correction objects in this harness are synthetic and
installed manually, NOT evidence that stock GCam ever creates one.
Original tanf import uses host binary32 math proxy, not Android Bionic.
"""
import json,math,struct,sys
from pathlib import Path
from unicorn.arm64_const import UC_ARM64_REG_S0,UC_ARM64_REG_X0
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'research/photosphere/checkpoint218'))
from native_linear_clone_probe import VM,SHA,bits,value
assert SHA=="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
LINEAR_VPTR=0x40d540
NATIVE_CONSTRUCTOR=0x331344
NATIVE_CLONE=0x3315f8

def native_case(name,degrees,width,height,preinstall=False,second_clone=False):
    vm=VM()
    assert vm.u64(LINEAR_VPTR+0x10)==NATIVE_CLONE
    stub=vm.ns['RET']+0x480
    vm.uc.mem_write(0x415188,struct.pack('<Q',stub))
    tanf=[]
    def tangent(v):
        arg=v.uc.reg_read(UC_ARM64_REG_S0)
        out=bits(math.tan(value(arg)))
        tanf.append([arg,out])
        v.uc.reg_write(UC_ARM64_REG_S0,out)
        v.ret()
    vm.overrides[stub]=tangent
    source=vm.alloc(0x38)
    vm.uc.reg_write(UC_ARM64_REG_S0,bits(degrees))
    vm.call(NATIVE_CONSTRUCTOR,source,width,height)
    assert vm.u64(source)==LINEAR_VPTR
    assert vm.u64(source+0x30)==0, (name,"the real constructor did not null correction")
    source_constructor_raw=bytes(vm.uc.mem_read(source,0x38))
    assert len(source_constructor_raw)==0x38

    installed=0
    calls=[]
    custom_vtable=0
    if preinstall:
        # The source correction is an explicitly artificial input: this
        # test does NOT execute any original correction *producer*.
        custom_vtable=vm.alloc(0x40)
        callback_addr=vm.ns['RET']+0x600
        vm.uc.mem_write(custom_vtable+0x10,struct.pack('<Q',callback_addr))
        installed=vm.alloc(0x20)
        vm.uc.mem_write(installed,struct.pack('<Q',custom_vtable))
        vm.uc.mem_write(installed+8,struct.pack('<Q',0x29800000))
        vm.uc.mem_write(source+0x30,struct.pack('<Q',installed))
        def callback(v):
            recv=v.uc.reg_read(UC_ARM64_REG_X0)
            assert recv in [installed]+[c['new_correction_addr'] for c in calls],(
                name,hex(recv),"unexpected source correction"
            )
            new=vm.alloc(0x20)
            vm.uc.mem_write(new,bytes(vm.uc.mem_read(recv,0x20)))
            calls.append(dict(
                invoked_on_preexisting_correction=recv==installed,
                source_correction_addr=recv,
                new_correction_addr=new,
                returned_new_pointer_distinct_from_source=new!=recv,
                vtable_unchanged=vm.u64(new)==custom_vtable,
                correction_payload_preserved=vm.u64(new+8)==0x29800000
            ))
            v.ret(new)
        vm.overrides[callback_addr]=callback

    source_before=bytes(vm.uc.mem_read(source,0x38))
    destination=vm.call(NATIVE_CLONE,source)
    assert destination not in (0,source),(name,hex(destination))
    assert bytes(vm.uc.mem_read(source,0x38))==source_before
    assert vm.u64(destination)==LINEAR_VPTR
    assert vm.u64(source+0x30)==installed
    corr_dst=vm.u64(destination+0x30)
    if preinstall:
        assert len(calls)==1,(name,calls)
        assert corr_dst==calls[0]['new_correction_addr']!=installed
    else:
        assert not calls and corr_dst==0
    dest_raw=bytes(vm.uc.mem_read(destination,0x38))
    stages=[dict(
        stage="first_clone",
        source_correction_present=bool(vm.u64(source+0x30)),
        destination_correction_present=bool(corr_dst),
        source_ptr_same_after_original_clone=vm.u64(source+0x30)==installed,
        destination_camera_words=list(struct.unpack('<9I',dest_raw[8:44])),
        destination_camera_vptr=hex(vm.u64(destination)),
    )]
    if second_clone:
        new2=vm.call(NATIVE_CLONE,destination)
        assert new2 not in (0,source,destination)
        assert vm.u64(new2)==LINEAR_VPTR
        if preinstall:
            assert len(calls)==2
            assert vm.u64(destination+0x30)==corr_dst
            assert vm.u64(new2+0x30)==calls[1]['new_correction_addr']
            assert vm.u64(new2+0x30)!=corr_dst
        else:
            assert len(calls)==0 and vm.u64(new2+0x30)==0
        stages.append(dict(
            stage="second_clone",
            source_correction_present=bool(vm.u64(destination+0x30)),
            destination_correction_present=bool(vm.u64(new2+0x30)),
            source_ptr_same_after_original_clone=vm.u64(destination+0x30)==corr_dst,
            destination_camera_words=list(struct.unpack('<9I',vm.uc.mem_read(new2+8,36))),
            destination_camera_vptr=hex(vm.u64(new2)),
        ))
    return dict(
        name=name,
        native_constructor="0x331344",
        native_linear_clone="0x3315f8",
        input_fov_degrees_f32_bits=bits(degrees),
        input_dimensions=[width,height],
        original_constructor_correction_null=source_constructor_raw[0x30:0x38]==bytes(8),
        source_correction_injected_manually=preinstall,
        injected_pointer_reached_original_clone=bool(calls),
        actual_original_correction_creator_executed=False,
        synthetic_correction_clone_calls=calls,
        original_native_clone_stages=stages,
        native_tanf_host_import_proxy=tanf,
    )

def main():
    cases=[
        native_case("default_1600x1200",62.,1600,1200),
        native_case("default_nested_clones",72.5,1280,960,False,True),
        native_case("portrait_nested_null",68.25,3024,4032,False,True),
        native_case("small_null",91.,17,13),
        native_case("synthetic_preinstalled_1600x1200",62.,1600,1200,True),
        native_case("synthetic_preinstalled_nested",68.25,3024,4032,True,True),
        native_case("synthetic_preinstalled_tiny",91.,17,13,True),
        native_case("synthetic_preinstalled_wide",109.25,4032,3024,True,True),
    ]
    assert len(cases)==8
    assert sum(len(c['synthetic_correction_clone_calls']) for c in cases)==6
    assert all(c['original_constructor_correction_null'] for c in cases)
    assert all(len(c['native_tanf_host_import_proxy'])==1+len(c['original_native_clone_stages']) for c in cases)
    result=dict(
        checkpoint=299,original_elf_sha256=SHA,
        original_constructor="0x331344",original_linear_clone="0x3315f8",
        source_correction_objects_injected_manually_not_created_by_GCam=True,
        original_device_nonnull_correction_producer_identified=False,
        original_camera_methods_executed=True,
        original_tanf_is_host_f32_proxy=True,
        cases=cases
    )
    Path("checkpoint299-original-linear-correction-clone-fixtures.json").write_text(json.dumps(result,indent=2)+"\n")
    print("CHECKPOINT299_ORIGINAL_CORRECTION_CLONE_FIXTURE_BEGIN",flush=True)
    print(json.dumps(result,separators=(",",":")),flush=True)
    print("CHECKPOINT299_ORIGINAL_CORRECTION_CLONE_FIXTURE_END",flush=True)
    print("CHECKPOINT299_ORIGINAL_NULL_AND_PREATTACHED_CLONE_CASES_PASSED",len(cases),flush=True)

if __name__=="__main__":main()
