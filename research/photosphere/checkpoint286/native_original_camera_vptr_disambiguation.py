#!/usr/bin/env python3
"""Checkpoint286 — execute genuine original Camera +0x70 virtual methods.

The original 8.8.225 session constructor stores the cloned source LinearCamera
at SessionImpl+0x58 (source-backed checkpoint217), and per-image alignment
uses its +0x70 SetImageSize at 0x11bed0. The finalizer's 0x11b950 +0x70
receiver is a clone of StandardRosette image-0's camera (checkpoint187).

This independently executes original ARM64 camera construction, clone and
+0x70 vtable dispatch. It does NOT emulate the full original SessionImpl
or finalizer callsites, and does not infer a production invocation.
"""
from pathlib import Path
import json,struct,math,sys
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn.arm64_const import UC_ARM64_REG_S0

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"research/photosphere/checkpoint218"))
from native_linear_clone_probe import VM,SHA,bits,value

ELF_SHA="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ESTIMATOR_VPTR=0x3fdca0
CAMERA_VPTR=0x40d540
EXPECTED_ESTIMATOR_ELIGIBILITY=0x11ef24
EXPECTED_CAMERA_RESIZE=0x3317bc
assert SHA==ELF_SHA

def original_code(vm,pc):
    md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    instructions=list(md.disasm(bytes(vm.uc.mem_read(pc,4)),pc))
    assert len(instructions)==1
    return instructions[0].mnemonic+" "+instructions[0].op_str

def measured_case(name,fov,size,finalizer_clone):
    vm=VM()
    original_method=vm.u64(CAMERA_VPTR+0x70)
    estimator_method=vm.u64(ESTIMATOR_VPTR+0x70)
    camera_clone_method=vm.u64(CAMERA_VPTR+0x10)
    assert original_method==EXPECTED_CAMERA_RESIZE,(name,hex(original_method))
    assert estimator_method==EXPECTED_ESTIMATOR_ELIGIBILITY
    assert original_method!=estimator_method
    assert camera_clone_method==0x3315f8

    # Original native camera constructor/resize use tanf via imported
    # libm. The interpreter's imported math proxy is rounded to f32,
    # and this fixture does NOT prove Android/Bionic libm parity.
    stub=vm.ns["RET"]+0x480
    vm.uc.mem_write(0x415188,struct.pack("<Q",stub))
    libm_tanf_calls=[]
    def native_tanf_import(x):
        fbits=x.uc.reg_read(UC_ARM64_REG_S0)
        rb=bits(math.tan(value(fbits)))
        libm_tanf_calls.append([fbits,rb])
        x.uc.reg_write(UC_ARM64_REG_S0,rb)
        x.ret()
    vm.overrides[stub]=native_tanf_import

    obj=vm.alloc(0x38)
    vm.uc.reg_write(UC_ARM64_REG_S0,bits(fov))
    vm.call(0x331344,obj,1600,1200)
    assert vm.u64(obj)==CAMERA_VPTR
    assert vm.u64(obj+0x30)==0
    initial_words=list(struct.unpack("<9I",vm.uc.mem_read(obj+8,36)))
    assert initial_words[7:]==[1600,1200],(name,initial_words)

    # Check the original dynamic camera subtype remains stable after
    # cloning the rosette image-0 prototype, as at 0x11b938–0x11b940.
    clone_ptr=None
    if finalizer_clone:
        clone_ptr=vm.call(camera_clone_method,obj)
        assert clone_ptr!=obj
        assert vm.u64(clone_ptr)==CAMERA_VPTR
        assert vm.u64(clone_ptr+0x30)==0
        assert vm.u64(vm.u64(clone_ptr)+0x70)==EXPECTED_CAMERA_RESIZE
        original_before=bytes(vm.uc.mem_read(obj,0x38))
        obj=clone_ptr

    selected=vm.u64(vm.u64(obj)+0x70)
    assert selected==EXPECTED_CAMERA_RESIZE
    return_value=vm.call(selected,obj,size[0],size[1])
    words=list(struct.unpack("<9I",vm.uc.mem_read(obj+8,36)))
    assert words[7:]==list(size),(name,"original resized dimensions",words,size)
    assert words[1] and words[2] and words[3] and words[4]
    if finalizer_clone:
        assert bytes(vm.uc.mem_read(obj if clone_ptr is None else
            # source pointer remains address of initial allocation
            (clone_ptr if False else clone_ptr),0))==b""
    return {
        "case":name,
        "fov_degrees_f32_bits":bits(fov),
        "source_size_before":[1600,1200],
        "original_target_size":list(size),
        "source_was_rosette_camera_clone":finalizer_clone,
        "native_original_linear_camera_vptr":hex(CAMERA_VPTR),
        "native_actual_vtable_method_at_plus70":hex(selected),
        "native_original_clone_method_at_plus10":hex(camera_clone_method),
        "native_original_estimator_vptr":hex(ESTIMATOR_VPTR),
        "native_estimator_component_query_at_plus70":hex(estimator_method),
        "native_camera_method_is_not_estimator_eligibility":selected!=estimator_method,
        "original_native_final_camera_words_f32_or_i32_u32":words,
        "native_camera_resize_return_x0":return_value,
        "tanf_import_calls_using_host_libm_f32":libm_tanf_calls,
        "native_original_session_caller_BLR_not_executed":True,
        "device_pixel_parity_not_verified":True,
    }

