"""Checkpoint247: original AddImage-owned rosette source->world->source forward roundtrip.

Image providers are synthetic as in checkpoint229. The original C++ AddImage
inserts the original camera clones and pose, then original StandardRosette
vtable+0xa0 (0x34587c) unprojects synthetic feature coordinates. This is
strictly a rosette camera association oracle, NOT live feature extraction.
"""
import importlib.util
import json
import math
import struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
import traceback
from unicorn.arm64_const import (
    UC_ARM64_REG_S0, UC_ARM64_REG_X0, UC_ARM64_REG_X1,
    UC_ARM64_REG_X2, UC_ARM64_REG_X3, UC_ARM64_REG_X4,
    UC_ARM64_REG_X8, UC_ARM64_REG_SP, UC_ARM64_REG_X30,
    UC_ARM64_REG_PC, UC_ARM64_REG_W0,
)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROBE = ROOT / "research/photosphere/checkpoint218/native_linear_clone_probe.py"
spec = importlib.util.spec_from_file_location("checkpoint218", PROBE)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
assert mod.SHA == SHA

def words(v, obj):
    return list(struct.unpack("<9I", v.uc.mem_read(obj + 8, 36)))

def execute(name, fov, decoded_size, index, matcher_width, pose_matrix):
    vm = mod.VM()
    tanf_stub = vm.ns["RET"] + 0x480
    vm.uc.mem_write(0x415188, struct.pack("<Q", tanf_stub))
    tangent = []
    def tanf(v):
        arg = v.uc.reg_read(UC_ARM64_REG_S0)
        val = mod.bits(math.tan(mod.value(arg)))
        tangent.append([arg, val])
        v.uc.reg_write(UC_ARM64_REG_S0, val)
        v.ret()
    vm.overrides[tanf_stub] = tanf

    camera = vm.alloc(0x38)
    vm.uc.reg_write(UC_ARM64_REG_S0, mod.bits(fov))
    vm.call(0x331344, camera, 1600, 1200)
    vm.call(0x3317bc, camera, *decoded_size)
    original = words(vm, camera)
    assert vm.u64(camera) == 0x40d540 and vm.u64(camera + 0x30) == 0

    provider = vm.alloc(0x20)
    vtable = vm.alloc(0x80)
    index_stub = vm.ns["RET"] + 0x580
    vm.uc.mem_write(provider, struct.pack("<Q", vtable))
    vm.uc.mem_write(vtable + 0x20, struct.pack("<Q", index_stub))
    observed = {"index_calls": 0, "clone_seen": False, "width_mismatch_branch": False}
    first_count = {"value": index, "append": 0}
    def count(v):
        observed["index_calls"] += 1
        v.ret(first_count["value"])
    vm.overrides[index_stub] = count

    # The indexed-image children are declared stubs ONLY for image
    # insertion/count. Camera children are original StandardRosette.
    image_append_stub = vm.ns["RET"] + 0x680
    vm.uc.mem_write(vtable + 0x48, struct.pack("<Q", image_append_stub))
    def insert_image(v):
        first_count["append"] += 1
        first_count["value"] += 1
        v.ret()
    vm.overrides[image_append_stub] = insert_image

    second_provider = vm.alloc(0x20)
    second_vtable = vm.alloc(0x80)
    second_count_stub = vm.ns["RET"] + 0x780
    second_append_stub = vm.ns["RET"] + 0x880
    vm.uc.mem_write(second_provider, struct.pack("<Q",second_vtable))
    vm.uc.mem_write(second_vtable+0x20,struct.pack("<Q",second_count_stub))
    vm.uc.mem_write(second_vtable+0x48,struct.pack("<Q",second_append_stub))
    second_count = {"value": index, "append": 0}
    def count_second(v):
        v.ret(second_count["value"])
    def insert_second(v):
        second_count["value"] += 1
        second_count["append"] += 1
        v.ret()
    vm.overrides[second_count_stub]=count_second
    vm.overrides[second_append_stub]=insert_second

    # Real original rosette virtual vptr and native camera append.
    native_vtable = 0x40dc10
    assert vm.u64(native_vtable + 0x60) == 0x3450dc
    rosettes = []
    for index_for_child in range(2):
        child = vm.alloc(0x120)
        vm.uc.mem_write(child, bytes(0x120))
        vm.uc.mem_write(child, struct.pack("<Q", native_vtable))
        # StandardRosette+0x08 stores the corresponding image source
        # provider. Its original +0x60 method calls provider virtual
        # +0x20 to assert the camera/pose vector matches image count.
        vm.uc.mem_write(child+8, struct.pack("<Q",
            provider if index_for_child == 0 else second_provider))
        rosettes.append(child)

    estimator = vm.alloc(0x130)
    vm.uc.mem_write(estimator + 0x78, struct.pack("<Q", provider))
    vm.uc.mem_write(estimator + 0x80, struct.pack("<Q", second_provider))
    vm.uc.mem_write(estimator + 0x68, struct.pack("<Q", rosettes[0]))
    vm.uc.mem_write(estimator + 0x70, struct.pack("<Q", rosettes[1]))
    vm.uc.mem_write(estimator + 0x88, struct.pack("<I", matcher_width))
    pose = vm.alloc(0x40)
    # Original AddImage receives nine f32 pose words. Include exact
    # quarter-turn so identity cannot hide raw R-vs-R^T differences.
    assert len(pose_matrix)==9
    vm.uc.mem_write(pose,struct.pack("<9f",*pose_matrix))

    def native_hook(uc, pc, size, _):
        if pc == 0x11d5c8:
            p = uc.reg_read(UC_ARM64_REG_X0)
            observed.update(clone_seen=True, clone_pointer=p,
                cloned_words=words(vm, p),
                clone_correction_pointer=vm.u64(p + 0x30))
        elif pc == 0x11e0b0:
            # 0x11e0b0..0x11e144 only formats the width-mismatch
            # diagnostic using uninitialized Android logging globals.
            # Bypass ONLY that diagnostic; the original +0x68 camera
            # virtual call at 0x11e148..0x11e158 executes unchanged.
            observed["width_mismatch_branch"] = True
            observed["native_logging_skipped"] = True
            uc.reg_write(UC_ARM64_REG_PC, 0x11e148)
        elif pc == 0x11d5f0:
            observed["entered_native_feature_setup"] = True
        elif pc == 0x11d5fc:
            # The original malloc(0x30) has returned x0, before its
            # 0x30-byte record is initialized and handed to 0x11f2c8.
            observed["feature_malloc_ptr"] = uc.reg_read(UC_ARM64_REG_X0)
        elif pc == 0x11d628:
            q = observed["feature_malloc_ptr"]
            descriptor = list(struct.unpack("<6Q", bytes(vm.uc.mem_read(estimator + 0x90, 0x30))))
            record_ref = vm.u64(descriptor[1]) if descriptor[1] else None
            assert record_ref == q, ("feature record not retained by native vector", descriptor, q, record_ref)
            observed["after_native_feature_insert"] = {
                "record_words64": list(struct.unpack("<6Q", bytes(vm.uc.mem_read(q, 0x30)))),
                "estimator_0x90_0xc0_words64": descriptor,
                "native_vector_first_record_ptr": record_ref,
                "owns_allocated_record": record_ref == q,
            }
        elif pc == 0x11d650:
            observed["allocated_feature_record"] = True
            observed["estimator_offset_0x90_word"] = vm.u64(estimator + 0x90)
        elif pc == 0x11d728:
            observed["feature_prelude_reached"] = True
        elif pc == 0x345300:
            import unicorn.arm64_const as arm
            observed["fault_registers"] = {
                "x"+str(i):hex(uc.reg_read(getattr(arm, "UC_ARM64_REG_X"+str(i))))
                for i in [0,1,2,3,4,5,6,7,8,9,10,11,19,20,21,22,23,24,25,26,27,28,30]
            }
        elif pc == 0x11d7d8:
            p = observed.get("clone_pointer")
            assert p, "no camera clone produced"
            observed.update(terminated_at="0x11d7d8",
                final_cloned_words=words(vm, p),
                final_camera_correction_pointer=vm.u64(p + 0x30),
                source_unchanged=original == words(vm, camera))
            uc.reg_write(UC_ARM64_REG_PC, vm.ns["RET"])
    trace = []
    def trace_width_branch(uc, pc, size, _):
        if (0x11e0b0 <= pc < 0x11e230 or 0x3fb000 <= pc < 0x3fc100 or 0x11d728 <= pc <= 0x11d7d8 or 0x3450dc <= pc < 0x345240):
            trace.append(hex(pc))
    vm.uc.hook_add(UC_HOOK_CODE, native_hook)
    vm.uc.hook_add(UC_HOOK_CODE, trace_width_branch)

    # The native AddImage prefix reads only estimator+0x78/+0x88,
    # input camera x3, and index-provider vcall; x1/x2/x4 are saved,
    # but not dereferenced before the bounded stop.
    try:
        vm.call(0x11d570, estimator, 0, 0, camera, pose)
    except Exception:
        print("FAILED CASE:", name, "OBSERVED:", observed, "TRACE:", trace[-150:],
            "ORIGINAL SOURCE WORDS:", original, file=__import__("sys").stderr)
        raise
    assert observed.get("terminated_at") == "0x11d7d8", observed
    assert observed["index_calls"] >= 2
    observed["feature_provider_appends"] = [first_count["append"], second_count["append"]]
    assert observed["source_unchanged"]
    assert observed["clone_correction_pointer"] == 0
    assert observed["final_camera_correction_pointer"] == 0
    observed["rosette_vector_words"] = [
        list(struct.unpack("<3Q", bytes(vm.uc.mem_read(p+0x28,24))))
        for p in rosettes
    ]
    observed["rosette_pose_vector_words"] = [
        list(struct.unpack("<3Q", bytes(vm.uc.mem_read(p+0x10,24))))
        for p in rosettes
    ]
    observed["rosette_native_clones"] = []
    for child in rosettes:
        begin,end,cap=struct.unpack("<3Q", bytes(vm.uc.mem_read(child+0x28,24)))
        assert begin != 0 and end == begin + 8 and cap >= end
        cloned_pointer=vm.u64(begin)
        assert cloned_pointer not in (0,camera,observed["clone_pointer"])
        assert vm.u64(cloned_pointer) == 0x40d540
        assert vm.u64(cloned_pointer + 0x30) == 0
        observed["rosette_native_clones"].append({
            "camera_words":words(vm,cloned_pointer),
            "camera_vptr":vm.u64(cloned_pointer),
            "correction_pointer":vm.u64(cloned_pointer + 0x30),
            "distinct_from_addimage_clone":cloned_pointer != observed["clone_pointer"],
        })
        pbegin,pend,pcap=struct.unpack("<3Q",bytes(vm.uc.mem_read(child+0x10,24)))
        assert pbegin != 0 and pend == pbegin + 0x24 and pcap >= pend
    assert observed["feature_provider_appends"] == [1,1]
    # Call original StandardRosette pixel->world-ray virtual +0xa0
    # AFTER the AddImage entry inserted its independently cloned cameras.
    # Read its original camera via the native 8-byte pointer vector.
    assert vm.u64(native_vtable+0xa0)==0x34587c
    observed["rosette_world_rays"]=[]
    observed["supplied_pose_bits"]=[
        struct.unpack("<I",struct.pack("<f",x))[0] for x in pose_matrix
    ]
    observed["rosette_stored_pose_bits"]=[]
    for child_index,child in enumerate(rosettes):
        pose_begin,pose_end,pose_cap=struct.unpack(
            "<3Q",bytes(vm.uc.mem_read(child+0x10,24)))
        assert pose_begin and pose_end==pose_begin+36
        pose_values=struct.unpack("<9f",bytes(vm.uc.mem_read(pose_begin,36)))
        observed["rosette_stored_pose_bits"].append(
            list(struct.unpack("<9I",bytes(vm.uc.mem_read(pose_begin,36))))
        )
        assert observed["rosette_stored_pose_bits"][-1]==observed["supplied_pose_bits"],(
            "original AddImage/rosette unexpectedly transformed incoming pose",
            name,child_index,pose_values,pose_matrix
        )
        begin,end,cap=struct.unpack("<3Q",bytes(vm.uc.mem_read(child+0x28,24)))
        assert begin and end==begin+8
        camera_clone=vm.u64(begin)
        assert camera_clone not in (0,camera,observed["clone_pointer"])
        for (x,y) in [(20.,30.),(799.5,599.5),(128.,128.)]:
            pixel=vm.alloc(8)
            expected=vm.alloc(12)
            observed_ray=vm.alloc(12)
            vm.uc.mem_write(pixel,struct.pack("<2f",x,y))
            valid_camera=vm.call(0x331c38,camera_clone,pixel,expected)
            # Original 0x345888..0x3458bc: x0=rosette, x1=pixel,
            # w2=source-image index, x3=world-ray output. Index must NOT
            # be passed in w1: native 0x34588c reads w2, then 0x3458bc
            # dispatches selected camera +0x88 with x1 unchanged.
            valid_rosette=vm.call(0x34587c,child,pixel,0,observed_ray)
            raw_expected=bytes(vm.uc.mem_read(expected,12))
            raw_actual=bytes(vm.uc.mem_read(observed_ray,12))
            native_cam=struct.unpack("<3f",raw_expected)
            native_world=struct.unpack("<3f",raw_actual)
            assert all(math.isfinite(v) for v in (*native_cam,*native_world))
            expected_world=tuple(sum(
                pose_values[axis*3+k]*native_cam[k] for k in range(3)
            ) for axis in range(3))
            max_error=max(abs(a-b) for a,b in zip(expected_world,native_world))
            assert max_error<1e-6, (
                name,child_index,(x,y),native_cam,expected_world,native_world,max_error)
            # Original StandardRosette +0x98 ABI from 0x3457a4..0x34582c:
            # x0=rosette, x1=world ray, w2=source index, x3=source XY out.
            # Use the *original returned* +0xa0 world ray, not a host
            # reconstruction, then compare original +0x98 against
            # original camera +0x80 projection of the original camera ray.
            assert vm.u64(native_vtable+0x98)==0x345798
            direct_pixel=vm.alloc(8)
            forward_pixel=vm.alloc(8)
            direct_ok=vm.call(0x331b54,camera_clone,expected,direct_pixel)
            forward_ok=vm.call(0x345798,child,observed_ray,0,forward_pixel)
            direct_xy=struct.unpack("<2f",bytes(vm.uc.mem_read(direct_pixel,8)))
            forward_xy=struct.unpack("<2f",bytes(vm.uc.mem_read(forward_pixel,8)))
            assert direct_ok & 1 and forward_ok & 1,(name,child_index,(x,y),direct_ok,forward_ok)
            forward_error=max(abs(a-b) for a,b in zip(direct_xy,forward_xy))
            roundtrip_error=max(abs(a-b) for a,b in zip((x,y),forward_xy))
            assert forward_error<0.003 and roundtrip_error<0.003, (
                name,child_index,(x,y),direct_xy,forward_xy,forward_error,roundtrip_error)
            observed["rosette_world_rays"].append({
                "rosette_index":child_index,
                "pixel_bits":list(struct.unpack("<2I",bytes(vm.uc.mem_read(pixel,8)))),
                "unproject_camera_bits":list(struct.unpack("<3I",raw_expected)),
                "original_rosette_world_bits":list(struct.unpack("<3I",raw_actual)),
                "original_stored_pose_expected_world":list(expected_world),
                "max_original_raw_matrix_error":max_error,
                "native_camera_return":valid_camera,
                "native_rosette_return":valid_rosette,
                "native_camera_project_return":direct_ok,
                "native_rosette_forward_return":forward_ok,
                "native_camera_project_xy_bits":list(struct.unpack("<2I",bytes(vm.uc.mem_read(direct_pixel,8)))),
                "native_rosette_forward_xy_bits":list(struct.unpack("<2I",bytes(vm.uc.mem_read(forward_pixel,8)))),
                "max_forward_direct_camera_error":forward_error,
                "max_source_roundtrip_error":roundtrip_error
            })
    assert len(observed["rosette_world_rays"])==6
    assert observed["width_mismatch_branch"] == (decoded_size[0] != matcher_width)
    return {
        "name": name, "source_fov_bits": mod.bits(fov), "decoded_size": list(decoded_size),
        "index": index, "matcher_width": matcher_width,
        "source_words": original, **observed, "tanf_calls": tangent,
    }

