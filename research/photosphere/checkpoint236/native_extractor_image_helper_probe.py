"""Original AddImage -> extractor entry -> first original native image descriptor constructor.

Executes the real extractor prologue and stops at its 0x3a2e18 pyramid helper and image constructor call.
All synthetic object ownership and imported math are explicitly documented.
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

def execute(name, fov, decoded_size, index, matcher_width):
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
    # Checkpoint233 verified original feature processor constructor; imported
    # sincosf here is an explicit host f32 substitute, not Android-libm parity.
    constructor_math = []
    def sincosf(v):
        argument = v.uc.reg_read(UC_ARM64_REG_S0)
        angle = mod.value(argument)
        s, c = mod.bits(math.sin(angle)), mod.bits(math.cos(angle))
        v.uc.mem_write(v.uc.reg_read(UC_ARM64_REG_X0), struct.pack("<I", s))
        v.uc.mem_write(v.uc.reg_read(UC_ARM64_REG_X1), struct.pack("<I", c))
        constructor_math.append([argument, s, c])
        v.ret()
    vm.overrides[0x3fbbc0] = sincosf
    # The actual wrapper at 0x126200 calls a second external libm
    # routine via PLT. Resolve its ELF symbol instead of assuming its name.
    from elftools.elf.elffile import ELFFile
    with vm.ns["ELF_PATH"].open("rb") as handle:
        elf = ELFFile(handle)
        plt = elf.get_section_by_name(".plt")
        rela = elf.get_section_by_name(".rela.plt")
        assert plt is not None and rela is not None
        slot = 0x3fbc30 - (plt["sh_addr"] + 0x20)
        assert slot >= 0 and slot % 16 == 0
        reloc = rela.get_relocation(slot // 16)
        imported_name = elf.get_section(rela["sh_link"]).get_symbol(reloc["r_info_sym"]).name
    wrapper_math_calls = []
    def wrapper_math(v):
        arg = v.uc.reg_read(UC_ARM64_REG_S0)
        value = mod.value(arg)
        if imported_name == "atan2f":
            other = v.uc.reg_read(__import__("unicorn.arm64_const", fromlist=["UC_ARM64_REG_S1"]).UC_ARM64_REG_S1)
            result = math.atan2(value, mod.value(other))
        else:
            functions = {"asinf": math.asin, "acosf": math.acos,
                "atanf": math.atan, "sinf": math.sin, "cosf": math.cos,
                "sqrtf": math.sqrt}
            assert imported_name in functions, ("unexpected original PLT symbol", imported_name)
            try:
                result = functions[imported_name](value)
            except ValueError:
                result = float("nan")
        result_bits = mod.bits(result)
        wrapper_math_calls.append([imported_name, arg, result_bits])
        v.uc.reg_write(UC_ARM64_REG_S0, result_bits)
        v.ret()
    vm.overrides[0x3fbc30] = wrapper_math
    processor = vm.alloc(0x240)
    vm.call(0x125998, processor)
    assert vm.u64(processor + 0x78) != 0, "original processor detector not created"
    assert vm.uc.mem_read(processor + 0x10 + 0xd9, 1)[0] == 1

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
    observed = {"index_calls": 0, "clone_seen": False, "width_mismatch_branch": False,
        "native_processor_parent": processor, "native_processor_extractor": processor + 0x10,
        "processor_vptr": vm.u64(processor),
        "extractor_vptr": vm.u64(processor + 0x10),
        "processor_detector_pointer": vm.u64(processor + 0x78),
        "processor_constructor_sincosf_calls": constructor_math,
        "wrapper_imported_symbol": imported_name,
        "wrapper_imported_math_calls": wrapper_math_calls}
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

    estimator = vm.alloc(0x200)
    vm.uc.mem_write(estimator + 0x08, struct.pack("<Q", processor))
    vm.uc.mem_write(estimator + 0x78, struct.pack("<Q", provider))
    vm.uc.mem_write(estimator + 0x80, struct.pack("<Q", second_provider))
    vm.uc.mem_write(estimator + 0x68, struct.pack("<Q", rosettes[0]))
    vm.uc.mem_write(estimator + 0x70, struct.pack("<Q", rosettes[1]))
    vm.uc.mem_write(estimator + 0x88, struct.pack("<I", matcher_width))
    pose = vm.alloc(0x40)
    # The original image pointer x1 is dereferenced only after bitset
    # setup, at 0x11d8d8: [image+8] -> image descriptor;
    # descriptor+8 contains its width. Supply a synthetic registration
    # image with exactly the already-normalized camera width so that
    # original resize bridge 0x11f3c4 is not triggered.
    normalized_width = matcher_width or decoded_size[0]
    # Keep the synthetic image descriptor internally consistent with the
    # original AddImage normalized camera. Previous checkpoint231 handoff
    # inputs kept original source height and must not be used as pixel oracles.
    def f32(value):
        return struct.unpack("<f", struct.pack("<f", value))[0]
    if normalized_width == decoded_size[0]:
        normalized_height = decoded_size[1]
    else:
        ratio = f32(f32(float(normalized_width)) / f32(float(decoded_size[0])))
        normalized_height = int(f32(f32(f32(float(decoded_size[1])) * ratio) + 0.5))
    image_descriptor = vm.alloc(0x50)
    vm.uc.mem_write(image_descriptor+8, struct.pack("<II",
        normalized_width, normalized_height))
    # Original 0x325770 only accepts native format/depth field == 8
    # (located at source descriptor +0x18). This synthetic descriptor
    # intentionally has no pixel backing; stop before pixel processing.
    vm.uc.mem_write(image_descriptor+0x18, struct.pack("<I", 8))
    image = vm.alloc(0x30)
    vm.uc.mem_write(image+8, struct.pack("<Q", image_descriptor))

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
            observed["rosette_handoff_complete"] = True
        elif pc == 0x11d820:
            observed["first_rosette_count_call_entered"] = True
        elif pc == 0x11d82c:
            observed["first_rosette_count"] = uc.reg_read(UC_ARM64_REG_W0)
        elif pc == 0x11d844:
            observed["second_rosette_count"] = uc.reg_read(UC_ARM64_REG_W0)
        elif pc == 0x11d8d8:
            observed["image_width_compare_reached"] = True
        elif pc == 0x11d90c:
            observed["image_width_consistent"] = True
        elif pc == 0x126188:
            observed["original_wrapper_entered"] = True
        elif pc == 0x3a2560:
            observed["original_extractor_entered"] = True
            observed["original_extractor_entry_args"] = {
                "x0": uc.reg_read(UC_ARM64_REG_X0),
                "x1": uc.reg_read(UC_ARM64_REG_X1),
                "x2": uc.reg_read(UC_ARM64_REG_X2),
                "x3": uc.reg_read(UC_ARM64_REG_X3),
                "x4": uc.reg_read(UC_ARM64_REG_X4),
            }
        elif pc == 0x3a2e18:
            observed["pyramid_helper_entry"] = {
                "x0": uc.reg_read(UC_ARM64_REG_X0),
                "x1": uc.reg_read(UC_ARM64_REG_X1),
                "x2": uc.reg_read(UC_ARM64_REG_X2),
            }
            observed["original_extractor_body_executed"] = True
        elif pc == 0x325770:
            observed["native_image_constructor_entered"] = True
            observed["native_image_constructor_args"] = {
                "x0": uc.reg_read(UC_ARM64_REG_X0),
                "x1": uc.reg_read(UC_ARM64_REG_X1),
                "image_descriptor": image_descriptor,
                "source_descriptor_width": normalized_width,
                "source_descriptor_height": normalized_height,
                "source_descriptor_words": list(struct.unpack("<6Q", bytes(vm.uc.mem_read(image_descriptor, 48)))),
            }
        elif pc == 0x3a2ea0:
            holder = observed["native_image_constructor_args"]["x0"]
            observed["native_image_holder"] = {
                "ptr": holder,
                "inline_descriptor_pointer": vm.u64(holder+8),
                "inline_descriptor_words": list(struct.unpack(
                    "<5Q", bytes(vm.uc.mem_read(holder+0x10, 40)))),
                "format_word": struct.unpack("<I",bytes(vm.uc.mem_read(holder+0x28,4)))[0],
            }
        elif pc == 0x311740:
            observed["first_native_halfscale_entered"] = True
            observed["first_native_halfscale_args"] = {
                "x0": uc.reg_read(UC_ARM64_REG_X0),
                "x1": uc.reg_read(UC_ARM64_REG_X1),
            }
        elif pc == 0x311764:
            desc = uc.reg_read(UC_ARM64_REG_X8)
            observed["halfscale_native_load"] = {
                "descriptor_pointer_register": desc,
                "holder_descriptor_pointer": vm.u64(observed["first_native_halfscale_args"]["x0"] + 8),
                "dimensions_at_register_plus8": list(struct.unpack(
                    "<II", bytes(vm.uc.mem_read(desc + 8, 8)))),
                "dimensions_at_holder_plus0x18": list(struct.unpack(
                    "<II", bytes(vm.uc.mem_read(observed["first_native_halfscale_args"]["x0"] + 0x18, 8)))),
            }
        elif pc == 0x311784:
            observed["halfscale_shifted_registers"] = {
                "w9": uc.reg_read(__import__("unicorn.arm64_const",fromlist=["UC_ARM64_REG_W9"]).UC_ARM64_REG_W9),
                "w8": uc.reg_read(__import__("unicorn.arm64_const",fromlist=["UC_ARM64_REG_W8"]).UC_ARM64_REG_W8),
            }
        elif pc == 0xf0b28:
            # checkpoint188 VM installed its allocator hook before this probe.
            # That hook captures ORIGINAL args into call_log and writes x0=1
            # as a synthetic success return. Reading x0 here gives 1, NOT
            # the native requested width. Use the pre-hook captured record.
            calls = [v for v in vm.state["call_log"]
                if v["kind"] == "image_constructor_alloc_only"]
            assert calls, "original image constructor call not observed"
            allocation = calls[-1]
            observed["terminated_at"] = "0xf0b28"
            observed["first_halfscale_allocation_request"] = {
                "width": allocation["w"],
                "height": allocation["h"],
                "channels": allocation["channels"],
                "code": allocation["bits"],
                "destination": int(allocation["target"], 16),
                "return_address": uc.reg_read(UC_ARM64_REG_X30),
                "host_shim_success_return_x0": uc.reg_read(UC_ARM64_REG_X0),
            }
            uc.reg_write(UC_ARM64_REG_PC, vm.ns["RET"])
        elif pc == 0x11d9c8:
            observed["original_feature_wrapper_args"] = {
                "x0": uc.reg_read(UC_ARM64_REG_X0),
                "x1": uc.reg_read(UC_ARM64_REG_X1),
                "x2": uc.reg_read(UC_ARM64_REG_X2),
                "x3": uc.reg_read(UC_ARM64_REG_X3),
                "x4": uc.reg_read(UC_ARM64_REG_X4),
                "image_descriptor_width": normalized_width,
            }
            p = observed.get("clone_pointer")
            assert p, "no camera clone produced"
            observed.update(
                final_cloned_words=words(vm, p),
                final_camera_correction_pointer=vm.u64(p + 0x30),
                source_unchanged=original == words(vm, camera))
    trace = []
    def trace_width_branch(uc, pc, size, _):
        if (0x11e0b0 <= pc < 0x11e230 or 0x3fb000 <= pc < 0x3fc100 or 0x11d728 <= pc <= 0x11d900 or 0x3450dc <= pc < 0x345240):
            trace.append(hex(pc))
    vm.uc.hook_add(UC_HOOK_CODE, native_hook)
    vm.uc.hook_add(UC_HOOK_CODE, trace_width_branch)

    # The native AddImage prefix reads only estimator+0x78/+0x88,
    # input camera x3, and index-provider vcall; x1/x2/x4 are saved,
    # but not dereferenced before the bounded stop.
    try:
        vm.call(0x11d570, estimator, image, 0, camera, pose)
    except Exception:
        print("FAILED CASE:", name, "OBSERVED:", observed, "TRACE:", trace[-150:],
            "ORIGINAL SOURCE WORDS:", original, file=__import__("sys").stderr)
        raise
    assert observed.get("terminated_at") == "0xf0b28", observed
    assert observed.get("original_extractor_body_executed"), observed
    assert observed["native_image_holder"]["inline_descriptor_pointer"] == observed["native_image_holder"]["ptr"] + 0x10
    assert observed["native_image_holder"]["format_word"] == 8
    assert observed["first_native_halfscale_entered"]
    observed["expected_native_allocation_dimensions"] = [
        normalized_width // 2 + 1, normalized_height // 2 + 1]
    observed["first_halfscale_allocation_matches_expected"] = (
        observed["first_halfscale_allocation_request"]["width"] == normalized_width // 2 + 1
        and observed["first_halfscale_allocation_request"]["height"] == normalized_height // 2 + 1)
    assert observed["first_halfscale_allocation_matches_expected"], observed
    assert observed["first_halfscale_allocation_request"]["channels"] == 1
    assert observed["first_halfscale_allocation_request"]["code"] == 8
    assert observed["first_halfscale_allocation_request"]["return_address"] == 0x311790
    assert observed["first_halfscale_allocation_request"]["host_shim_success_return_x0"] == 1
    assert observed.get("original_wrapper_entered")
    assert observed["original_feature_wrapper_args"]["x0"] == processor
    assert observed["original_extractor_entry_args"]["x0"] == processor + 0x10
    assert observed["original_extractor_entry_args"]["x1"] == image
    assert observed["original_extractor_entry_args"]["x2"] == struct.unpack(
        "<I", vm.uc.mem_read(processor + 0x134, 4))[0]
    assert observed["original_extractor_entry_args"]["x3"] == processor + 0x170
    observed["processor_0x134_word"] = struct.unpack(
        "<I", vm.uc.mem_read(processor + 0x134, 4))[0]
    observed["extractor_initialized_byte"] = vm.uc.mem_read(processor + 0x10 + 0xd9, 1)[0]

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
    assert observed["first_rosette_count"] == index + 1
    assert observed["second_rosette_count"] == index + 1
    bitset_addr = vm.u64(estimator+0x50)
    bitset_count = vm.u64(estimator+0x58)
    bitset_capacity_words = vm.u64(estimator+0x60)
    assert bitset_addr != 0 and bitset_count == 1
    assert bitset_capacity_words >= 1
    observed["native_registration_bitset"] = {
        "begin_pointer": bitset_addr,
        "count": bitset_count,
        "capacity_words": bitset_capacity_words,
        "word0": vm.u64(bitset_addr),
    }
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
print("ORIGINAL_ADDIMAGE_AFTER_ROSETTE_BEGIN",file=__import__("sys").stderr)
for ins in md.disasm(bytes(vm_disasm.uc.mem_read(0x11d7d8,0x350)),0x11d7d8):
    print(hex(ins.address),ins.mnemonic,ins.op_str,file=__import__("sys").stderr)
print("ORIGINAL_ADDIMAGE_AFTER_ROSETTE_END",file=__import__("sys").stderr)
print("NATIVE_FEATURE_WRAPPER_DISASM_START",file=__import__("sys").stderr)
for ins in md.disasm(bytes(vm_disasm.uc.mem_read(0x126188,0x300)),0x126188):
    print(hex(ins.address),ins.mnemonic,ins.op_str,file=__import__("sys").stderr)
print("NATIVE_FEATURE_WRAPPER_DISASM_END",file=__import__("sys").stderr)
print("NATIVE_FEATURE_EXTRACTOR_DISASM_START",file=__import__("sys").stderr)
for ins in md.disasm(bytes(vm_disasm.uc.mem_read(0x3a2560,0x180)),0x3a2560):
    print(hex(ins.address),ins.mnemonic,ins.op_str,file=__import__("sys").stderr)
print("NATIVE_FEATURE_EXTRACTOR_DISASM_END",file=__import__("sys").stderr)
print("NATIVE_IMAGE_HELPER_DISASM_START",file=__import__("sys").stderr)
for ins in md.disasm(bytes(vm_disasm.uc.mem_read(0x3a2e18,0x260)),0x3a2e18):
    print(hex(ins.address),ins.mnemonic,ins.op_str,file=__import__("sys").stderr)
print("NATIVE_IMAGE_HELPER_DISASM_END",file=__import__("sys").stderr)
print("NATIVE_IMAGE_CONSTRUCTOR_DISASM_START",file=__import__("sys").stderr)
for ins in md.disasm(bytes(vm_disasm.uc.mem_read(0x325770,0x1a0)),0x325770):
    print(hex(ins.address),ins.mnemonic,ins.op_str,file=__import__("sys").stderr)
print("NATIVE_IMAGE_CONSTRUCTOR_DISASM_END",file=__import__("sys").stderr)
print("NATIVE_IMAGE_PROCESSOR_DISASM_START",file=__import__("sys").stderr)
for ins in md.disasm(bytes(vm_disasm.uc.mem_read(0x311740,0x220)),0x311740):
    print(hex(ins.address),ins.mnemonic,ins.op_str,file=__import__("sys").stderr)
print("NATIVE_IMAGE_PROCESSOR_DISASM_END",file=__import__("sys").stderr)
cases=[]
for name,fov,decoded,index,matcher in [
    ("first_match",62.,(1600,1200),0,1600),
    ("first_1280_match",62.,(1280,960),0,1280),
    ("first_1280_normalize",62.,(1280,960),0,1600),
    ("first_portrait_normalize",68.25,(3024,4032),0,1600),
]:
    try:
        c=execute(name,fov,decoded,index,matcher)
    except Exception:
        raise
    cases.append(c)
print(json.dumps(dict(elf_sha256=SHA,entry="0x11d570",stop_before="0xf0b28",
    scope="Original constructor/AddImage/wrapper and extractor prologue including original 0x325770 8-bit descriptor copy, executing the first half-scale allocation geometry at 0x311740; stops before allocation call 0xf0b28. Synthetic descriptors/providers and imported math shims. No decoded pixels/feature outputs.",cases=cases),separators=(",",":")))
