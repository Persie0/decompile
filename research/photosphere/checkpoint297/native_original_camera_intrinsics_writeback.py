#!/usr/bin/env python3
"""Run original ARM64 LinearCamera +0x58 focal and +0x60 center setters.

The original post-Ceres writeback loop 0x129810..0x129854 selects
StandardRosette camera i, then passes a duplicated f32 focal and a
two-f32 principal-point pair. This executable fixture exercises the
real native LinearCamera setters and their dependent camera words.
Source camera starts as an original ARM64 0x331344 constructor with
host float32 tanf shim (not Bionic/device libm proof).

Optional camera+0x30 correction is tested only for the forwarding ABI:
the correction's virtual +0x18 is a declared controlled callback, not
a recovered concrete correction algorithm.
"""
from pathlib import Path
import sys,struct,json,math

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'research/photosphere/checkpoint218'))
from native_linear_clone_probe import VM,SHA,bits,value
from unicorn.arm64_const import UC_ARM64_REG_S0,UC_ARM64_REG_X0,UC_ARM64_REG_X1
assert SHA=="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"

CAMERA_VPTR=0x40d540
EXPECTED_FOCAL=0x331368
EXPECTED_CENTER=0x330a8c
CAMERA_WORD_FIELDS=["fov_rad","fx","fy","inv_fx","inv_fy","cx","cy","width","height"]

def case(name,base_fov,dimensions,focal,center,correction=False):
    vm=VM()
    assert vm.u64(CAMERA_VPTR+0x58)==EXPECTED_FOCAL
    assert vm.u64(CAMERA_VPTR+0x60)==EXPECTED_CENTER
    stub=vm.ns['RET']+0x480
    vm.uc.mem_write(0x415188,struct.pack("<Q",stub))
    libm_tanf=[]
    def native_tanf(v):
        b=v.uc.reg_read(UC_ARM64_REG_S0)
        r=bits(math.tan(value(b)))
        libm_tanf.append([b,r])
        v.uc.reg_write(UC_ARM64_REG_S0,r);v.ret()
    vm.overrides[stub]=native_tanf
    # Original +0x58 recomputes cached FOV via 0x3314b4 -> PLT atanf
    # 0x3fbc70. Host atan shim preserves the exact f32 input/output for
    # downstream native instructions, but is NOT an Android Bionic oracle.
    imported_atanf=[]
    def native_atanf(v):
        arg=v.uc.reg_read(UC_ARM64_REG_S0)
        result=bits(math.atan(value(arg)))
        imported_atanf.append([arg,result])
        v.uc.reg_write(UC_ARM64_REG_S0,result)
        v.ret()
    vm.overrides[0x3fbc70]=native_atanf
    obj=vm.alloc(0x38)
    vm.uc.reg_write(UC_ARM64_REG_S0,bits(base_fov))
    vm.call(0x331344,obj,*dimensions)
    assert vm.u64(obj)==CAMERA_VPTR
    assert vm.u64(obj+0x30)==0
    before=list(struct.unpack("<9I",vm.uc.mem_read(obj+8,36)))
    assert before[-2:]==list(dimensions)

    callback_receivers=[]
    if correction:
        correction_obj=vm.alloc(0x20)
        correction_vtable=vm.alloc(0x30)
        correction_stub=vm.ns['RET']+0x540
        vm.uc.mem_write(correction_obj,struct.pack("<Q",correction_vtable))
        vm.uc.mem_write(correction_vtable+0x18,struct.pack("<Q",correction_stub))
        vm.uc.mem_write(obj+0x30,struct.pack("<Q",correction_obj))
        def correction_callback(v):
            receiver=v.uc.reg_read(UC_ARM64_REG_X0)
            data_ptr=v.uc.reg_read(UC_ARM64_REG_X1)
            dimension_bits=list(struct.unpack("<2I",v.uc.mem_read(data_ptr,8)))
            callback_receivers.append(dict(
                receiver_is_installed_correction=receiver==correction_obj,
                dimensions_f32_bits=dimension_bits
            ))
            v.ret()
        vm.overrides[correction_stub]=correction_callback

    focal_ptr=vm.alloc(8);center_ptr=vm.alloc(8)
    vm.uc.mem_write(focal_ptr,struct.pack("<2f",*focal))
    vm.uc.mem_write(center_ptr,struct.pack("<2f",*center))
    before_focal_input=bytes(vm.uc.mem_read(focal_ptr,8))
    before_center_input=bytes(vm.uc.mem_read(center_ptr,8))
    selected_focal=vm.u64(vm.u64(obj)+0x58)
    selected_center=vm.u64(vm.u64(obj)+0x60)
    assert selected_focal==EXPECTED_FOCAL and selected_center==EXPECTED_CENTER
    vm.call(selected_focal,obj,focal_ptr)
    after_focal=list(struct.unpack("<9I",vm.uc.mem_read(obj+8,36)))
    vm.call(selected_center,obj,center_ptr)
    after_center=list(struct.unpack("<9I",vm.uc.mem_read(obj+8,36)))
    assert bytes(vm.uc.mem_read(focal_ptr,8))==before_focal_input
    assert bytes(vm.uc.mem_read(center_ptr,8))==before_center_input
    assert len(imported_atanf)==1,(name,"original focal setter must recalculate FOV once",imported_atanf)
    assert after_center[1:5]==after_focal[1:5],(name,"center mutated focal/inverse")
    assert after_center[0]==after_focal[0],(name,"center mutated FOV")
    assert after_center[7:]==before[7:]==list(dimensions)
    assert after_center[5:7]==list(struct.unpack("<2I",before_center_input))
    assert vm.u64(obj+0x30)==(correction_obj if correction else 0)
    if correction:
        assert len(callback_receivers)==1,(name,callback_receivers)
        assert callback_receivers[0]['receiver_is_installed_correction']
        assert callback_receivers[0]['dimensions_f32_bits']==[bits(float(v)) for v in dimensions]
    else:
        assert callback_receivers==[]
    return {
        "name":name,"original_fov_degrees_f32_bits":bits(base_fov),
        "dimensions":list(dimensions),
        "input_focal_f32_u32_bits":list(struct.unpack("<2I",before_focal_input)),
        "input_center_f32_u32_bits":list(struct.unpack("<2I",before_center_input)),
        "original_native_camera_before_u32":before,
        "original_native_camera_after_focal_u32":after_focal,
        "original_native_camera_after_center_u32":after_center,
        "optional_correction_pointer_installed":correction,
        "correction_virtual_plus18_controlled_callback":callback_receivers,
        "native_original_tanf_import_shim":libm_tanf,
        "native_original_atanf_import_shim":imported_atanf,
    }