vm_disasm=mod.VM()
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
print("NATIVE_ROSETTE_DISASM_START",file=__import__("sys").stderr)
for ins in md.disasm(bytes(vm_disasm.uc.mem_read(0x3450dc,0x280)),0x3450dc):
    print(hex(ins.address),ins.mnemonic,ins.op_str,file=__import__("sys").stderr)
print("NATIVE_ROSETTE_DISASM_END",file=__import__("sys").stderr)
cases=[]
for name,fov,decoded,index,matcher,matrix in [
    ("first_match_identity",62.,(1600,1200),0,1600,
        [1.,0.,0.,0.,1.,0.,0.,0.,1.]),
    ("first_1280_normalize_quarter_turn",62.,(1280,960),0,1600,
        [0.,-1.,0.,1.,0.,0.,0.,0.,1.]),
    ("first_portrait_normalize_identity",68.25,(3024,4032),0,1600,
        [1.,0.,0.,0.,1.,0.,0.,0.,1.]),
]:
    try:
        c=execute(name,fov,decoded,index,matcher,matrix)
    except Exception:
        raise
    cases.append(c)
print("CHECKPOINT247_NATIVE_ROSETTE_WORLD_RAYS_BEGIN")
print(json.dumps(dict(elf_sha256=SHA,entry="0x11d570",
    world_ray_method="0x34587c", forward_project_method="0x345798",
    scope="Original AddImage first frame and StandardRosette +0xa0 source->world +0x98 world->source, original native camera project/unproject, including explicit quarter turn. Image providers stubbed; real lens and pixels unverified.",
    cases=cases),separators=(",",":")))
print("CHECKPOINT247_NATIVE_ROSETTE_WORLD_RAYS_END")
print("CHECKPOINT247_NATIVE_WORLD_RAY_SUMMARY",
    [(c["name"],len(c["rosette_world_rays"])) for c in cases])