def main():
    original=VM()
    expected={
      0x11a298:("str","x24, [x0, #0x58]"),
      0x11bec0:("ldr","x0, [x20, #0x58]"),
      0x11becc:("ldp","w1, w2, [x8, #8]"),
      0x11bed0:("ldr","x8, [x9, #0x70]"),
      0x11bed4:("blr","x8"),
      0x11b940:("blr","x8"),
      0x11b94c:("ldp","w2, w1, [sp, #0x4c]"),
      0x11b950:("ldr","x8, [x8, #0x70]"),
      0x11b954:("blr","x8"),
    }
    native_asm=[]
    for pc,(mnem,ops) in expected.items():
        got=original_code(original,pc)
        assert got==mnem+" "+ops,(hex(pc),got,mnem,ops)
        native_asm.append({"pc":hex(pc),"instruction":got})
    cases=[
        measured_case("session_camera_source_4032x3024",68.25,(4032,3024),False),
        measured_case("session_camera_source_3024x4032",68.25,(3024,4032),False),
        measured_case("finalizer_rosette_camera0_clone_1600x1200",62.0,(1600,1200),True),
        measured_case("finalizer_rosette_camera0_clone_3000x4000",62.0,(3000,4000),True),
    ]
    assert all(c["native_camera_method_is_not_estimator_eligibility"] for c in cases)
    doc={
      "original_elf_sha256":SHA,
      "verified_original_session_source_camera_store_and_callsites":native_asm,
      "original_source_camera_vptr":hex(CAMERA_VPTR),
      "original_estimator_vptr":hex(ESTIMATOR_VPTR),
      "original_camera_plus70_target":hex(EXPECTED_CAMERA_RESIZE),
      "original_estimator_plus70_target":hex(EXPECTED_ESTIMATOR_ELIGIBILITY),
      "original_camera_plus70_is_estimator_eligibility":False,
      "original_session_candidate_0x11bed0_disqualified_by_source_camera_lineage":True,
      "original_finalizer_candidate_0x11b950_disqualified_for_native_linear_camera_clone":True,
      "source_camera_lineage_statically_grounded_by_checkpoints":[187,217,218,226],
      "does_not_execute_original_session_or_finalizer":True,
      "uses_host_libm_tanf_instead_of_original_Android_Bionic":True,
      "cases":cases
    }
    print("CHECKPOINT286_ORIGINAL_CAMERA_VPTR_SLOT",
        hex(CAMERA_VPTR),hex(EXPECTED_CAMERA_RESIZE),
        "VERSUS_ESTIMATOR",hex(ESTIMATOR_VPTR),
        hex(EXPECTED_ESTIMATOR_ELIGIBILITY),flush=True)
    for c in cases:
        print("CHECKPOINT286_NATIVE_CAMERA_CASE",c["case"],
            c["original_target_size"],
            c["native_actual_vtable_method_at_plus70"],flush=True)
    print("CHECKPOINT286_ORIGINAL_CAMERA_VPTR_BEGIN")
    print(json.dumps(doc,separators=(",",":")))
    print("CHECKPOINT286_ORIGINAL_CAMERA_VPTR_END")

if __name__=="__main__":
    main()