def main():
    cases=[
        case("square_1600",62,(1600,1200),(830,830),(799.5,599.5)),
        case("asymmetric",62,(1600,1200),(640,610),(777.125,612.625)),
        case("portrait",68.25,(3024,4032),(1200,1200),(1500.5,2010.5)),
        case("small_frame",70,(17,13),(4,4),(8.0,6.0)),
        case("large_frame",80,(4032,3024),(2100.5,2100.5),(2015.5,1511.5)),
        case("fractional",91,(1920,1080),(333.3125,777.875),(0.125,-0.375)),
        case("large_focals",100,(1280,720),(10_000,20_000),(639.5,359.5)),
        case("tiny_positive",100,(1280,720),(0.5,0.75),(639.5,359.5)),
        case("signed_zero_center",62,(1600,1200),(700,700),(-0.0,0.0)),
        case("negative_center",75,(1600,900),(900,901),(-12.0,-23.0)),
        case("correction_callback",62,(1600,1200),(820,820),(790.25,590.125),True),
        case("correction_portrait",65,(3024,4032),(1511.5,1511.5),(1509.5,2015.5),True),
    ]
    result={
      "checkpoint":297,
      "original_elf_sha256":SHA,
      "original_native_linear_camera_vptr":hex(CAMERA_VPTR),
      "original_linear_camera_focal_setter":hex(EXPECTED_FOCAL),
      "original_linear_camera_center_setter":hex(EXPECTED_CENTER),
      "original_camera_words":["fov_radians","fx","fy","inv_fx","inv_fy","cx","cy","width","height"],
      "original_ARM64_methods_executed":True,
      "real_ceres_solver_executed":False,
      "real_device_camera_correction_executed":False,
      "nullable_correction_virtual_callback_is_controlled_not_original_implementation":True,
      "native_tanf_is_host_f32_proxy_not_Android_bionic":True,
      "cases":cases,
    }
    Path("checkpoint297-native-camera-intrinsics-fixtures.json").write_text(json.dumps(result,indent=2)+"\n")
    print("CHECKPOINT297_ORIGINAL_NATIVE_CAMERA_INTRINSICS_BEGIN",flush=True)
    print(json.dumps(result,separators=(",",":")),flush=True)
    print("CHECKPOINT297_ORIGINAL_NATIVE_CAMERA_INTRINSICS_END",flush=True)
    print("CHECKPOINT297_ORIGINAL_NATIVE_INTRINSIC_CASES_PASSED",len(cases),flush=True)

if __name__=="__main__":main()
