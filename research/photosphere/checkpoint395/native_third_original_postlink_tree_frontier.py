"""Checkpoint395: original third AddImage postlink native tree and next-candidate frontier.
Continues SAME original 3-image VM after 550 native RANSAC trials, 25
source-owned point rows and both native reciprocal graph edges.
Executes source postlink code, records tree/candidate control and stops
before a SECOND highlevel matcher or source pair constructor, if reached.
No host patches or invented original Ceres/pair-selection results.

Reuse the original 2-frame descriptor matcher, 550 native RANSAC trials and
refit, reciprocal adjacency and original dynamic candidate tree. Continue
past original 0x11dccc without overwriting the native registers or stack.
STOP at the original BL pair-constructor callsite 0x11de34 (actual
0x316e24 callee), after the setup instruction at 0x11de1c, and observe the two
source-produced 3x3 matrix inputs and any original stack writers.

This is an instrumented source-native execution, NOT native Android RNG or
captured-device image output. A nonreached boundary remains unproven.
"""
import importlib.util
import os
import json
import math
import struct
from pathlib import Path
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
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


def capture_retained_feature_state(vm, processor, estimator, allocated_record):
    """Inspect ORIGINAL post-extractor memory; never synthesize feature records.

    The 72-byte outer vector element is the original wrapper's level record.
    Its three 24-byte regions are captured as opaque candidate vector triples
    rather than assuming a feature/keys/boundary element stride in advance.
    """
    import hashlib
    def triple(address, inspect_payload=False):
        raw = bytes(vm.uc.mem_read(address, 24))
        begin, end, capacity = struct.unpack("<3Q", raw)
        out = {"begin": begin, "end": end, "capacity": capacity}
        if begin == end == capacity == 0:
            out["classification"] = "empty"
            return out
        if not (begin and begin <= end <= capacity and end - begin <= 131072):
            out["classification"] = "not_confirmed_vector"
            return out
        out["classification"] = "bounded_candidate_vector"
        out["byte_count"] = end - begin
        if inspect_payload and end > begin:
            # Read at most 128 KiB and record exact payload bytes/sha256.
            # Retain the byte representation until original element stride
            # and ownership can be established independently.
            try:
                payload = bytes(vm.uc.mem_read(begin, end - begin))
                out["payload_sha256"] = hashlib.sha256(payload).hexdigest()
                out["payload_hex"] = payload.hex()
            except Exception as error:
                out["classification"] = "unreadable_candidate_vector"
                out["read_error"] = type(error).__name__
        return out

    outer = triple(processor + 0x170)
    assert outer["classification"] == "bounded_candidate_vector", outer
    assert outer["byte_count"] % 72 == 0, ("original wrapper record stride", outer)
    assert outer["byte_count"] <= 72 * 3, ("unexpected record count", outer)
    records = []
    for i in range(outer["byte_count"] // 72):
        addr = outer["begin"] + i * 72
        raw = bytes(vm.uc.mem_read(addr, 72))
        records.append({
            "ordinal": i, "raw_hex": raw.hex(),
            "words64": list(struct.unpack("<9Q", raw)),
            "opaque_subrecords": [
                {"offset": offset, **triple(addr + offset, inspect_payload=True)}
                for offset in (0, 24, 48)
            ],
        })
    owner = triple(estimator + 0x98)
    assert owner["classification"] == "bounded_candidate_vector", owner
    assert owner["byte_count"] == 8, ("expected one first-image owner slot", owner)
    first = vm.u64(owner["begin"])
    assert first == allocated_record, ("original owner pointer changed", first, allocated_record)
    return {"outer": {**outer, "record_count": len(records)},
            "records": records, "owner": owner,
            "owner_first_record_ptr": first,
            "allocated_record_ptr": allocated_record}


def capture_original_caller_output(vm, output_address, expected_converter_features, processor):
    """Read native wrapper x4 destination AFTER 0x125b28/0x125c78/0x125f04.

    ARM64 0x126278..0x1262b0 swaps 3x 24-byte extractor records into
    the 0x30-byte per-level caller vector; the second 24-byte member is
    the latitude boundary vector. Never manufacture sorted features.
    """
    import hashlib
    def vector(address, max_bytes=1048576):
        ptrs = struct.unpack("<3Q", bytes(vm.uc.mem_read(address, 24)))
        b,e,c = ptrs
        out = {"begin":b,"end":e,"capacity":c}
        if b == e == c == 0:
            out["classification"]="empty"
            out["byte_count"]=0
            return out
        if not (b and b <= e <= c and e-b <= max_bytes):
            out["classification"]="invalid"
            return out
        payload=bytes(vm.uc.mem_read(b,e-b)) if e>b else b""
        out.update(classification="bounded",byte_count=len(payload),
                   sha256=hashlib.sha256(payload).hexdigest(),raw_hex=payload.hex())
        return out

    outer=vector(output_address, 48*32)
    assert outer["classification"]=="bounded", ("original caller output not allocated",outer)
    assert outer["byte_count"] == 3 * 48, ("original wrapper level count/stride",outer)
    levels=[]
    for i in range(3):
        address = outer["begin"]+i*48
        raw=bytes(vm.uc.mem_read(address,48))
        feature_vec=vector(address, 64*50000)
        boundary_vec=vector(address+24, 4*300)
        expected=expected_converter_features[i]
        row={"level":i,"record_hex":raw.hex(),
             "output_feature_vector":feature_vec,
             "output_bin_boundary_vector":boundary_vec,
             "native_converter_count":expected["count"]}
        if feature_vec["classification"]=="bounded":
            size=feature_vec["byte_count"]
            row["native_feature_stride64_candidate"]=(size%64==0)
            row["feature_count_stride64"]=size//64 if size%64==0 else None
            if size%64==0:
                parsed=[]
                payload=bytes.fromhex(feature_vec["raw_hex"])
                for k in range(size//64):
                    rec=payload[k*64:(k+1)*64]
                    record={"index":k,"raw_hex":rec.hex(),
                            "xy_bits":list(struct.unpack("<2I",rec[8:16])),
                            "direction_bits":list(struct.unpack("<2I",rec[16:24]))}
                    db,de,dc=struct.unpack("<3Q",rec[40:64])
                    record["descriptor_vector"]={"begin":db,"end":de,"capacity":dc}
                    if db and de-db==64 and dc>=de:
                        descriptor=list(bytes(vm.uc.mem_read(db,64)))
                        record["descriptor"]=descriptor
                    parsed.append(record)
                row["decoded_stride64_features"]=parsed
                # Construct original conversion-order indices only when
                # every retained 64-byte record matches an existing native
                # converter record (not merely the same feature count).
                orig=expected["features"]
                used=set()
                perm=[]
                for feat in parsed:
                    matches=[idx for idx,o in enumerate(orig)
                             if idx not in used
                             and o["xy_bits"]==feat["xy_bits"]
                             and o["direction_bits"]==feat["direction_bits"]
                             and o["descriptor"]==feat.get("descriptor")]
                    if not matches:
                        perm=None
                        break
                    at=matches[0]
                    used.add(at)
                    perm.append(at)
                row["original_converter_permutation"]=perm
        if boundary_vec["classification"]=="bounded":
            raw_bins=bytes.fromhex(boundary_vec["raw_hex"])
            row["candidate_boundary_count_int32"]=len(raw_bins)//4 if len(raw_bins)%4==0 else None
            if len(raw_bins)%4==0:
                row["candidate_boundaries_i32"]=list(struct.unpack("<"+"i"*(len(raw_bins)//4),raw_bins))
        levels.append(row)
    return {"output_pointer":output_address,"outer":outer,"levels":levels,
            "temporary_latitude_keys_vector":vector(processor+0x158,64*50000)}

def execute(name, fov, decoded_size, index, matcher_width):
    # Original GCam synthetic fixture variant: ONLY source input pixel bytes
    # differ, with untouched original native graph/feature/matcher/solver.
    # Default (0) preserves exact prior checkpoint395-406 behavior.
    checkpoint407_third_shift = int(os.environ.get("PHOTOSPHERE_THIRD_SHIFT407", "0"))
    assert checkpoint407_third_shift in (0,2),(
        "unsupported source-original fixture pixel shift",
        checkpoint407_third_shift)
    # Opt-in original next fourth 1↔3 descriptor matcher: previous source
    # graph/postlink modes remain unchanged unless explicitly requested.
    checkpoint474_node_allocator = os.environ.get("PHOTOSPHERE_FOURTH_CERES474") == "1"
    checkpoint473_storage = (checkpoint474_node_allocator or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES473") == "1")
    checkpoint472_caller_frontier = (checkpoint473_storage or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES472") == "1")
    checkpoint471_memmove_return = (checkpoint472_caller_frontier or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES471") == "1")
    checkpoint470_residual_array = (checkpoint471_memmove_return or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES470") == "1")
    checkpoint469_residual_ctor = (checkpoint470_residual_array or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES469") == "1")
    checkpoint468_allocator = (checkpoint469_residual_ctor or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES468") == "1")
    checkpoint467_caller = (checkpoint468_allocator or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES467") == "1")
    checkpoint466_fourth_tree = (checkpoint467_caller or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES466") == "1")
    checkpoint465_fourth_parameter = (checkpoint466_fourth_tree or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES465") == "1")
    checkpoint463_third_parameter = (checkpoint465_fourth_parameter or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES463") == "1")
    checkpoint462_second_tree_insert = (checkpoint463_third_parameter or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES462") == "1")
    checkpoint461_second_parameter = (checkpoint462_second_tree_insert or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES461") == "1")
    checkpoint460_first_tree_insert = (checkpoint461_second_parameter or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES460") == "1")
    checkpoint459_first_parameter = (checkpoint460_first_tree_insert or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES459") == "1")
    checkpoint458_postsort = (checkpoint459_first_parameter or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES458") == "1")
    checkpoint457_small_sort = (checkpoint458_postsort or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES457") == "1")
    checkpoint456_scratch_copy = (checkpoint457_small_sort or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES456") == "1")
    checkpoint455_first_registration = (checkpoint456_scratch_copy or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES455") == "1")
    checkpoint454_problem_ctor = (checkpoint455_first_registration or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES454") == "1")
    checkpoint453_problem_ctor = (checkpoint454_problem_ctor or
        os.environ.get("PHOTOSPHERE_FOURTH_CERES453") == "1")
    checkpoint451_point_row = (checkpoint453_problem_ctor or
        os.environ.get("PHOTOSPHERE_FOURTH_ROW451") == "1")
    checkpoint450_point_wiring = (checkpoint451_point_row or
        os.environ.get("PHOTOSPHERE_FOURTH_WIRING450") == "1")
    checkpoint448_cost_owner = (checkpoint450_point_wiring or
        os.environ.get("PHOTOSPHERE_FOURTH_OWNER448") == "1")
    checkpoint447_point_cost = (checkpoint448_cost_owner or
        os.environ.get("PHOTOSPHERE_FOURTH_COST447") == "1")
    checkpoint446_source_options = (checkpoint447_point_cost or
        os.environ.get("PHOTOSPHERE_FOURTH_OPTIONS446") == "1")
    checkpoint445_loss_call = (checkpoint446_source_options or
        os.environ.get("PHOTOSPHERE_FOURTH_LOSS445") == "1")
    checkpoint444_first_point = (checkpoint445_loss_call or
        os.environ.get("PHOTOSPHERE_FOURTH_POINT444") == "1")
    checkpoint443_native_residual = (checkpoint444_first_point or
        os.environ.get("PHOTOSPHERE_FOURTH_RESIDUAL443") == "1")
    checkpoint442_native_getters = (checkpoint443_native_residual or
        os.environ.get("PHOTOSPHERE_FOURTH_GETTERS442") == "1")
    checkpoint441_solver_loop = (checkpoint442_native_getters or
        os.environ.get("PHOTOSPHERE_FOURTH_SOLVER441") == "1")
    checkpoint440_fov_copy = (checkpoint441_solver_loop or
        os.environ.get("PHOTOSPHERE_FOURTH_FOV440") == "1")
    checkpoint439_postgraph_libm = (checkpoint440_fov_copy or
        os.environ.get("PHOTOSPHERE_FOURTH_LIBM439") == "1")
    checkpoint437_postgraph = (checkpoint439_postgraph_libm or
        os.environ.get("PHOTOSPHERE_FOURTH_POSTGRAPH437") == "1")
    checkpoint436_graph = (checkpoint437_postgraph or
        os.environ.get("PHOTOSPHERE_FOURTH_NATIVE_GRAPH436") == "1")
    checkpoint434_constructor = (checkpoint436_graph or
        os.environ.get("PHOTOSPHERE_FOURTH_CONSTRUCTOR434") == "1")
    checkpoint432_status_writes = (checkpoint434_constructor or
        os.environ.get("PHOTOSPHERE_FOURTH_STATUS_WRITES432") == "1")
    checkpoint426_postgraph = (checkpoint432_status_writes or
        os.environ.get("PHOTOSPHERE_FOURTH_POSTTHIRD_GRAPH426") == "1")
    checkpoint425_third_graph = (checkpoint426_postgraph or
        os.environ.get("PHOTOSPHERE_FOURTH_THIRD_GRAPH425") == "1")
    checkpoint424_third_robust = (checkpoint425_third_graph or
        os.environ.get("PHOTOSPHERE_FOURTH_THIRD_ROBUST424") == "1")
    checkpoint423_third_descriptor = (checkpoint424_third_robust or
        os.environ.get("PHOTOSPHERE_FOURTH_THIRD_MATCH423") == "1")
    checkpoint421_postreject = (checkpoint423_third_descriptor or
        os.environ.get("PHOTOSPHERE_FOURTH_POSTREJECT421") == "1")
    checkpoint419_second_robust = (checkpoint421_postreject or
        os.environ.get("PHOTOSPHERE_FOURTH_SECOND_ROBUST419") == "1")
    checkpoint418_second_descriptor = (checkpoint419_second_robust or
        os.environ.get("PHOTOSPHERE_FOURTH_SECOND_MATCH418") == "1")
    checkpoint416_fourth_postgraph = (checkpoint418_second_descriptor or
        os.environ.get("PHOTOSPHERE_FOURTH_POSTGRAPH416") == "1")
    checkpoint414_fourth_graph = (checkpoint416_fourth_postgraph or
        os.environ.get("PHOTOSPHERE_FOURTH_GRAPH414") == "1")
    checkpoint411_fourth_robust = (checkpoint414_fourth_graph or
        os.environ.get("PHOTOSPHERE_FOURTH_ROBUST411") == "1")
    checkpoint409_fourth_mode = (checkpoint411_fourth_robust or
        os.environ.get("PHOTOSPHERE_FOURTH409") == "1")
    if checkpoint409_fourth_mode:
        assert checkpoint407_third_shift == 2, (
            "fourth native x+3 requires original x+0/x+1/x+2 sources",
            checkpoint407_third_shift)
    checkpoint407_alternate_mode = checkpoint407_third_shift == 2
    # Shift407 implies the same original full second postlink execution.
    extend_second_postlink = (checkpoint407_alternate_mode or
        os.environ.get("PHOTOSPHERE_EXTEND_SECOND_POSTLINK") == "1")
    extend_second_graph = (extend_second_postlink or
        os.environ.get("PHOTOSPHERE_EXTEND_SECOND_GRAPH") == "1")
    extend_second_robust = (extend_second_graph or
        os.environ.get("PHOTOSPHERE_EXTEND_SECOND_ROBUST") == "1")
    extend_second_matcher = (extend_second_robust or
        os.environ.get("PHOTOSPHERE_EXTEND_SECOND_MATCHER") == "1")
    vm = mod.VM()
    if decoded_size[0]*decoded_size[1] >= 128*96:
        vm.uc.mem_map(vm.ns["ARENA"]+0x200000,0x1000000)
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
    # Original 0x125bf4..0x125c3c calls Bionic's hypotf via PLT
    # 0x3fbc60 after obtaining the source-feature world ray through
    # original StandardRosette +0xa0. This is a *declared host import*,
    # not a replacement for original native feature/rosette code.
    original_hypotf_calls=[]
    def hypotf_import(v):
        import unicorn.arm64_const as arm
        x=v.uc.reg_read(UC_ARM64_REG_S0)
        y=v.uc.reg_read(arm.UC_ARM64_REG_S1)
        out=mod.bits(math.hypot(mod.value(x),mod.value(y)))
        original_hypotf_calls.append([x,y,out])
        v.uc.reg_write(UC_ARM64_REG_S0,out)
        v.ret()
    vm.overrides[0x3fbc60]=hypotf_import
    # The original StandardRosette overlap gate 0x316a40 invokes
    # Bionic acosf at PLT 0x3fbbd0; checkpoint215 already resolved
    # its exact pinned-ELF import. This declared HOST libm shim
    # prevents a call through an unresolved ELF PLT/GOT address 0,
    # without changing the native gate instructions themselves.
    gate_libm_calls=[]
    def native_gate_host_math(symbol, fn):
        def callback(v):
            arg=v.uc.reg_read(UC_ARM64_REG_S0)
            try:
                result=fn(mod.value(arg))
            except ValueError:
                result=float("nan")
            bits=mod.bits(result)
            gate_libm_calls.append([symbol,arg,bits])
            v.uc.reg_write(UC_ARM64_REG_S0,bits)
            v.ret()
        return callback
    vm.overrides[0x3fbbd0]=native_gate_host_math("acosf",math.acos)
    vm.overrides[0x3fbbe0]=native_gate_host_math("sinf",math.sin)
    vm.overrides[0x3fbc20]=native_gate_host_math("asinf",math.asin)
    vm.overrides[0x3fbc50]=native_gate_host_math("cosf",math.cos)
    # Native 0x3f45ec..0x3f4610 enters a compiler/runtime
    # synchronization shim at 0x3fc6a0, which the old single-threaded
    # checkpoint206 fixture identified as a pthread lock dispatch.
    # Its 0x3fbb00 target is the ELF PLT *resolver entry*, NOT a
    # per-symbol relocation. Avoid fabricating a bogus symbol lookup.
    # This single-threaded host mutex stand-in returns success but
    # does not replace native robust estimator/model/sampler code.
    native_mutex_host_calls=[]
    def native_mutex_host(v):
        native_mutex_host_calls.append({
            "dispatcher":"0x3fc6a0",
            "entry_pc":hex(v.uc.reg_read(UC_ARM64_REG_PC)),
            "arg_x0":v.uc.reg_read(UC_ARM64_REG_X0),
            "scope":"single-thread-only imported synchronization shim"
        })
        v.ret(0)
    vm.overrides[0x3fc6a0]=native_mutex_host
    vm.overrides[0x3fbb00]=native_mutex_host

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

    # The original post-extractor registration reads estimator+0x214.
    # Previous fixture allocated 0x200 and stopped before that access.
    # Keep this synthetic native object backed over its complete known
    # 0x218-byte source-instruction address range.
    estimator = vm.alloc(0x280)
    # Replay EXACT original 0x11c910–0x11c920 constructor writes:
    # 0x11c91c: str xzr,[x19,#e8]!
    # 0x11c920: stp xzr,x9,[x19,#d8] (x9=x19+e8)
    # plus original 0x11c960: str xzr,[x19,#f0].
    # Previous synthetic estimator omitted this inline tree sentinel,
    # causing a bogus ELF-header pointer at native 0x11dc88.
    # This is source-instruction-derived object construction, NOT a
    # patched postlink branch or a guessed heap graph pointer.
    vm.uc.mem_write(estimator+0xd8,struct.pack("<3Q",0,estimator+0xe8,0))
    vm.uc.mem_write(estimator+0xf0,struct.pack("<Q",0))
    observed["native_original_constructor_tree_sentinel"]={
        "constructor_pc":"0x11c918-0x11c920",
        "constructor_counter_pc":"0x11c960",
        "inline_sentinel_offset_hex":"0xe8",
        "owner_head_offset_hex":"0xe0",
        "owner_tree_counter_offset_hex":"0xf0",
        "original_ctor_state_u64":[0,estimator+0xe8,0,0],
        "constructor_instructions_replayed":True
    }
    vm.uc.mem_write(estimator + 0x08, struct.pack("<Q", processor))
    vm.uc.mem_write(estimator + 0x78, struct.pack("<Q", provider))
    vm.uc.mem_write(estimator + 0x80, struct.pack("<Q", second_provider))
    vm.uc.mem_write(estimator + 0x68, struct.pack("<Q", rosettes[0]))
    vm.uc.mem_write(estimator + 0x70, struct.pack("<Q", rosettes[1]))
    vm.uc.mem_write(estimator + 0x88, struct.pack("<I", matcher_width))
    # Original factory 0x11c8f0 allocates 0xc8 bytes, passes 35 to
    # original config constructor 0x11d0f0 and stores its pointer at
    # estimator+0x28 (checkpoint220 verified factory/source addresses).
    # Here call that ORIGINAL native constructor rather than populating
    # synthetic tuner values or leaving matcher config null.
    native_robust_config=vm.alloc(0xc8)
    original_cfg_return=vm.call(0x11d0f0,native_robust_config,35)
    assert struct.unpack("<I",bytes(vm.uc.mem_read(native_robust_config,4)))[0]==35
    vm.uc.mem_write(estimator+0x28,struct.pack("<Q",native_robust_config))
    observed["original_robust_config_factory_lineage"]={
        "original_factory":"0x11c8f0",
        "original_constructor":"0x11d0f0",
        "factory_allocated_bytes":0xc8,
        "point_row_cap":35,
        "original_return_x0":original_cfg_return,
        "original_config_ptr":native_robust_config,
        "first_config_words_u32":list(struct.unpack(
            "<8I",bytes(vm.uc.mem_read(native_robust_config,32))))
    }

    pose = vm.alloc(0x40)
    # Checkpoint246 established the original +0x60 ABI expects nine
    # contiguous row-major f32 pose words. A zeroed alloc is NOT identity:
    # it collapses all downstream world rays to (0, 0, 0).
    identity_pose = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
    vm.uc.mem_write(pose, struct.pack("<9f", *identity_pose))
    observed["supplied_pose_bits"] = list(struct.unpack("<9I", vm.uc.mem_read(pose, 36)))
    # The original image pointer x1 is dereferenced only after bitset
    # setup, at 0x11d8d8: [image+8] -> image descriptor;
    # descriptor+8 contains its width. Supply a synthetic registration
    # image with exactly the already-normalized camera width so that
    # original resize bridge 0x11f3c4 is not triggered.
    normalized_width = matcher_width or decoded_size[0]
    assert normalized_width == decoded_size[0], "no synthetic resize bridge"
    w,h=decoded_size
    stride=w+5
    def pixel_at(x,y):
        z=(x*0x9e3779b1 ^ y*0x85ebca6b ^ (x*y+1)*0xc2b2ae35)&0xffffffff
        z^=z>>16
        z=(z*0x7feb352d)&0xffffffff
        z^=z>>15
        return z&255
    pixels=bytearray([0xee]*(stride*h))
    for y in range(h):
        for x in range(w):
            pixels[y*stride+x]=pixel_at(x,y)
    image_buffer=vm.alloc(len(pixels))
    vm.uc.mem_write(image_buffer,bytes(pixels))
    image_descriptor=vm.alloc(0x50)
    vm.uc.mem_write(image_descriptor,vm.ns["desc"](image_buffer,w,h,stride,1))
    vm.uc.mem_write(image_descriptor+0x10,struct.pack("<I",1))
    vm.uc.mem_write(image_descriptor+0x18,struct.pack("<I",8))
    image=vm.alloc(0x30)
    vm.uc.mem_write(image+8,struct.pack("<Q",image_descriptor))
    observed["synthetic_pixels"]={
        "shape":[w,h],"stride":stride,
        "checksum_u64":sum((i+1)*v for i,v in enumerate(pixels))&0xffffffffffffffff
    }
    observed["native_detector_level_counts"]=[]
    observed["native_converter_features"]=[]
    observed["original_imported_hypotf_calls"]=original_hypotf_calls
    observed["native_original_stages"]=[]
    converter_target={"ptr":None}
    # Explicitly injected deterministic test stream for original native
    # sampler; the Android process-global PRNG state is NOT reproduced.
    controlled_rand_draws=[0,24]*550
    controlled_rand_calls=[]
    second_addimage={"active":False,"reached_second_wrapper_return":False}
    checkpoint409_fourth_probe={
        "active":False,
        "source_original_addimage_entry":"0x11d570",
        "original_fourth_native_image_index":3,
        "source_original_no_feature_matcher_or_graph_patches":True,
        "source_original_imported_bionic_rand_not_called_for_fourth":True,
        "original_native_descriptor_calls":[],
        "original_native_fourth_finalizer_graph436":{
            "source_original_abi_join_active":False,
            "source_original_graph_branch_pc":"0x11e930",
            "source_original_graph_callee_pc":"0x3172a4",
            "source_original_graph_return_pc":"0x11e934",
            "source_original_finalizer_full_function_not_executed":True,
            "source_original_ceres_not_executed":True,
            "source_graph_native_memory_not_host_patched":True,
        },
        "original_native_fourth_pair_constructor_provenance":{
            "source_original_temporary_pair_construction_events":[],
            "source_original_ctor_status_write_events":[],
            "source_original_appended_pair_status_write_events":[],
            "source_original_real_native_pair_owner_verified":False,
            "source_original_status_write_observer_did_not_modify_memory":True,
            "source_original_full_ceres_executed":False,
        },
        "original_native_fourth_pair_status_provenance":{
            "source_original_pair_status_owner_first_seen":[],
            "source_original_status_field_writes":[],
            "source_original_highlevel_return_status":[],
            "native_status_observer_did_not_write_source_memory":True,
            "original_ceres_executed":False,
            "original_bionic_rand_reproduced":False,
        },
        "original_native_fourth_postthird_graph":{
            "source_original_entered_postgraph":False,
            "source_original_decision_pcs":[],
            "source_native_first_and_third_pairs_verified":False,
            "source_original_relative_constructor_entered":False,
            "source_original_global_ceres_executed":False,
            "source_native_graph_host_patched":False,
        },
        "original_native_fourth_third_graph":{
            "active":False,
            "source_native_third_point_rows_28_hex":[],
            "source_original_third_point_vector_progression":[],
            "source_original_third_first_directed_link":False,
            "source_original_third_second_directed_link":False,
            "source_original_third_reciprocal_graph_verified":False,
            "source_native_original_graph_host_patched":False,
            "source_original_constructor_executed":False,
            "source_original_ceres_executed":False,
        },
        "original_native_fourth_third_robust":{
            "native_original_robust_calls":0,
            "native_original_trial_count":0,
            "native_original_svd_call_count":0,
            "test_controlled_imported_rand_values":[],
            "native_android_bionic_rand_reproduced":False,
            "source_original_refit_executed":False,
        },
        "original_native_fourth_third_descriptor":{
            "native_selected_candidate_image":None,
            "source_original_third_matcher_entered":False,
            "source_original_third_matcher_threshold_reached":False,
            "source_original_third_robust_executed":False,
            "source_original_third_graph_appended":False,
            "source_original_constructor_executed":False,
            "native_source_graph_host_patched":False,
        },
        "original_native_fourth_postreject":{
            "source_second_original_robust_rejected":False,
            "source_second_original_highlevel_return_seen":False,
            "source_postreject_pcs":[],
            "source_first_pair_graph_preserved":False,
            "source_following_matcher_entered":False,
            "source_relative_constructor_executed":False,
            "source_ceres_executed":False,
            "source_graph_host_patched":False,
        },
        "original_native_fourth_second_robust":{
            "native_original_robust_calls":0,
            "native_original_trial_count":0,
            "native_original_svd_call_count":0,
            "test_controlled_imported_rand_values":[],
            "native_android_bionic_rand_reproduced":False,
            "source_original_refit_executed":False,
        },
        "original_native_fourth_second_descriptor":{
            "original_source_selected_second_candidate":None,
            "original_native_second_descriptor_body_entered":False,
            "original_native_second_descriptor_threshold_reached":False,
            "original_native_second_robust_executed":False,
            "source_original_second_pair_graph_appended":False,
            "source_original_second_candidate_constructor_executed":False,
            "source_original_full_ceres_executed":False,
            "source_host_overrode_matcher_or_native_graph":False,
        },
        "original_native_fourth_postgraph":{
            "source_original_postgraph_active":False,
            "source_original_postgraph_observed_pcs":[],
            "source_original_next_candidate_matcher_executed":False,
            "source_original_relative_pair_constructor_executed":False,
            "source_original_full_ceres_executed":False,
            "native_graph_memory_host_patched":False,
        },
        "original_native_fourth_graph":{
            "source_fourth_original_point_writer_pc":"0x122384",
            "source_original_reciprocal_link_callee_pc":"0x122dbc",
            "source_original_point_rows_28_hex":[],
            "source_original_point_owner_progression":[],
            "source_original_first_directed_link_executed":False,
            "source_original_second_directed_link_executed":False,
            "source_original_reciprocal_graph_verified":False,
            "source_native_graph_memory_not_modified_by_host":True,
            "source_native_relative_pair_constructor_not_executed":True,
        },
        "original_native_fourth_robust":{
            "native_original_robust_calls":0,
            "native_original_trial_count":0,
            "native_original_svd_call_count":0,
            "test_controlled_imported_rand_values":[],
            "native_android_bionic_rand_reproduced":False,
            "original_native_graph_adjacency_not_run":True,
            "original_fourth_full_ceres_not_run":True,
        },
        "original_native_highlevel_return_observations":[],
        "original_native_fourth_matcher_threshold_events":[],
        "source_original_graph_pair_created_for_fourth":False,
        "source_original_relative_pair_constructor_executed":False,
        "source_original_full_solver_ceres_executed":False,
    }
    third_probe={"active":False,"original_third_wrapper_return_seen":False,
        "original_third_matcher_entry_reached":False,"original_third_gate_entries":[],
        "original_third_gate_results":[],"original_third_registration_pcs":[]}
    original_second_point_row_calls=[]
    original_second_weight_pcs=[]
    original_matcher_owned_row_vector_progression=[]
    original_matcher_owned_25_row_snapshot={}
    source_original_25_row_solver_probe={}
    checkpoint382_huber_factory={}
    checkpoint383_third_original_sampler={}
    checkpoint385_third_original_svd={}
    checkpoint403_second_postlink={
        "source_original_second_postlink_active":False,
        "native_source_postlink_trace":[],
        "source_original_second_pair_constructor_body_executed":False,
        "native_original_full_solver_executed":False,
        "native_android_bionic_rand_reproduced":False,
        "source_original_endpoint":None,
    }
    checkpoint401_second_source_graph={
        "native_original_second_point_writer_pc":"0x122384",
        "native_original_second_link_callee_pc":"0x122dbc",
        "native_source_point_row_calls":[],
        "native_source_point_vector_growth":[],
        "second_native_highlevel_return_reached":False,
        "original_second_first_link_executed":False,
        "original_second_second_link_executed":False,
        "source_second_reciprocal_delta_verified":False,
        "source_original_second_pair_constructor_executed":False,
        "source_original_ceres_or_device_pixels_executed":False,
    }
    checkpoint399_second_robust={
        "active":False,
        "source_native_ransac_trial_count":0,
        "source_native_rand_draws":[],
        "source_native_svd_call_count":0,
        "original_full_second_ceres_executed":False,
    }
    checkpoint395_third_postlink={
        "native_original_postlink_instruction_trace":[],
        "original_native_both_reciprocal_links_earlier":False,
        "original_native_postlink_branch_reached":False,
        "original_native_postlink_tree_mutation_executed":False,
        "original_native_next_matcher_not_executed":True,
        "original_native_pair_constructor_not_executed":True,
        "original_full_ceres_and_device_pixels_unexecuted":True,
        "original_source_endpoint":None,
    }
    checkpoint393_third_source_graph={
        "original_third_native_first_link_executed":False,
        "original_third_native_second_link_executed":False,
        "original_native_pair_candidate_processing_executed":False,
        "original_bionic_rand_reproduced":False,
        "original_graph_records_not_host_created":True,
    }
    checkpoint391_third_matcher_owned={
        "native_third_source_point_rows":[],
        "native_third_source_vector_growth":[],
        "original_third_native_robust_result_not_replaced":True,
        "original_addimage_graph_links_executed_here":False,
        "original_numerical_ceres_executed_here":False,
        "native_third_highlevel_matcher_return_reached":False,
    }
    checkpoint388_third_native_full={
        "native_third_550_trials_finished":False,
        "native_third_refit_executed":False,
        "original_bionic_rand_reproduced":False,
        "original_ceres_executed":False,
        "source_third_trials":[],
    }
    checkpoint385_huber_evaluate={}

    source_pair_provenance={"postlink_exit_seen":False,
        "pair_matrix_abi_reached":False,
        "postlink_branch_pcs":[],
        "postlink_guard_snapshots":[],
        "sp_writes_after_postlink":[]}
    def watch_pair_matrix_stack_write(uc,access,address,size,value,_):
        if not source_pair_provenance["postlink_exit_seen"] or source_pair_provenance["pair_matrix_abi_reached"]:
            return
        current_sp=uc.reg_read(UC_ARM64_REG_SP)
        if not (current_sp+0x140<=address<current_sp+0x210):
            return
        if len(source_pair_provenance["sp_writes_after_postlink"])<128:
            source_pair_provenance["sp_writes_after_postlink"].append({
                "pc":hex(uc.reg_read(UC_ARM64_REG_PC)),
                "address":hex(address),
                "sp_offset_at_write":hex(address-current_sp),
                "size":size,
                "raw_value_hex":(int(value)&((1<<64)-1)).to_bytes(8,"little",signed=False)[:min(size,8)].hex()
            })

    native_first_output={"ptr":None}

    def observe_original_pair_status_write(uc, access, address, size, value, _):
        # Native ARM64 writes only, filtered to source pair.owner+0x40.
        if not (checkpoint432_status_writes and
                checkpoint409_fourth_probe["active"]):
            return
        trace=checkpoint409_fourth_probe["original_native_fourth_pair_status_provenance"]
        assert len(trace["source_original_status_field_writes"])<128,(
            "native status write observer event overflow")
        trace["source_original_status_field_writes"].append({
            "source_original_pc":hex(uc.reg_read(UC_ARM64_REG_PC)),
            "source_status_field_address":hex(address),
            "source_write_size_bytes":size,
            "source_write_value_u64":hex(int(value)&((1<<64)-1)),
            "source_status_before_u32":struct.unpack("<I",bytes(
                uc.mem_read(address,4)))[0],
        })

    def observe_initial_original_pair_status(uc, native_owner, indices):
        record=checkpoint409_fourth_probe[
            "original_native_fourth_pair_status_provenance"]
        assert native_owner and native_owner%8==0
        original_index=list(struct.unpack("<2i",bytes(
            uc.mem_read(native_owner+0x44,8))))
        assert original_index==indices
        record["source_original_pair_status_owner_first_seen"].append({
            "source_pc":"0x122384",
            "source_original_pair_owner":hex(native_owner),
            "source_original_pair_indices_i32":original_index,
            "source_status_at_first_point_row_u32":struct.unpack(
                "<I",bytes(uc.mem_read(native_owner+0x40,4)))[0],
        })
        uc.hook_add(UC_HOOK_MEM_WRITE,observe_original_pair_status_write,
                    begin=native_owner+0x40,end=native_owner+0x43)

    source_ctor_status_watch_addresses=set()

    def observe_source_native_constructor_status_write(uc, access, address, size,
                                                        value, _):
        # Actual ARM64 write to source 128-byte *temporary* pair.status,
        # watched only during the original 0x316d94 constructor call.
        if not (checkpoint434_constructor and
                checkpoint409_fourth_probe["active"]):
            return
        provenance=checkpoint409_fourth_probe[
            "original_native_fourth_pair_constructor_provenance"]
        events=provenance["source_original_temporary_pair_construction_events"]
        if not events or not events[-1].get("_source_constructor_call_active"):
            return
        current=events[-1]
        status_ptr=int(current["original_temporary_status_ptr"],16)
        if address>status_ptr+3 or address+size<=status_ptr:
            return
        pc=uc.reg_read(UC_ARM64_REG_PC)
        writes=provenance["source_original_ctor_status_write_events"]
        assert len(writes)<48,("original constructor status writer overflow",len(writes))
        writes.append({
            "source_pc":hex(pc),
            "native_candidate_index":current["source_candidate_index"],
            "source_write_address":hex(address),
            "source_original_write_size":size,
            "source_original_write_value_u64":hex(int(value)&((1<<64)-1)),
            "source_original_status_before_u32":struct.unpack(
                "<I",bytes(uc.mem_read(status_ptr,4)))[0],
        })

    source_appended_pair_watch_addresses=set()

    def observe_original_appended_pair_status_write(uc,access,address,size,value,_):
        # Only source-native writes to a *real* 128-byte pair vector element
        # whose owner address was observed immediately after 0x3171cc return.
        if not (checkpoint434_constructor and checkpoint409_fourth_probe["active"]):
            return
        proof=checkpoint409_fourth_probe[
            "original_native_fourth_pair_constructor_provenance"]
        events=proof["source_original_temporary_pair_construction_events"]
        current=next((row for row in reversed(events)
            if row.get("source_original_appended_pair_owner")
            and int(row["source_original_appended_pair_owner"],16)+0x40
                <=address<
                int(row["source_original_appended_pair_owner"],16)+0x44),None)
        if current is None:return
        writes=proof["source_original_appended_pair_status_write_events"]
        assert len(writes)<96,("source original appended status write budget",len(writes))
        writes.append({
            "source_pc":hex(uc.reg_read(UC_ARM64_REG_PC)),
            "source_candidate_index":current["source_candidate_index"],
            "source_write_address":hex(address),
            "source_original_write_size":size,
            "source_original_write_value_u64":hex(int(value)&((1<<64)-1)),
            "source_original_status_before_u32":struct.unpack(
                "<I",bytes(uc.mem_read(
                    int(current["source_original_appended_pair_owner"],16)+0x40,4)))[0],
        })

    def native_hook(uc, pc, size, _):
        # Checkpoint409 is a FOURTH real original AddImage, with a new
        # x+3 image buffer and the source-created three-image graph.
        # This observer is deliberately entirely separate from all earlier
        # first/second/third hook receipts and stops BEFORE original RANSAC
        # (not by emulating, patching, or skipping any native algorithm).
        if checkpoint409_fourth_probe["active"]:
            import unicorn.arm64_const as arm
            fourth=checkpoint409_fourth_probe
            if checkpoint434_constructor and pc in (
                    0x120998,0x12099c,0x1209a4,0x1209a8,0x120eb8,0x120edc):
                proof=fourth["original_native_fourth_pair_constructor_provenance"]
                entries=proof["source_original_temporary_pair_construction_events"]
                calls=fourth["original_native_descriptor_calls"]
                assert calls,("original native temporary-pair probe without matcher")
                candidate=calls[-1]["native_candidate_index_w25"]
                if pc==0x120998:
                    assert len(entries)<3,("more than three original fourth pair constructors")
                    sp=uc.reg_read(UC_ARM64_REG_SP)
                    temp=sp+0xe0
                    vector=uc.reg_read(arm.UC_ARM64_REG_X23)
                    assert vector==int(calls[-1][
                        "source_64bit_native_args_x0_x7"][7],16),(
                        "original X7 to X23 pair vector ABI",candidate,hex(vector))
                    begin,end,cap=struct.unpack("<3Q",bytes(
                        uc.mem_read(vector,24)))
                    # This vector may already contain records from earlier
                    # AddImage candidates. Do not impose a fabricated four-
                    # element ceiling. Retain the original raw header even
                    # if its count is not yet provably 128-byte aligned.
                    before_valid=(begin==end==cap==0) or (
                        begin>0 and begin<=end<=cap and
                        (end-begin)%128==0)
                    entries.append({
                        "source_candidate_index":candidate,
                        "source_current_index":uc.reg_read(arm.UC_ARM64_REG_W27),
                        "source_original_robust_w24":uc.reg_read(
                            arm.UC_ARM64_REG_W24),
                        "source_native_constructor_call_pc":"0x120998",
                        "source_original_constructor_callee_pc":"0x316d94",
                        "source_original_vector_x23":hex(vector),
                        "original_temporary_record_ptr":hex(temp),
                        "original_temporary_status_ptr":hex(temp+0x40),
                        "source_original_temp_status_before_ctor":struct.unpack(
                            "<I",bytes(uc.mem_read(temp+0x40,4)))[0],
                        "source_original_vector_before":[
                            hex(begin),hex(end),hex(cap)],
                        "source_original_vector_header_before_canonical":
                            bool(before_valid),
                        "source_original_vector_count_before":
                            (end-begin)//128 if before_valid and begin else (
                                0 if before_valid else None),
                        "_source_constructor_call_active":True,
                    })
                    if temp+0x40 not in source_ctor_status_watch_addresses:
                        uc.hook_add(UC_HOOK_MEM_WRITE,
                            observe_source_native_constructor_status_write,
                            begin=temp+0x40,end=temp+0x43)
                        source_ctor_status_watch_addresses.add(temp+0x40)
                else:
                    assert entries and entries[-1][
                        "source_candidate_index"]==candidate,(
                        "native fourth pair constructor candidate changed",
                        candidate,entries[-1])
                    row=entries[-1]
                    temp=int(row["original_temporary_record_ptr"],16)
                    vector=int(row["source_original_vector_x23"],16)
                    if pc==0x12099c:
                        row["_source_constructor_call_active"]=False
                        row["source_native_temp_status_after_constructor_u32"]=(
                            struct.unpack("<I",bytes(
                                uc.mem_read(temp+0x40,4)))[0])
                        row["source_native_temp_endpoints_after_constructor_i32"]=list(
                            struct.unpack("<2i",bytes(uc.mem_read(temp+0x44,8))))
                        row["source_original_temp_constructor_return_pc"]="0x12099c"
                    elif pc==0x1209a4:
                        assert not row["_source_constructor_call_active"]
                        assert uc.reg_read(arm.UC_ARM64_REG_X0)==vector
                        assert uc.reg_read(arm.UC_ARM64_REG_X1)==temp
                        row["source_original_vector_append_call_pc"]="0x1209a4"
                        row["source_original_append_callee_pc"]="0x3171cc"
                    elif pc==0x1209a8:
                        assert row.get("source_original_vector_append_call_pc")
                        begin,end,cap=struct.unpack("<3Q",bytes(
                            uc.mem_read(vector,24)))
                        assert begin and begin+128<=end<=cap
                        assert (end-begin)%128==0 and (cap-begin)%128==0
                        count=(end-begin)//128
                        if row["source_original_vector_count_before"] is not None:
                            assert count==row["source_original_vector_count_before"]+1,(
                                "native pair-vector append count",candidate,count,
                                row["source_original_vector_before"])
                        new_owner=end-128
                        native_status=struct.unpack("<I",bytes(
                            uc.mem_read(new_owner+0x40,4)))[0]
                        pair_indices=list(struct.unpack("<2i",bytes(
                            uc.mem_read(new_owner+0x44,8))))
                        assert pair_indices==[candidate,3],(
                            "original native output pair indices",candidate,
                            pair_indices)
                        # Source copy/move semantics are an object of study,
                        # not an assumed invariant. A transition during the
                        # original append helper must remain observable.
                        copied_unchanged=(native_status==row[
                            "source_native_temp_status_after_constructor_u32"])
                        row.update({
                            "source_original_vector_append_return_pc":"0x1209a8",
                            "source_original_vector_after":[
                                hex(begin),hex(end),hex(cap)],
                            "source_original_vector_count_after":count,
                            "source_original_appended_pair_owner":hex(new_owner),
                            "source_original_appended_pair_status_u32":native_status,
                            "source_original_appended_pair_indices_i32":pair_indices,
                            "source_original_temp_status_copied_exactly":
                                copied_unchanged,
                        })
                        target_status=new_owner+0x40
                        if target_status not in source_appended_pair_watch_addresses:
                            uc.hook_add(UC_HOOK_MEM_WRITE,
                                observe_original_appended_pair_status_write,
                                begin=target_status,end=target_status+3)
                            source_appended_pair_watch_addresses.add(target_status)
                    elif pc==0x120eb8:
                        if candidate in (0,2):
                            begin,end,cap=struct.unpack("<3Q",bytes(
                                uc.mem_read(uc.reg_read(arm.UC_ARM64_REG_X23),24)))
                            assert end-128==int(row[
                                "source_original_appended_pair_owner"],16)
                            row["source_native_last_pair_end_minus_128_verified"]=True
                            if "source_original_status_before_first_point_append_u32" not in row:
                                row["source_original_status_before_first_point_append_u32"]=(
                                    struct.unpack("<I",bytes(uc.mem_read(end-128+0x40,4)))[0])
                    elif pc==0x120edc:
                        if candidate in (0,2):
                            assert uc.reg_read(arm.UC_ARM64_REG_X0)==int(row[
                                "source_original_appended_pair_owner"],16)
                            row["source_original_point_append_owner_same_as_ctor"]=True
                            if "source_original_status_at_first_0x120edc_u32" not in row:
                                row["source_original_status_at_first_0x120edc_u32"]=(
                                    struct.unpack("<I",bytes(uc.mem_read(
                                        uc.reg_read(arm.UC_ARM64_REG_X0)+0x40,4)))[0])
                            row["source_original_point_append_call_count"]=(
                                row.get("source_original_point_append_call_count",0)+1)
                            assert row["source_original_point_append_call_count"]<=35
            # Checkpoint416 starts ONLY after the first original
            # native 0↔3 reciprocal adjacency links are complete.
            # Trace actual source ARM64 decisions without changing the
            # graph mask, registers, C++ owner vectors, or branch targets.
            graph416=fourth["original_native_fourth_graph"]
            post416=fourth["original_native_fourth_postgraph"]
            if checkpoint426_postgraph and fourth[
                "original_native_fourth_postthird_graph"][
                    "source_original_entered_postgraph"]:
                post426=fourth["original_native_fourth_postthird_graph"]
                graph3=fourth["original_native_fourth_third_graph"]
                assert graph3["source_original_third_reciprocal_graph_verified"]
                if pc in (0x11dbc0,0x11dc18,0x11dc6c,0x11dd64,
                          0x11de1c,0x11de34,0x11db88,0x11e014):
                    posttrace426=post426["source_original_decision_pcs"]
                    assert len(posttrace426)<128,(
                        "original fourth post-third graph observer bound",
                        len(posttrace426))
                    posttrace426.append({
                        "source_pc":hex(pc),
                        "source_current_w21":uc.reg_read(arm.UC_ARM64_REG_W21),
                        "source_candidate_w25":uc.reg_read(arm.UC_ARM64_REG_W25),
                        "source_status_w28":uc.reg_read(arm.UC_ARM64_REG_W28),
                        "source_graph_tree_counter_f0":vm.u64(estimator+0xf0),
                        "source_graph_tree_head_e0":hex(vm.u64(estimator+0xe0)),
                        "source_graph_tree_root_e8":hex(vm.u64(estimator+0xe8)),
                    })
                if pc in (0x11de34,0x11db88,0x11e014):
                    for side in ("a","b"):
                        owner=int(graph3["source_original_third_link_owner_"+side],16)
                        expected=graph3["source_original_third_owner_"+side+
                            "_after_both"]["source_original_8_byte_elements_hex"]
                        begin,end,cap=struct.unpack("<3Q",bytes(
                            uc.mem_read(owner+0x10,24)))
                        assert begin>0 and begin<=end<=cap and (end-begin)%8==0
                        raw=bytes(uc.mem_read(begin,end-begin))
                        actual=[raw[k:k+8].hex() for k in range(0,len(raw),8)]
                        assert actual==expected,(
                            "original fourth third accepted C++ graph not retained",
                            side,actual,expected)
                    assert graph416["source_original_reciprocal_graph_verified"]
                    post426["source_native_first_and_third_pairs_verified"]=True
                    post426["source_native_first_pair_0_to_3_retained"]=True
                    post426["source_native_third_pair_2_to_3_retained"]=True
                if pc==0x11de34:
                    post426.update({
                        "source_original_endpoint":"postthird_constructor_callsite",
                        "source_original_relative_constructor_callsite_pc":"0x11de34",
                        "source_original_relative_constructor_callee_pc":"0x316e24",
                        "source_original_constructor_x0_x7":[hex(uc.reg_read(
                            getattr(arm,f"UC_ARM64_REG_X{i}"))) for i in range(8)],
                    })
                    for target in (fourth,post416,
                                   fourth["original_native_fourth_postreject"]):
                        target["source_original_endpoint"]=post426[
                            "source_original_endpoint"]
                    fourth["source_original_stop_pc"]="0x11de34"
                    uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                    return
                if pc==0x11db88:
                    post426.update({
                        "source_original_endpoint":"postthird_next_matcher_callsite",
                        "source_original_unexpected_next_candidate_w25":
                            uc.reg_read(arm.UC_ARM64_REG_W25),
                        "source_original_matcher_not_entered":True,
                    })
                    for target in (fourth,post416,
                                   fourth["original_native_fourth_postreject"]):
                        target["source_original_endpoint"]=post426[
                            "source_original_endpoint"]
                    fourth["source_original_stop_pc"]="0x11db88"
                    uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                    return
                if pc==0x11e014:
                    post426["source_native_original_exit_pc"]="0x11e014"
            if checkpoint421_postreject and fourth[
                "original_native_fourth_postreject"]["source_second_original_robust_rejected"]:
                post421=fourth["original_native_fourth_postreject"]
                watched421={0x11db8c,0x11db88,0x11dc18,0x11dbb8,
                            0x11dd64,0x11de34,0x11e014}
                if pc in watched421:
                    trace=post421["source_postreject_pcs"]
                    assert len(trace)<96,("native fourth postreject trace cap",len(trace))
                    trace.append({
                        "source_pc":hex(pc),
                        "current_image_w21":uc.reg_read(arm.UC_ARM64_REG_W21),
                        "candidate_w25":uc.reg_read(arm.UC_ARM64_REG_W25),
                        "native_status_w28":uc.reg_read(arm.UC_ARM64_REG_W28),
                        "native_tree_counter_f0":vm.u64(estimator+0xf0),
                    })
                if pc==0x11db8c and not (
                    checkpoint425_third_graph and fourth[
                        "original_native_fourth_third_graph"]["active"]):
                    assert uc.reg_read(arm.UC_ARM64_REG_W25)==1
                    assert uc.reg_read(arm.UC_ARM64_REG_W0)==0,(
                        "original second highlevel must reject 1-to-3")
                    assert graph416["source_original_reciprocal_graph_verified"]
                    for side in ("a","b"):
                        owner=int(graph416["source_original_fourth_link_owner_"+side],16)
                        expected=graph416["source_original_fourth_owner_"+side+
                            "_after_both"]["source_original_8_byte_elements_hex"]
                        begin,end,cap=struct.unpack("<3Q",bytes(
                            uc.mem_read(owner+0x10,24)))
                        assert begin>0 and begin<=end<=cap and (end-begin)%8==0
                        raw=bytes(uc.mem_read(begin,end-begin))
                        actual=[raw[k:k+8].hex() for k in range(0,len(raw),8)]
                        assert actual==expected,(
                            "original rejected 1-to-3 changed reciprocal adjacency",side)
                    post421["source_second_original_highlevel_return_seen"]=True
                    post421["source_first_pair_graph_preserved"]=True
                    post421["source_second_highlevel_return_w0"]=0
                if pc==0x11db88:
                    assert post421["source_second_original_highlevel_return_seen"]
                    idx=uc.reg_read(arm.UC_ARM64_REG_W25)
                    current=uc.reg_read(arm.UC_ARM64_REG_W21)
                    assert current==3 and 0<=idx<3
                    post421.update({
                        "source_original_endpoint":"postreject_next_matcher_callsite",
                        "source_next_matcher_callsite_pc":"0x11db88",
                        "source_next_matcher_callee_pc":"0x120600",
                        "source_next_candidate_w25":idx,
                        "source_current_image_w21":current,
                    })
                    if checkpoint423_third_descriptor:
                        assert idx==2,(
                            "source original fourth next candidate not 2",idx)
                        fourth["original_native_fourth_third_descriptor"][
                            "native_selected_candidate_image"]=idx
                        # Continue real source matcher at original 0x120600.
                    else:
                        fourth["source_original_endpoint"]=post421["source_original_endpoint"]
                        fourth["original_native_fourth_postgraph"][
                            "source_original_endpoint"]=post421["source_original_endpoint"]
                        fourth["source_original_stop_pc"]="0x11db88"
                        uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                        return
                if pc==0x11de34:
                    assert post421["source_second_original_highlevel_return_seen"]
                    post421["source_original_endpoint"]="postreject_constructor_callsite"
                    post421["source_constructor_not_entered"]=True
                    fourth["source_original_endpoint"]="postreject_constructor_callsite"
                    fourth["original_native_fourth_postgraph"][
                        "source_original_endpoint"]="postreject_constructor_callsite"
                    fourth["source_original_stop_pc"]="0x11de34"
                    uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                    return
                if pc==0x11e014:
                    post421["source_native_exit_pc"]="0x11e014"
            if checkpoint416_fourth_postgraph and graph416[
                "source_original_reciprocal_graph_verified"]:
                watched={
                    0x11dbb8,0x11dbc0,0x11dc18,0x11dc6c,0x11dc84,
                    0x11dcb8,0x11dcc4,0x11dcc8,0x11dccc,0x11dcd0,
                    0x11dce4,0x11dcf0,0x11dd00,0x11dd40,0x11dd44,
                    0x11dd48,0x11dd54,0x11dd58,0x11dd5c,0x11dd60,
                    0x11dd64,0x11dd68,0x11dd90,0x11e014,0x11db88,
                    0x11de1c,0x11de34,
                }
                if pc in watched:
                    trace=post416["source_original_postgraph_observed_pcs"]
                    assert len(trace)<192,(
                        "fourth original native postgraph trace bound",len(trace))
                    trace.append({
                        "source_pc":hex(pc),
                        "native_current_image_w21":uc.reg_read(
                            arm.UC_ARM64_REG_W21),
                        "native_candidate_image_w25":uc.reg_read(
                            arm.UC_ARM64_REG_W25),
                        "native_w28_last_match_success":uc.reg_read(
                            arm.UC_ARM64_REG_W28),
                        "source_tree_counter_f0":vm.u64(estimator+0xf0),
                        "source_graph_tree_head_e0":hex(vm.u64(estimator+0xe0)),
                        "source_graph_tree_root_e8":hex(vm.u64(estimator+0xe8)),
                        "source_component_cache_b0_3_u64":list(
                            struct.unpack("<3Q",bytes(
                                uc.mem_read(estimator+0xb0,24)))),
                    })
                if pc==0x11dd64:
                    post416["source_original_postgraph_bitset_guard"]={
                        "pc":"0x11dd64",
                        "native_source_x8":hex(uc.reg_read(arm.UC_ARM64_REG_X8)),
                        "native_source_x9":hex(uc.reg_read(arm.UC_ARM64_REG_X9)),
                        "native_source_candidate_w26":uc.reg_read(
                            arm.UC_ARM64_REG_W26),
                        "source_original_branch_not_host_forced":True,
                    }
                if pc==0x11db88:
                    candidate=uc.reg_read(arm.UC_ARM64_REG_W25)
                    current=uc.reg_read(arm.UC_ARM64_REG_W21)
                    assert current==3 and 0<=candidate<3
                    post416["source_original_next_matcher_boundary"]={
                        "original_native_callsite_pc":"0x11db88",
                        "original_native_matcher_callee_pc":"0x120600",
                        "native_current_image_w21":current,
                        "native_next_candidate_w25":candidate,
                        "source_original_next_matcher_body_executed":False,
                        "source_first_0_to_3_graph_w28":uc.reg_read(
                            arm.UC_ARM64_REG_W28),
                    }
                    if (checkpoint423_third_descriptor and
                        fourth["original_native_fourth_third_descriptor"][
                            "native_selected_candidate_image"]==2):
                        assert candidate==2
                    elif checkpoint418_second_descriptor:
                        # Existing second fourth candidate [1,3] mode.
                        assert candidate==1,(
                            "original source selected unexpected second fourth candidate",candidate)
                        fourth["original_native_fourth_second_descriptor"][
                            "original_source_selected_second_candidate"]=candidate
                    else:
                        post416["source_original_endpoint"]=(
                            "fourth_postgraph_next_matcher_callsite")
                        fourth["source_original_endpoint"]=(
                            "fourth_postgraph_next_matcher_callsite")
                        fourth["source_original_stop_pc"]="0x11db88"
                        uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                        return
                if pc==0x11de34:
                    post416["source_original_constructor_boundary"]={
                        "original_bl_callsite_pc":"0x11de34",
                        "original_callee_pc":"0x316e24",
                        "native_constructor_not_executed":True,
                    }
                    post416["source_original_endpoint"]=(
                        "fourth_postgraph_constructor_callsite")
                    fourth["source_original_endpoint"]=(
                        "fourth_postgraph_constructor_callsite")
                    fourth["source_original_stop_pc"]="0x11de34"
                    uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                    return
                if pc==0x11e014:
                    post416["source_original_native_exit_pc"]="0x11e014"
                    post416["source_original_exit_branch_visited"]=True
                # Do not intercept or re-enter earlier fourth hooks here.

            if pc==0x11d9cc:
                fourth["source_original_fourth_feature_wrapper_returned"]=True
                fourth["source_original_fourth_wrapper_return_w0"]=uc.reg_read(
                    arm.UC_ARM64_REG_W0)
            if pc==0x11db88:
                candidate=uc.reg_read(arm.UC_ARM64_REG_W25)
                current=uc.reg_read(arm.UC_ARM64_REG_W21)
                assert current==3 and 0<=candidate<3,(
                    "fourth original source image/candidate indices",current,candidate)
                fourth["original_native_descriptor_calls"].append({
                    "source_callsite_pc":"0x11db88",
                    "original_highlevel_matcher_pc":"0x120600",
                    "native_candidate_index_w25":candidate,
                    "native_current_image_index_w21":current,
                    "source_64bit_native_args_x0_x7":[hex(uc.reg_read(
                        getattr(arm,f"UC_ARM64_REG_X{i}"))) for i in range(8)],
                    "source_lowlevel_descriptor_rows_not_yet_observed":True,
                })
                assert len(fourth["original_native_descriptor_calls"])<=3
            if pc==0x120600:
                assert uc.reg_read(arm.UC_ARM64_REG_X30)==0x11db8c
                assert fourth["original_native_descriptor_calls"]
                item=fourth["original_native_descriptor_calls"][-1]
                assert not item.get("source_original_highlevel_entry_reached")
                item["source_original_highlevel_entry_reached"]=True
                item["source_original_highlevel_entry_pc"]="0x120600"
                if checkpoint423_third_descriptor and len(
                    fourth["original_native_descriptor_calls"])==3:
                    third=fourth["original_native_fourth_third_descriptor"]
                    assert third["native_selected_candidate_image"]==2
                    assert item["native_candidate_index_w25"]==2
                    third["source_original_third_matcher_entered"]=True
                    third["source_original_third_matcher_entry_pc"]="0x120600"
                    fourth["original_native_fourth_postreject"][
                        "source_following_matcher_entered"]=True
                if checkpoint418_second_descriptor and len(
                    fourth["original_native_descriptor_calls"])==2:
                    post416=fourth["original_native_fourth_postgraph"]
                    desc418=fourth["original_native_fourth_second_descriptor"]
                    assert item["native_candidate_index_w25"]==1
                    assert post416["source_original_next_matcher_boundary"][
                        "native_next_candidate_w25"]==1
                    desc418["original_native_second_descriptor_body_entered"]=True
                    desc418["source_original_second_highlevel_entry_pc"]="0x120600"
                    post416["source_original_next_candidate_matcher_executed"]=True
                    post416["source_original_next_matcher_boundary"][
                        "source_original_next_matcher_body_executed"]=True
            if pc==0x1206e4:
                items=fourth["original_native_descriptor_calls"]
                assert items
                item=items[-1]
                assert item.get("source_original_highlevel_entry_reached")
                assert "native_original_source_match_count" not in item
                sp=uc.reg_read(UC_ARM64_REG_SP)
                b,e,c=struct.unpack("<3Q",bytes(uc.mem_read(sp+0x1d8,24)))
                assert (b==e==c==0) or (
                    b>0 and b<=e<=c and e-b<=65536 and (e-b)%20==0),(
                    "fourth original descriptor-owned match vector",b,e,c)
                raw=bytes(uc.mem_read(b,e-b)) if e>b else b""
                item.update({
                    "native_original_source_match_count":len(raw)//20,
                    "source_original_match_vector_20byte_hex":raw.hex(),
                    "source_native_vector_capacity_bytes":c-b if b else 0,
                    "original_lowlevel_matcher_callee_pc":"0x1263f0",
                    "source_original_lowlevel_matcher_return_pc":"0x1206e4",
                    "native_source_matches_not_test_injected":True,
                    "native_source_matcher_status_w0":uc.reg_read(arm.UC_ARM64_REG_W0),
                })
            if pc in (0x12070c,0x1208a0):
                item=checkpoint409_fourth_probe["original_native_descriptor_calls"][-1]
                matches=item.get("native_original_source_match_count")
                assert matches is not None
                qualified=(pc==0x1208a0)
                assert (matches>=7)==qualified,(
                    "source native fourth >=7 threshold",matches,hex(pc))
                stage={
                    "source_pc":hex(pc),
                    "native_candidate_index_w25":item["native_candidate_index_w25"],
                    "native_current_image_index_w21":3,
                    "original_source_native_match_count":matches,
                    "source_qualified_for_native_robust_estimator":qualified,
                    "native_source_robust_not_started":True,
                }
                fourth["original_native_fourth_matcher_threshold_events"].append(stage)
                if checkpoint418_second_descriptor and len(
                    fourth["original_native_descriptor_calls"])==2:
                    desc418=fourth["original_native_fourth_second_descriptor"]
                    post416=fourth["original_native_fourth_postgraph"]
                    assert desc418["original_native_second_descriptor_body_entered"]
                    assert item["native_candidate_index_w25"]==1
                    assert stage["native_current_image_index_w21"]==3
                    assert not desc418["original_native_second_robust_executed"]
                    desc418.update({
                        "original_native_second_descriptor_threshold_reached":True,
                        "source_original_threshold_pc":hex(pc),
                        "original_native_raw_descriptor_match_count":matches,
                        "original_native_20_byte_source_match_vector_hex":
                            item["source_original_match_vector_20byte_hex"],
                        "original_native_source_qualified_for_robust":qualified,
                        "source_native_original_matcher_status_w0":
                            item["native_source_matcher_status_w0"],
                    })
                    if checkpoint419_second_robust:
                        assert qualified and matches==11, (
                            "original second fourth robust requires source 11-match gate",
                            matches,hex(pc))
                        fourth["source_native_qualified_candidate"]=1
                        second_robust=fourth["original_native_fourth_second_robust"]
                        second_robust["source_native_raw_descriptor_matches"]=matches
                        # Execute native 0x30f860 / 550 trials / refit, but
                        # stop at original 0x120918 before any point writes.
                    else:
                        desc418["source_original_endpoint"]=(
                            "fourth_second_descriptor_native_threshold")
                        post416["source_original_endpoint"]=(
                            "fourth_second_descriptor_native_threshold")
                        fourth["source_original_endpoint"]=(
                            "fourth_second_descriptor_native_threshold")
                        fourth["source_original_stop_pc"]=hex(pc)
                        uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                        return
                if checkpoint423_third_descriptor and len(
                    fourth["original_native_descriptor_calls"])==3:
                    third=fourth["original_native_fourth_third_descriptor"]
                    assert third["source_original_third_matcher_entered"]
                    assert item["native_candidate_index_w25"]==2
                    assert matches>=0
                    third.update({
                        "source_original_third_matcher_threshold_reached":True,
                        "source_original_threshold_pc":hex(pc),
                        "source_original_native_raw_matches":matches,
                        "source_original_native_20byte_match_vector_hex":
                            item["source_original_match_vector_20byte_hex"],
                        "source_original_threshold_qualifies_robust":qualified,
                        "source_original_lowlevel_matcher_status_w0":
                            item["native_source_matcher_status_w0"],
                        "source_original_endpoint":"third_descriptor_native_threshold",
                    })
                    if checkpoint424_third_robust:
                        assert qualified and matches==19,(
                            "source third robust requires native [2,3] 19-match gate",
                            matches,hex(pc))
                        fourth["source_native_qualified_candidate"]=2
                        fourth["original_native_fourth_third_robust"][
                            "source_native_raw_descriptor_matches"]=matches
                        # Continue original native third RANSAC and refit;
                        # stop before highlevel graph row/link decisions.
                    else:
                        fourth["original_native_fourth_postreject"][
                            "source_original_endpoint"]="third_descriptor_native_threshold"
                        fourth["original_native_fourth_postgraph"][
                            "source_original_endpoint"]="third_descriptor_native_threshold"
                        fourth["source_original_endpoint"]="third_descriptor_native_threshold"
                        fourth["source_original_stop_pc"]=hex(pc)
                        uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                        return
                if qualified and not (
                    (checkpoint419_second_robust and len(
                        fourth["original_native_descriptor_calls"])==2)
                    or (checkpoint424_third_robust and len(
                        fourth["original_native_descriptor_calls"])==3)):
                    if checkpoint411_fourth_robust:
                        fourth["source_native_qualified_candidate"]=(
                            item["native_candidate_index_w25"])
                        fourth["original_native_fourth_robust"][
                            "source_native_raw_descriptor_matches"]=matches
                        # Original source continues unchanged through its
                        # ray-preprocessor and full ARM64 robust estimator.
                    else:
                        # Prior 409 stop mode remains identical.
                        fourth["source_original_stop_pc"]=hex(pc)
                        fourth["source_original_endpoint"]="fourth_matcher_qualified_pre_ransac"
                        uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                        return
            if pc==0x11db8c:
                if checkpoint432_status_writes and fourth[
                    "original_native_descriptor_calls"]:
                    candidate=fourth["original_native_descriptor_calls"][-1][
                        "native_candidate_index_w25"]
                    if candidate in (0,2):
                        record=fourth["original_native_fourth_pair_status_provenance"]
                        target=next((x for x in record[
                            "source_original_pair_status_owner_first_seen"]
                            if x["source_original_pair_indices_i32"]==[candidate,3]),None)
                        assert target is not None,(
                            "accepted original matcher had no pair owner",candidate)
                        ptr=int(target["source_original_pair_owner"],16)
                        record["source_original_highlevel_return_status"].append({
                            "source_pc":"0x11db8c",
                            "source_original_pair_indices_i32":[candidate,3],
                            "source_original_highlevel_return_w0":uc.reg_read(
                                arm.UC_ARM64_REG_W0),
                            "source_original_pair_status_at_return_u32":
                                struct.unpack("<I",bytes(uc.mem_read(
                                    ptr+0x40,4)))[0],
                        })
                if fourth["original_native_descriptor_calls"]:
                    fourth["original_native_highlevel_return_observations"].append({
                        "source_original_return_pc":"0x11db8c",
                        "native_return_w0":uc.reg_read(arm.UC_ARM64_REG_W0),
                        "source_original_last_candidate_index_w25":uc.reg_read(
                            arm.UC_ARM64_REG_W25),
                    })
            if pc==0x11de34:
                fourth["source_original_endpoint"]="fourth_native_pair_constructor_callsite"
                fourth["source_original_stop_pc"]="0x11de34"
                fourth["source_original_pair_constructor_would_execute"]=True
                uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                return
            if pc==0x11dd64:
                fourth["source_original_original_bitset_guard"]={
                    "source_pc":"0x11dd64",
                    "native_x8":hex(uc.reg_read(arm.UC_ARM64_REG_X8)),
                    "native_x9":hex(uc.reg_read(arm.UC_ARM64_REG_X9)),
                    "native_source_candidate_w26":uc.reg_read(arm.UC_ARM64_REG_W26),
                }
            if pc==0x11e014:
                fourth["source_original_natural_exit_pc"]="0x11e014"
            def active_fourth_robust():
                # The third [2,3] estimator is selected only after the
                # native second [1,3] rejection and 19-match threshold.
                if checkpoint424_third_robust and fourth[
                    "original_native_fourth_third_descriptor"].get(
                        "source_original_third_matcher_threshold_reached"):
                    assert fourth["original_native_fourth_second_robust"].get(
                        "source_native_robust_return_w0")==0
                    return fourth["original_native_fourth_third_robust"]
                # Earlier first and second native estimators remain isolated.
                if checkpoint419_second_robust and fourth[
                    "original_native_fourth_second_descriptor"].get(
                        "original_native_second_descriptor_threshold_reached"):
                    assert fourth["original_native_fourth_graph"][
                        "source_original_reciprocal_graph_verified"]
                    return fourth["original_native_fourth_second_robust"]
                return fourth["original_native_fourth_robust"]
            if pc==0x30f860:
                assert checkpoint411_fourth_robust,(
                    "fourth original RANSAC entered without explicit opt-in")
                assert fourth.get("source_native_qualified_candidate") is not None
                robust=active_fourth_robust()
                if checkpoint424_third_robust and robust is fourth[
                    "original_native_fourth_third_robust"]:
                    third=fourth["original_native_fourth_third_descriptor"]
                    assert third["source_original_third_matcher_threshold_reached"]
                    assert third["source_original_native_raw_matches"]==19
                    assert fourth["original_native_fourth_second_robust"][
                        "native_original_trial_count"]==5000
                    assert fourth["original_native_fourth_second_robust"][
                        "source_native_robust_return_w0"]==0
                    third["source_original_third_robust_executed"]=True
                if checkpoint419_second_robust and robust is fourth[
                    "original_native_fourth_second_robust"]:
                    desc418=fourth["original_native_fourth_second_descriptor"]
                    assert desc418["original_native_second_descriptor_threshold_reached"]
                    assert desc418["original_native_raw_descriptor_match_count"]==11
                    assert fourth["original_native_fourth_robust"][
                        "native_original_550_trials_verified"]
                    desc418["original_native_second_robust_executed"]=True
                robust["native_original_robust_calls"]+=1
                assert robust["native_original_robust_calls"]==1,(
                    "fourth native robust call count",robust)
                robust["source_original_robust_entry_pc"]="0x30f860"
                robust["source_original_robust_callsite_pc"]="0x120914"
                robust["source_original_robust_config_x2"]=hex(
                    uc.reg_read(arm.UC_ARM64_REG_X2))
                assert uc.reg_read(arm.UC_ARM64_REG_X30)==0x120918
            if pc==0x3fbf30:
                robust=active_fourth_robust()
                assert robust["native_original_robust_calls"]==1
                samples=robust["test_controlled_imported_rand_values"]
                # First fourth pair uses 550 trials. A genuine second
                # pair can enter original hard-case 5000-trial policy.
                hard_second=(checkpoint419_second_robust and robust is fourth[
                    "original_native_fourth_second_robust"])
                hard_third=(checkpoint424_third_robust and robust is fourth[
                    "original_native_fourth_third_robust"])
                maximum=5000 if hard_second or hard_third else 550
                assert len(samples)<2*maximum,(
                    "source-native fourth trial safety cap",maximum,len(samples))
                match_count=robust["source_native_raw_descriptor_matches"]
                assert match_count>=7
                value=(0,min(24,match_count-1))[len(samples)%2]
                samples.append(value)
                robust["test_controlled_sampler_pair_indices"]=[
                    0,min(24,match_count-1)]
                uc.reg_write(arm.UC_ARM64_REG_W0,value)
                uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(arm.UC_ARM64_REG_X30))
                return
            if pc==0x30fde8:
                robust=active_fourth_robust()
                if "native_original_first_sample_indices" not in robust:
                    selected=[uc.reg_read(arm.UC_ARM64_REG_W23),
                              uc.reg_read(arm.UC_ARM64_REG_W8)]
                    assert selected==robust["test_controlled_sampler_pair_indices"],(
                        "fourth source-native first sampled pair",selected,robust)
                    robust["native_original_first_sample_indices"]=selected
                    robust["source_original_native_sampling_gate_pc"]="0x30fde8"
            if pc==0x31082c:
                robust=active_fourth_robust()
                assert robust["native_original_robust_calls"]==1
                robust["native_original_svd_call_count"]+=1
                if robust["native_original_svd_call_count"]==1:
                    robust["source_native_first_svd_covariance_9_u32"]=list(
                        struct.unpack("<9I",bytes(uc.mem_read(
                            uc.reg_read(arm.UC_ARM64_REG_X1),36))))
                if robust.get("source_original_refit_entry_pc"):
                    robust["original_refit_svd_reached"]=True
            if pc==0x3103d8:
                robust=active_fourth_robust()
                n=robust["native_original_trial_count"]
                trial=uc.reg_read(arm.UC_ARM64_REG_W21)
                hard_second=(checkpoint419_second_robust and robust is fourth[
                    "original_native_fourth_second_robust"])
                hard_third=(checkpoint424_third_robust and robust is fourth[
                    "original_native_fourth_third_robust"])
                maximum=5000 if hard_second or hard_third else 550
                assert trial==n and n<maximum,(
                    "fourth source-native trial loop beyond bound",trial,n,maximum)
                if (hard_second or hard_third) and n>=550:
                    robust["source_native_entered_extended_trial_budget"]=True
                robust["native_original_trial_count"]=n+1
                robust["source_native_last_best_support_w28"]=uc.reg_read(
                    arm.UC_ARM64_REG_W28)
            if pc==0x310418:
                robust=active_fourth_robust()
                count=robust["native_original_trial_count"]
                draws=len(robust["test_controlled_imported_rand_values"])
                w21=uc.reg_read(arm.UC_ARM64_REG_W21)
                robust["source_native_postloop_trial_count_w21"]=w21
                robust["source_native_postloop_pc"]="0x310418"
                hard_second=(checkpoint419_second_robust and robust is fourth[
                    "original_native_fourth_second_robust"])
                hard_third=(checkpoint424_third_robust and robust is fourth[
                    "original_native_fourth_third_robust"])
                robust["native_original_550_trials_verified"]=(
                    count==550 and draws==1100 and w21==550)
                robust["native_original_trial_budget_verified"]=(
                    ((count in (550,5000)) if hard_second or hard_third else count==550)
                    and draws==2*count and w21==count)
                assert robust["native_original_trial_budget_verified"],(
                    "fourth source native trial budget proof failed",
                    count,draws,w21,hard_second)
            if pc==0x30f588:
                robust=active_fourth_robust()
                assert robust.get("native_original_trial_budget_verified"),(
                    "source fourth refit before full native RANSAC",robust)
                robust["source_original_refit_entry_pc"]="0x30f588"
                robust["_refit_return_pc"]=uc.reg_read(arm.UC_ARM64_REG_X30)
                robust["_refit_output_ptr"]=uc.reg_read(arm.UC_ARM64_REG_X2)
            robust=active_fourth_robust()
            if pc==robust.get("_refit_return_pc"):
                ptr=robust.pop("_refit_output_ptr")
                robust.pop("_refit_return_pc")
                robust["source_native_refit_return_w0"]=uc.reg_read(
                    arm.UC_ARM64_REG_W0)
                robust["source_native_refit_rotation_9_f32_u32"]=list(
                    struct.unpack("<9I",bytes(uc.mem_read(ptr,36))))
                robust["source_native_refit_executed"]=True
            if pc==0x120918 and checkpoint411_fourth_robust:
                robust=active_fourth_robust()
                assert robust["native_original_trial_budget_verified"]
                robust["source_native_robust_return_pc"]="0x120918"
                robust["source_native_robust_return_w0"]=uc.reg_read(
                    arm.UC_ARM64_REG_W0)
                robust["source_native_refit_executed"]=bool(
                    robust.get("source_native_refit_executed"))
                if checkpoint424_third_robust and robust is fourth[
                    "original_native_fourth_third_robust"]:
                    third=fourth["original_native_fourth_third_descriptor"]
                    assert third["source_original_third_robust_executed"]
                    assert robust["native_original_trial_budget_verified"]
                    third.update({
                        "source_original_third_robust_return_pc":"0x120918",
                        "source_original_third_robust_return_w0":robust[
                            "source_native_robust_return_w0"],
                        "source_original_third_refit_executed":robust[
                            "source_native_refit_executed"],
                        "source_original_endpoint":"third_native_robust_return",
                    })
                    fourth["original_native_fourth_postreject"][
                        "source_original_endpoint"]="third_native_robust_return"
                    fourth["original_native_fourth_postgraph"][
                        "source_original_endpoint"]="third_native_robust_return"
                    fourth["source_original_endpoint"]="third_native_robust_return"
                    if checkpoint425_third_graph:
                        assert robust["source_native_robust_return_w0"]==1
                        assert robust["native_original_trial_count"]==550
                        assert robust["native_original_svd_call_count"]>=551
                        assert robust["source_native_refit_executed"]
                        fourth["original_native_fourth_third_graph"][
                            "active"]=True
                        # Leave original native PC/W0 untouched. Continue
                        # source C++ point rows and reciprocal graph appends.
                    else:
                        fourth["source_original_stop_pc"]="0x120918"
                        uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                    return
                if checkpoint419_second_robust and robust is fourth[
                    "original_native_fourth_second_robust"]:
                    desc418=fourth["original_native_fourth_second_descriptor"]
                    assert desc418["original_native_second_robust_executed"]
                    desc418["source_original_second_robust_return_pc"]="0x120918"
                    desc418["source_original_second_robust_return_w0"]=robust[
                        "source_native_robust_return_w0"]
                    desc418["source_original_second_refit_executed"]=robust[
                        "source_native_refit_executed"]
                    desc418["source_original_endpoint"]="fourth_second_native_robust_return"
                    fourth["original_native_fourth_postgraph"][
                        "source_original_endpoint"]="fourth_second_native_robust_return"
                    fourth["source_original_endpoint"]="fourth_second_native_robust_return"
                    if checkpoint421_postreject:
                        assert robust["source_native_robust_return_w0"]==0
                        assert robust["native_original_trial_count"]==5000
                        assert not robust["source_native_refit_executed"]
                        fourth["original_native_fourth_postreject"][
                            "source_second_original_robust_rejected"]=True
                        # Resume the real highlevel and graph selection.
                        # Return from observer only: leave native PC, W0
                        # and all source graph memory untouched. Do NOT
                        # apply the earlier successful-first-pair guard.
                        return
                    else:
                        fourth["source_original_stop_pc"]="0x120918"
                        uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                        return
                if checkpoint414_fourth_graph:
                    assert robust["source_native_robust_return_w0"]==1,(
                        "fourth original robust did not accept pair; cannot append graph",
                        robust["source_native_robust_return_w0"])
                    fourth["original_native_fourth_graph"][
                        "source_original_robust_accepted_before_native_point_writer"]=True
                    # Continue ORIGINAL 0x122384 point-row writes and
                    # original 0x122dbc reciprocal C++ graph link calls.
                else:
                    fourth["source_original_stop_pc"]="0x120918"
                    fourth["source_original_endpoint"]="fourth_original_robust_return"
                    uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                return
            if checkpoint425_third_graph and fourth[
                "original_native_fourth_third_graph"]["active"]:
                graph3=fourth["original_native_fourth_third_graph"]
                def third_owner_edges(owner):
                    assert owner and owner%8==0
                    begin,end,cap=struct.unpack("<3Q",bytes(
                        uc.mem_read(owner+0x10,24)))
                    assert ((begin==end==cap==0) or
                        (begin>0 and begin<=end<=cap and
                         (end-begin)%8==0 and (cap-begin)%8==0 and
                         end-begin<=4096)),(
                        "third native source adjacency vector",hex(owner),
                        begin,end,cap)
                    raw=bytes(uc.mem_read(begin,end-begin)) if end>begin else b""
                    return {
                        "source_original_owner_ptr":hex(owner),
                        "source_original_8_byte_elements_hex":[
                            raw[k:k+8].hex() for k in range(0,len(raw),8)],
                        "source_original_begin_end_cap_u64":
                            list(map(hex,(begin,end,cap))),
                    }
                if pc==0x122384:
                    calls=graph3["source_native_third_point_rows_28_hex"]
                    assert len(calls)<35,("native third fourth point-row cap",len(calls))
                    if checkpoint432_status_writes and not calls:
                        observe_initial_original_pair_status(uc,
                            uc.reg_read(arm.UC_ARM64_REG_X0),[2,3])
                    owner=uc.reg_read(arm.UC_ARM64_REG_X0)
                    ptr=uc.reg_read(arm.UC_ARM64_REG_X1)
                    assert owner and ptr
                    raw=bytes(uc.mem_read(ptr,28))
                    indices=list(struct.unpack_from("<2i",raw,16))
                    assert indices==[2,3],(
                        "original native third pair point-row image indexes",indices)
                    calls.append(raw.hex())
                    graph3["source_original_third_point_writer_receiver"]=hex(owner)
                    graph3["source_original_third_point_indices_i32"]=indices
                if pc==0x120ee0 and graph3["source_native_third_point_rows_28_hex"]:
                    calls=graph3["source_native_third_point_rows_28_hex"]
                    owner=int(graph3[
                        "source_original_third_point_writer_receiver"],16)
                    begin,end,cap=struct.unpack("<3Q",bytes(
                        uc.mem_read(owner+0x50,24)))
                    assert begin>0 and end-begin==28*len(calls) and end<=cap
                    retained_native_rows=bytes(uc.mem_read(begin,end-begin))
                    assert retained_native_rows==b"".join(bytes.fromhex(c) for c in calls)
                    graph3["source_original_third_point_vector_progression"].append({
                        "source_original_row_count":len(calls),
                        "source_original_capacity_28byte_rows":(cap-begin)//28,
                        "source_native_owned_row_content_verified":True,
                    })
                if pc==0x11db8c:
                    calls=graph3["source_native_third_point_rows_28_hex"]
                    assert calls,("third source highlevel returned without native rows")
                    owner=int(graph3["source_original_third_point_writer_receiver"],16)
                    pair=bytes(uc.mem_read(owner,128))
                    indices=list(struct.unpack_from("<2i",pair,0x44))
                    assert indices==[2,3]
                    assert uc.reg_read(arm.UC_ARM64_REG_W0)==1
                    begin,end,cap=struct.unpack_from("<3Q",pair,0x50)
                    assert begin and end>begin and end<=cap
                    rows=bytes(uc.mem_read(begin,end-begin))
                    assert rows==b"".join(bytes.fromhex(v) for v in calls)
                    graph3.update({
                        "source_original_third_highlevel_return_pc":"0x11db8c",
                        "source_original_third_highlevel_return_w0":1,
                        "source_original_third_pair_owner":hex(owner),
                        "source_original_third_pair_indices_i32":indices,
                        "source_original_third_pair_status_u32":
                            struct.unpack_from("<I",pair,0x40)[0],
                        "source_original_third_128byte_pair_hex":pair.hex(),
                        "source_original_third_point_vector_28_hex":rows.hex(),
                        "source_original_third_point_row_count":len(calls),
                    })
                if pc==0x11dba4:
                    assert graph3.get("source_original_third_highlevel_return_w0")==1
                    left=uc.reg_read(arm.UC_ARM64_REG_X0)
                    right=uc.reg_read(arm.UC_ARM64_REG_X1)
                    assert left and right and left!=right
                    graph3.update({
                        "source_original_third_first_link_callsite_pc":"0x11dba4",
                        "source_original_third_link_owner_a":hex(left),
                        "source_original_third_link_owner_b":hex(right),
                        "source_original_third_owner_a_before":third_owner_edges(left),
                        "source_original_third_owner_b_before":third_owner_edges(right),
                    })
                if pc==0x11dbb0:
                    left=int(graph3["source_original_third_link_owner_a"],16)
                    right=int(graph3["source_original_third_link_owner_b"],16)
                    assert uc.reg_read(arm.UC_ARM64_REG_X0)==right
                    assert uc.reg_read(arm.UC_ARM64_REG_X1)==left
                    before_a=graph3["source_original_third_owner_a_before"][
                        "source_original_8_byte_elements_hex"]
                    before_b=graph3["source_original_third_owner_b_before"][
                        "source_original_8_byte_elements_hex"]
                    after_a=third_owner_edges(left)
                    after_b=third_owner_edges(right)
                    assert after_a["source_original_8_byte_elements_hex"][:-1]==before_a
                    assert len(after_a["source_original_8_byte_elements_hex"])==len(before_a)+1
                    assert after_b["source_original_8_byte_elements_hex"]==before_b
                    graph3["source_original_third_owner_a_after_first"]=after_a
                    graph3["source_original_third_owner_b_after_first"]=after_b
                    graph3["source_original_third_first_directed_link"]=True
                if pc==0x11dbb8:
                    assert graph3["source_original_third_first_directed_link"]
                    left=int(graph3["source_original_third_link_owner_a"],16)
                    right=int(graph3["source_original_third_link_owner_b"],16)
                    after_a=third_owner_edges(left)
                    after_b=third_owner_edges(right)
                    a1=graph3["source_original_third_owner_a_after_first"][
                        "source_original_8_byte_elements_hex"]
                    b1=graph3["source_original_third_owner_b_after_first"][
                        "source_original_8_byte_elements_hex"]
                    assert after_a["source_original_8_byte_elements_hex"]==a1
                    assert after_b["source_original_8_byte_elements_hex"][:-1]==b1
                    assert len(after_b["source_original_8_byte_elements_hex"])==len(b1)+1
                    assert uc.reg_read(arm.UC_ARM64_REG_W28)==1
                    graph3.update({
                        "source_original_third_owner_a_after_both":after_a,
                        "source_original_third_owner_b_after_both":after_b,
                        "source_original_third_second_directed_link":True,
                        "source_original_third_reciprocal_graph_verified":True,
                        "source_original_third_graph_boundary_pc":"0x11dbb8",
                        "source_original_third_addimage_success_w28":1,
                    })
                    fourth["original_native_fourth_third_descriptor"][
                        "source_original_third_graph_appended"]=True
                    for target in (
                        fourth["original_native_fourth_postreject"],
                        fourth["original_native_fourth_postgraph"]):
                        target["source_original_endpoint"]=(
                            "third_original_reciprocal_graph_boundary")
                    fourth["source_original_endpoint"]=(
                        "third_original_reciprocal_graph_boundary")
                    fourth["source_original_stop_pc"]="0x11dbb8"
                    if checkpoint426_postgraph:
                        post426=fourth["original_native_fourth_postthird_graph"]
                        assert graph3["source_original_third_reciprocal_graph_verified"]
                        post426["source_original_entered_postgraph"]=True
                        graph3["active"]=False
                        # Allow the original ARM64 instruction stream to
                        # continue after 0x11dbb8 with graph data untouched.
                    else:
                        uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                        return
            if checkpoint414_fourth_graph and not (
                checkpoint425_third_graph and (
                    fourth["original_native_fourth_third_graph"]["active"]
                    or fourth["original_native_fourth_third_graph"][
                        "source_original_third_reciprocal_graph_verified"])):
                graph=fourth["original_native_fourth_graph"]
                def owner_edges(owner):
                    assert owner and owner%8==0
                    begin,end,cap=struct.unpack("<3Q",
                        bytes(uc.mem_read(owner+0x10,24)))
                    assert ((begin==end==cap==0) or
                        (begin>0 and begin<=end<=cap and
                         (end-begin)%8==0 and (cap-begin)%8==0 and
                         end-begin<=4096)), (
                         "fourth original adjacency vector",
                         hex(owner),begin,end,cap)
                    raw=bytes(uc.mem_read(begin,end-begin)) if end>begin else b""
                    return {
                        "native_owner_ptr":hex(owner),
                        "source_native_element_count":len(raw)//8,
                        "source_original_8_byte_elements_hex":[
                            raw[j:j+8].hex() for j in range(0,len(raw),8)],
                        "source_original_begin_end_capacity_u64":
                            list(map(hex,(begin,end,cap))),
                    }
                if pc==0x122384:
                    calls=graph["source_original_point_rows_28_hex"]
                    assert len(calls)<35,("fourth original point-row bound",len(calls))
                    if checkpoint432_status_writes and not calls:
                        observe_initial_original_pair_status(uc,
                            uc.reg_read(arm.UC_ARM64_REG_X0),[0,3])
                    ptr=uc.reg_read(arm.UC_ARM64_REG_X1)
                    owner=uc.reg_read(arm.UC_ARM64_REG_X0)
                    assert ptr and owner
                    raw=bytes(uc.mem_read(ptr,28))
                    indices=list(struct.unpack_from("<2i",raw,16))
                    assert indices==[0,3],(
                        "fourth original point-row image pair",indices,len(calls))
                    calls.append(raw.hex())
                    graph["source_original_point_writer_receiver"]=hex(owner)
                    graph["source_original_last_point_indices_i32"]=indices
                if pc==0x120ee0 and graph["source_original_point_rows_28_hex"]:
                    calls=graph["source_original_point_rows_28_hex"]
                    owner=int(graph["source_original_point_writer_receiver"],16)
                    begin,end,cap=struct.unpack("<3Q",bytes(
                        uc.mem_read(owner+0x50,24)))
                    assert begin and end-begin==28*len(calls) and end<=cap
                    actual=bytes(uc.mem_read(begin,end-begin))
                    assert actual==b"".join(bytes.fromhex(v) for v in calls),(
                        "source original fourth row owner vector data",len(calls))
                    graph["source_original_point_owner_progression"].append({
                        "native_source_row_count":len(calls),
                        "source_original_point_vector_retained":True,
                        "source_original_capacity_28byte_rows":(cap-begin)//28,
                    })
                if pc==0x11db8c and not (
                    checkpoint421_postreject and fourth[
                        "original_native_fourth_postreject"][
                            "source_second_original_highlevel_return_seen"]):
                    assert graph["source_original_point_rows_28_hex"],(
                        "native fourth highlevel returned without owned point rows")
                    owner=int(graph["source_original_point_writer_receiver"],16)
                    pair=bytes(uc.mem_read(owner,128))
                    indices=list(struct.unpack_from("<2i",pair,0x44))
                    assert indices==[0,3]
                    assert uc.reg_read(arm.UC_ARM64_REG_W0)==1
                    begin,end,cap=struct.unpack_from("<3Q",pair,0x50)
                    rows=bytes(uc.mem_read(begin,end-begin))
                    calls=graph["source_original_point_rows_28_hex"]
                    assert rows==b"".join(bytes.fromhex(v) for v in calls)
                    assert end<=cap and len(rows)>0
                    graph.update({
                        "original_native_fourth_highlevel_return_pc":"0x11db8c",
                        "original_native_fourth_highlevel_return_w0":1,
                        "original_native_fourth_pair_owner":hex(owner),
                        "original_native_fourth_pair_indices_i32":indices,
                        "original_native_fourth_pair_status_u32":
                            struct.unpack_from("<I",pair,0x40)[0],
                        "original_native_fourth_128byte_pair_hex":pair.hex(),
                        "source_native_fourth_point_vector_28_hex":rows.hex(),
                        "source_native_fourth_point_row_count":len(calls),
                        "source_native_fourth_point_writer_called":
                            len(calls)>0,
                    })
                if pc==0x11dba4:
                    assert graph.get("original_native_fourth_highlevel_return_w0")==1
                    left=uc.reg_read(arm.UC_ARM64_REG_X0)
                    right=uc.reg_read(arm.UC_ARM64_REG_X1)
                    assert left and right and left!=right
                    graph.update({
                        "source_original_fourth_first_link_callsite_pc":"0x11dba4",
                        "source_original_fourth_link_owner_a":hex(left),
                        "source_original_fourth_link_owner_b":hex(right),
                        "source_original_fourth_owner_a_before":owner_edges(left),
                        "source_original_fourth_owner_b_before":owner_edges(right),
                    })
                if pc==0x11dbb0:
                    left=int(graph["source_original_fourth_link_owner_a"],16)
                    right=int(graph["source_original_fourth_link_owner_b"],16)
                    assert uc.reg_read(arm.UC_ARM64_REG_X0)==right
                    assert uc.reg_read(arm.UC_ARM64_REG_X1)==left
                    a0=graph["source_original_fourth_owner_a_before"][
                        "source_original_8_byte_elements_hex"]
                    b0=graph["source_original_fourth_owner_b_before"][
                        "source_original_8_byte_elements_hex"]
                    a1=owner_edges(left)
                    b1=owner_edges(right)
                    assert a1["source_original_8_byte_elements_hex"][:-1]==a0
                    assert len(a1["source_original_8_byte_elements_hex"])==len(a0)+1
                    assert b1["source_original_8_byte_elements_hex"]==b0
                    graph["source_original_fourth_owner_a_after_first"]=a1
                    graph["source_original_fourth_owner_b_after_first"]=b1
                    graph["source_original_first_directed_link_executed"]=True
                if pc==0x11dbb8:
                    assert graph["source_original_first_directed_link_executed"]
                    left=int(graph["source_original_fourth_link_owner_a"],16)
                    right=int(graph["source_original_fourth_link_owner_b"],16)
                    a1=graph["source_original_fourth_owner_a_after_first"][
                        "source_original_8_byte_elements_hex"]
                    b1=graph["source_original_fourth_owner_b_after_first"][
                        "source_original_8_byte_elements_hex"]
                    a2=owner_edges(left)
                    b2=owner_edges(right)
                    assert a2["source_original_8_byte_elements_hex"]==a1
                    assert b2["source_original_8_byte_elements_hex"][:-1]==b1
                    assert len(b2["source_original_8_byte_elements_hex"])==len(b1)+1
                    assert uc.reg_read(arm.UC_ARM64_REG_W28)==1
                    graph.update({
                        "source_original_fourth_owner_a_after_both":a2,
                        "source_original_fourth_owner_b_after_both":b2,
                        "source_original_second_directed_link_executed":True,
                        "source_original_reciprocal_graph_verified":True,
                        "original_native_fourth_graph_boundary_pc":"0x11dbb8",
                        "original_native_fourth_addimage_success_w28":1,
                    })
                    fourth["source_original_graph_pair_created_for_fourth"]=True
                    fourth["original_native_fourth_robust"][
                        "original_native_graph_adjacency_not_run"]=False
                    if checkpoint416_fourth_postgraph:
                        post416=fourth["original_native_fourth_postgraph"]
                        post416["source_original_postgraph_active"]=True
                        post416["source_original_postgraph_start_pc"]="0x11dbb8"
                        post416["source_original_postgraph_observed_pcs"].append({
                            "source_pc":"0x11dbb8",
                            "native_current_image_w21":uc.reg_read(arm.UC_ARM64_REG_W21),
                            "native_candidate_image_w25":uc.reg_read(arm.UC_ARM64_REG_W25),
                            "native_w28_last_match_success":uc.reg_read(arm.UC_ARM64_REG_W28),
                            "source_tree_counter_f0":vm.u64(estimator+0xf0),
                            "source_graph_tree_head_e0":hex(vm.u64(estimator+0xe0)),
                            "source_graph_tree_root_e8":hex(vm.u64(estimator+0xe8)),
                            "source_component_cache_b0_3_u64":list(struct.unpack(
                                "<3Q",bytes(uc.mem_read(estimator+0xb0,24)))),
                        })
                        post416["source_original_first_0_to_3_reciprocal_graph_verified"]=True
                        # Execute original source graph-tree and branch.
                    else:
                        fourth["source_original_endpoint"]=(
                            "fourth_original_first_reciprocal_graph_boundary")
                        fourth["source_original_stop_pc"]="0x11dbb8"
                        uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                    return
            return
        # Checkpoint403 uses the SAME original native third-image execution
        # after BOTH original second 1-to-2 adjacency appends. Original
        # second and first pair receipts are never re-used as tree evidence.
        if (third_probe["active"] and extend_second_postlink and
            checkpoint403_second_postlink["source_original_second_postlink_active"]):
            from unicorn import arm64_const as arm
            post2=checkpoint403_second_postlink
            g1=checkpoint393_third_source_graph
            g2=checkpoint401_second_source_graph
            assert g1["original_source_graph_link_delta_verified"]
            assert g2["source_second_reciprocal_delta_verified"]
            watched={
                0x11dbb8,0x11dbc0,0x11dc18,0x11dc6c,0x11dc84,
                0x11dcb8,0x11dcc4,0x11dcc8,0x11dccc,0x11dcd0,
                0x11dce4,0x11dcf0,0x11dd00,0x11dd40,0x11dd58,
                0x11dd60,0x11dd64,0x11dd68,0x11dd90,0x11e014,
                0x11db88,0x11de34,
            }
            if pc in watched:
                trace=post2["native_source_postlink_trace"]
                assert len(trace)<192,("second source postlink trace bound",
                    len(trace),hex(pc))
                row={
                    "source_pc":hex(pc),
                    "source_current_image_index_w21":uc.reg_read(arm.UC_ARM64_REG_W21),
                    "source_candidate_image_index_w25":uc.reg_read(arm.UC_ARM64_REG_W25),
                    "source_last_match_success_w28":uc.reg_read(arm.UC_ARM64_REG_W28),
                    "source_native_tree_head_e0":hex(vm.u64(estimator+0xe0)),
                    "source_native_tree_root_e8":hex(vm.u64(estimator+0xe8)),
                    "source_native_tree_counter_f0":vm.u64(estimator+0xf0),
                    "source_native_component_cache_b0_3_u64":list(struct.unpack(
                        "<3Q",bytes(uc.mem_read(estimator+0xb0,24)))),
                }
                trace.append(row)
                if pc==0x11dc84:
                    head=vm.u64(estimator+0xe0)
                    post2["source_original_second_tree_head_deref"]={
                        "source_pc":hex(pc),
                        "native_source_tree_head_nonzero":bool(head),
                        "source_native_tree_head_matches_root":head==vm.u64(estimator+0xe8),
                        "source_native_tree_head_first_8_hex":
                            bytes(uc.mem_read(head,8)).hex() if head else None,
                    }
                if pc==0x11dccc:
                    post2["source_original_second_tree_candidate_stage_reached"]=True
                if pc==0x11e014:
                    post2["source_original_native_exit_branch_pc"]="0x11e014"
                    post2["source_original_exit_branch_visited_unmodified"]=True
                if pc==0x11dd64:
                    post2["source_original_second_postlink_guard_reached"]=True
                    post2["source_original_postlink_guard_x8"]=hex(
                        uc.reg_read(arm.UC_ARM64_REG_X8))
                    post2["source_original_postlink_guard_x9"]=hex(
                        uc.reg_read(arm.UC_ARM64_REG_X9))
                if pc==0x11db88:
                    post2["source_original_endpoint"]="unexpected_third_matcher_callsite"
                    post2["source_native_unexpected_matcher_index_w25"]=uc.reg_read(
                        arm.UC_ARM64_REG_W25)
                    checkpoint395_third_postlink["original_source_endpoint"]=(
                        "second_postlink_unexpected_matcher_callsite")
                    uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                    return
                if pc==0x11de34:
                    sp=uc.reg_read(UC_ARM64_REG_SP)
                    pose_a=list(struct.unpack("<9I",bytes(
                        uc.mem_read(sp+0x1a0,36))))
                    pose_b=list(struct.unpack("<9I",bytes(
                        uc.mem_read(sp+0x170,36))))
                    post2["source_original_pair_constructor_call"]={
                        "source_callsite_pc":"0x11de34",
                        "source_constructor_callee_pc":"0x316e24",
                        "original_native_pose_a_9_f32_u32":pose_a,
                        "original_native_pose_b_9_f32_u32":pose_b,
                        "source_native_sp":hex(sp),
                        "original_native_return_address_expected":"0x11de20",
                        "source_original_pair_constructor_executed":False,
                        "source_native_pose_arrays_from_original_stack":True,
                    }
                    post2["source_original_endpoint"]="pair_constructor_callsite"
                    checkpoint395_third_postlink["original_source_endpoint"]=(
                        "second_postlink_pair_constructor_callsite")
                    uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                    return
            # Return to original ARM64 unmodified. A natural AddImage
            # return is separately detected after Unicorn stops.
        # Checkpoint399: the second 1->2 highlevel matcher and its
        # robust estimator run on the SAME original VM after the verified
        # first 0->2 graph links. Keep second sampling/refit observations
        # strictly separate from checkpoint388's first-candidate counters.
        if third_probe["active"] and extend_second_robust:
            post=checkpoint395_third_postlink
            second=checkpoint399_second_robust
            if (extend_second_graph and second.get("graph_pending")):
                graph=checkpoint401_second_source_graph
                import unicorn.arm64_const as arm

                def source_graph_owner(owner):
                    assert owner>0
                    begin,end,cap=struct.unpack("<3Q",bytes(uc.mem_read(owner+0x10,24)))
                    assert ((begin==end==cap==0) or
                            (begin>0 and begin<=end<=cap and
                             (end-begin)%8==0 and (cap-begin)%8==0 and
                             end-begin<=4096)),("second source adjacency vector",
                             hex(owner),begin,end,cap)
                    raw=bytes(uc.mem_read(begin,end-begin)) if end>begin else b""
                    return {"native_owner_ptr":hex(owner),
                        "source_native_element_count":len(raw)//8,
                        "source_native_elements_8_hex":[raw[i:i+8].hex()
                            for i in range(0,len(raw),8)],
                        "source_native_begin_end_capacity_u64":list(map(hex,(begin,end,cap))),
                        "native_original_8_byte_vector_not_host_created":True}

                if pc==0x122384:
                    calls=graph["native_source_point_row_calls"]
                    assert len(calls)<100,("second native highlevel point-row bound",len(calls))
                    owner=uc.reg_read(arm.UC_ARM64_REG_X0)
                    ptr=uc.reg_read(arm.UC_ARM64_REG_X1)
                    assert owner and ptr
                    raw=bytes(uc.mem_read(ptr,28))
                    calls.append({
                        "original_writer_pc":"0x122384",
                        "original_source_return_pc":hex(uc.reg_read(arm.UC_ARM64_REG_X30)),
                        "original_source_owner":hex(owner),
                        "native_point_28_bytes_hex":raw.hex(),
                        "source_native_xy_4_f32_u32":list(struct.unpack_from("<4I",raw,0)),
                        "source_native_image_index_pair_i32":list(struct.unpack_from("<2i",raw,16)),
                        "source_native_weight_f32_u32":struct.unpack_from("<I",raw,24)[0],
                        "native_original_writer_body_will_execute":True,
                    })
                    return

                if pc==0x120ee0 and graph["native_source_point_row_calls"]:
                    calls=graph["native_source_point_row_calls"]
                    owner=int(calls[-1]["original_source_owner"],16)
                    begin,end,cap=struct.unpack("<3Q",bytes(uc.mem_read(owner+0x50,24)))
                    assert begin>0 and begin<=end<=cap and end-begin==28*len(calls), (
                        "second original native owned points",len(calls),begin,end,cap)
                    expected=b"".join(bytes.fromhex(
                        x["native_point_28_bytes_hex"]) for x in calls)
                    assert bytes(uc.mem_read(begin,end-begin))==expected
                    graph["native_source_point_vector_growth"].append({
                        "native_source_row_count":len(calls),
                        "native_source_capacity_rows":(cap-begin)//28,
                        "original_native_owned_28byte_rows_verified":True,
                    })
                    return

                if pc==0x11db8c:
                    assert second["source_native_robust_return_w0"]==1
                    calls=graph["native_source_point_row_calls"]
                    assert 0<len(calls)<=100,("second native point rows missing",len(calls))
                    owners={r["original_source_owner"] for r in calls}
                    assert len(owners)==1,("second native point ownership mismatch",owners)
                    owner=int(calls[-1]["original_source_owner"],16)
                    pair_bytes=bytes(uc.mem_read(owner,128))
                    begin,end,cap=struct.unpack_from("<3Q",pair_bytes,0x50)
                    assert begin>0 and begin<=end<=cap and end-begin==28*len(calls)
                    rows=bytes(uc.mem_read(begin,end-begin))
                    assert rows==b"".join(bytes.fromhex(
                        x["native_point_28_bytes_hex"]) for x in calls)
                    pair_indices=list(struct.unpack_from("<2i",pair_bytes,0x44))
                    assert pair_indices==[1,2],("second source pair metadata",pair_indices)
                    success=uc.reg_read(arm.UC_ARM64_REG_W0)
                    assert success==1,("second original highlevel return",success)
                    graph.update({
                        "native_original_second_highlevel_return_pc":"0x11db8c",
                        "native_original_second_highlevel_return_w0":success,
                        "second_native_highlevel_return_reached":True,
                        "native_original_pair_status_u32":struct.unpack_from("<I",pair_bytes,0x40)[0],
                        "native_second_pair_image_indices_i32":pair_indices,
                        "native_second_point_row_count":len(calls),
                        "native_original_point_rows_28_hex":rows.hex(),
                        "native_original_pair_128_byte_hex":pair_bytes.hex(),
                        "native_original_point_rows_unchanged_from_writer":True,
                    })
                    return

                if pc==0x11dba4:
                    assert graph["second_native_highlevel_return_reached"]
                    a=uc.reg_read(arm.UC_ARM64_REG_X0)
                    b=uc.reg_read(arm.UC_ARM64_REG_X1)
                    assert a and b and a!=b
                    graph.update({
                        "original_source_second_first_link_callsite":"0x11dba4",
                        "original_source_second_owner_a_before":source_graph_owner(a),
                        "original_source_second_owner_b_before":source_graph_owner(b),
                        "source_second_owner_a_ptr":hex(a),
                        "source_second_owner_b_ptr":hex(b),
                        "source_native_original_second_first_call_returned":False,
                    })
                    return

                if pc==0x11dbb0:
                    assert "source_second_owner_a_ptr" in graph
                    a=int(graph["source_second_owner_a_ptr"],16)
                    b=int(graph["source_second_owner_b_ptr"],16)
                    assert uc.reg_read(arm.UC_ARM64_REG_X0)==b
                    assert uc.reg_read(arm.UC_ARM64_REG_X1)==a
                    mid_a=source_graph_owner(a)
                    mid_b=source_graph_owner(b)
                    before_a=graph["original_source_second_owner_a_before"][
                        "source_native_elements_8_hex"]
                    before_b=graph["original_source_second_owner_b_before"][
                        "source_native_elements_8_hex"]
                    assert mid_a["source_native_elements_8_hex"][:-1]==before_a
                    assert len(mid_a["source_native_elements_8_hex"])==len(before_a)+1
                    assert mid_b["source_native_elements_8_hex"]==before_b
                    graph["original_source_second_owner_a_after_first"]=mid_a
                    graph["original_source_second_owner_b_after_first"]=mid_b
                    graph["original_second_first_link_executed"]=True
                    graph["source_original_first_directed_link_return_pc"]="0x11dbb0"
                    return

                if pc==0x11dbb8:
                    assert graph["original_second_first_link_executed"]
                    a=int(graph["source_second_owner_a_ptr"],16)
                    b=int(graph["source_second_owner_b_ptr"],16)
                    after_a=source_graph_owner(a)
                    after_b=source_graph_owner(b)
                    mid_a=graph["original_source_second_owner_a_after_first"][
                        "source_native_elements_8_hex"]
                    mid_b=graph["original_source_second_owner_b_after_first"][
                        "source_native_elements_8_hex"]
                    assert after_a["source_native_elements_8_hex"]==mid_a
                    assert after_b["source_native_elements_8_hex"][:-1]==mid_b
                    assert len(after_b["source_native_elements_8_hex"])==len(mid_b)+1
                    assert uc.reg_read(arm.UC_ARM64_REG_W28)==1, (
                        "second source original AddImage success flag",
                        uc.reg_read(arm.UC_ARM64_REG_W28))
                    graph["original_source_second_owner_a_after_both"]=after_a
                    graph["original_source_second_owner_b_after_both"]=after_b
                    graph["source_original_second_owner_a_new_element_8_hex"]=mid_a[-1]
                    graph["source_original_second_owner_b_new_element_8_hex"]=(
                        after_b["source_native_elements_8_hex"][-1])
                    graph["source_original_second_second_call_return_pc"]="0x11dbb8"
                    graph["original_second_second_link_executed"]=True
                    graph["source_second_reciprocal_delta_verified"]=True
                    graph["native_original_second_addimage_w28"]=1
                    graph["second_original_graph_link_end_boundary"]="0x11dbb8"
                    post["original_source_endpoint"]="second_matcher_reciprocal_links"
                    if extend_second_postlink:
                        post2=checkpoint403_second_postlink
                        first_a=g1a=int(checkpoint393_third_source_graph[
                            "source_owner_a_ptr"],16)
                        first_b=g1b=int(checkpoint393_third_source_graph[
                            "source_owner_b_ptr"],16)
                        second_a=a
                        second_b=b
                        distinct=len({first_a,first_b,second_a,second_b})
                        post2.update({
                            "source_original_second_postlink_active":True,
                            "source_original_post_second_graph_entry_pc":"0x11dbb8",
                            "source_native_first_0_2_owner_a":hex(first_a),
                            "source_native_first_0_2_owner_b":hex(first_b),
                            "source_native_second_1_2_owner_a":hex(second_a),
                            "source_native_second_1_2_owner_b":hex(second_b),
                            "source_native_unique_owner_count":distinct,
                            "source_original_second_graph_owner_indices_pair":[1,2],
                            "source_original_first_graph_owner_indices_pair":[0,2],
                            "source_native_all_three_graph_pair_links_executed":
                                (checkpoint393_third_source_graph[
                                    "original_source_graph_link_delta_verified"]
                                 and graph["source_second_reciprocal_delta_verified"]),
                        })
                        # Do not infer which native pointer denotes a specific
                        # image from addresses alone: document equality classes.
                        post2["source_native_owner_pairwise_equality"]={
                            "first_a_equals_second_a":first_a==second_a,
                            "first_a_equals_second_b":first_a==second_b,
                            "first_b_equals_second_a":first_b==second_a,
                            "first_b_equals_second_b":first_b==second_b,
                        }
                        # Continue original AddImage into the second
                        # candidate tree / relative-pose constructor gate.
                    else:
                        uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                    return
            if (pc==0x1208a0 and
                post["original_source_endpoint"]=="second_matcher_robust_pending"):
                raw=post["source_original_second_matcher_descriptor"]
                assert raw["source_native_raw_match_count"]>=7
                second["native_source_threshold_pc"]="0x1208a0"
                second["native_match_count"]=raw["source_native_raw_match_count"]
                second["native_minimum_raw_match_count"]=7
                second["source_threshold_passed"]=True
                return
            if (pc==0x120914 and
                post["original_source_endpoint"]=="second_matcher_robust_pending"):
                sp=uc.reg_read(UC_ARM64_REG_SP)
                vectors=[]
                for offset in (0x1c0,0x1a8):
                    b,e,c=struct.unpack("<3Q",bytes(uc.mem_read(sp+offset,24)))
                    assert b and b<=e<=c and (e-b)%12==0 and e-b<=131072, (
                        "source second robust input ray vector",hex(sp+offset),b,e,c)
                    vectors.append({
                        "source_native_ray_count":(e-b)//12,
                        "source_native_ray_bytes_hex":bytes(uc.mem_read(b,e-b)).hex(),
                        "source_native_capacity_bytes":c-b,
                    })
                assert all(x["source_native_ray_count"]==second["native_match_count"]
                    for x in vectors),("second matcher original ray count mismatch",
                    [x["source_native_ray_count"] for x in vectors],
                    second["native_match_count"])
                second["source_original_ray_preparation_pc"]="0x120914"
                second["original_preprocessor_pc"]="0x127bac"
                second["original_source_ray_vectors"]=vectors
                return
            if (pc==0x30f860 and
                post["original_source_endpoint"]=="second_matcher_robust_pending"):
                import unicorn.arm64_const as arm
                assert second["source_original_ray_preparation_pc"]=="0x120914"
                assert uc.reg_read(arm.UC_ARM64_REG_X30)==0x120918
                second["active"]=True
                second["original_native_robust_entry_pc"]="0x30f860"
                second["original_native_robust_caller_pc"]="0x120914"
                second["source_native_robust_w3"]=uc.reg_read(arm.UC_ARM64_REG_W3)
                second["source_native_robust_config_x2"]=hex(uc.reg_read(arm.UC_ARM64_REG_X2))
                return
            if second["active"] and pc==0x3fbf30:
                import unicorn.arm64_const as arm
                samples=second["source_native_rand_draws"]
                assert len(samples)<1100,("second original RANSAC sampler overflow",len(samples))
                max_index=(min(24,second["native_match_count"]-1)
                    if checkpoint407_alternate_mode else 24)
                assert second["native_match_count"]>=7
                value=(0,max_index)[len(samples)%2]
                samples.append(value)
                second["test_controlled_sampler_pair_indices"]=[0,max_index]
                # This is a test-controlled imported Bionic rand() ABI,
                # not a substitute for native 0x30f860 sampler or solver.
                uc.reg_write(arm.UC_ARM64_REG_W0,value)
                uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(arm.UC_ARM64_REG_X30))
                return
            if second["active"] and pc==0x30fde8:
                import unicorn.arm64_const as arm
                if "native_original_first_pair_indices" not in second:
                    pair=[uc.reg_read(arm.UC_ARM64_REG_W23),
                          uc.reg_read(arm.UC_ARM64_REG_W8)]
                    expected=second.get("test_controlled_sampler_pair_indices",[0,24])
                    assert pair==expected,("second original source sampler",pair,expected,
                        second.get("native_match_count"))
                    second["native_original_first_pair_indices"]=pair
                    second["source_first_pair_gate_pc"]="0x30fde8"
                return
            if second["active"] and pc==0x31082c:
                import unicorn.arm64_const as arm
                second["source_native_svd_call_count"]+=1
                if second["source_native_svd_call_count"]==1:
                    second["source_native_first_svd_covariance_9_u32"]=list(
                        struct.unpack("<9I",bytes(uc.mem_read(
                            uc.reg_read(arm.UC_ARM64_REG_X1),36))))
                if second.get("original_native_refit_entry_pc"):
                    second["native_refit_svd_reached"]=True
                return
            if second["active"] and pc==0x3103d8:
                import unicorn.arm64_const as arm
                trial=uc.reg_read(arm.UC_ARM64_REG_W21)
                assert trial==second["source_native_ransac_trial_count"], (
                    "second source RANSAC trial index",trial,
                    second["source_native_ransac_trial_count"])
                second["source_native_ransac_trial_count"]+=1
                second["native_best_support_w28"]=uc.reg_read(arm.UC_ARM64_REG_W28)
                return
            if second["active"] and pc==0x310418:
                import unicorn.arm64_const as arm
                second["source_original_postloop_pc"]="0x310418"
                second["source_native_completed_trial_count_w21"]=uc.reg_read(
                    arm.UC_ARM64_REG_W21)
                second["source_native_full_550_trials_executed"]=(
                    second["source_native_ransac_trial_count"]==550
                    and len(second["source_native_rand_draws"])==1100
                    and second["source_native_completed_trial_count_w21"]==550)
                assert second["source_native_full_550_trials_executed"], (
                    "second source native robust RANSAC not complete",second)
                return
            if second["active"] and pc==0x30f588:
                import unicorn.arm64_const as arm
                assert second.get("source_native_full_550_trials_executed"), (
                    "original refit before successful full RANSAC",second)
                second["original_native_refit_entry_pc"]="0x30f588"
                second["_native_refit_return_pc"]=uc.reg_read(arm.UC_ARM64_REG_X30)
                second["_native_refit_output_ptr"]=uc.reg_read(arm.UC_ARM64_REG_X2)
                return
            if (second["active"] and second.get("_native_refit_return_pc") is not None
                and pc==second["_native_refit_return_pc"]):
                import unicorn.arm64_const as arm
                ptr=second.pop("_native_refit_output_ptr")
                second.pop("_native_refit_return_pc")
                second["source_native_refit_return_w0"]=uc.reg_read(arm.UC_ARM64_REG_W0)
                second["source_native_refit_rotation_9_f32_u32"]=list(
                    struct.unpack("<9I",bytes(uc.mem_read(ptr,36))))
                second["source_native_refit_executed"]=True
                return
            if second["active"] and pc==0x120918:
                import unicorn.arm64_const as arm
                assert second["source_native_full_550_trials_executed"]
                second["source_native_robust_return_pc"]="0x120918"
                second["source_native_robust_return_w0"]=uc.reg_read(arm.UC_ARM64_REG_W0)
                second["source_native_refit_executed"]=bool(
                    second.get("source_native_refit_executed"))
                second["active"]=False
                if extend_second_graph:
                    assert second["source_native_robust_return_w0"]==1, (
                        "second native estimator refused pair; no graph allowed",
                        second["source_native_robust_return_w0"])
                    second["source_original_stop_before_second_point_rows"]=False
                    second["graph_pending"]=True
                    post["original_source_endpoint"]="second_matcher_rows_pending"
                    # Execute original highlevel point writer and BOTH original
                    # AddImage adjacency appends in the same VM.
                else:
                    second["source_original_stop_before_second_point_rows"]=True
                    post["original_source_endpoint"]="second_matcher_robust_return"
                    uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                return
        # The second image already exhausted its test-only 1,100 RNG
        # draws. A DIFFERENT explicit two-draw stream is declared for
        # third-frame native robust-estimator sampler prelude. The
        # original ARM64 sampling, duplicate gate and branch run.
        if third_probe["active"] and pc==0x3fbf30:
            import unicorn.arm64_const as arm
            samples=checkpoint383_third_original_sampler.setdefault(
                "original_test_rand_draws",[])
            assert len(samples)<1100,("third native sampler over 550 pairs",len(samples))
            native_count=third_probe.get(
                "original_third_descriptor_matcher_result",{}).get(
                    "native_original_raw_row_count")
            assert native_count is not None and native_count>=7, (
                "third original descriptor count unavailable for native RANSAC",native_count)
            max_index=(min(24,native_count-1)
                if checkpoint407_alternate_mode else 24)
            value=(0,max_index)[len(samples)%2]
            samples.append(value)
            checkpoint383_third_original_sampler[
                "source_test_controlled_first_sample_pair"]=[0,max_index]
            checkpoint383_third_original_sampler[
                "source_native_descriptor_match_count"]=native_count
            uc.reg_write(arm.UC_ARM64_REG_W0,value)
            uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(arm.UC_ARM64_REG_X30))
            return
        if third_probe["active"] and pc==0x30fde8:
            import unicorn.arm64_const as arm
            samples=checkpoint383_third_original_sampler.get(
                "original_test_rand_draws",[])
            assert len(samples)<=1100 and len(samples)%2==0
            selected=[uc.reg_read(arm.UC_ARM64_REG_W23),
                      uc.reg_read(arm.UC_ARM64_REG_W8)]
            expected=checkpoint383_third_original_sampler.get(
                "source_test_controlled_first_sample_pair",[0,24])
            assert selected==expected, (
                "native first estimator sampled invalid pair",
                selected,expected,
                checkpoint383_third_original_sampler.get(
                    "source_native_descriptor_match_count"))
            checkpoint388_third_native_full["original_native_sampler_pairs"]=len(samples)//2
            if len(samples)==2:
                checkpoint383_third_original_sampler.update({
                "native_sampler_pair_selected_at_pc":hex(pc),
                "original_estimator_entry_pc":"0x30f860",
                "original_first_sampler_pc":"0x30fd54",
                "original_selected_index_a":uc.reg_read(arm.UC_ARM64_REG_W23),
                "original_selected_index_b":uc.reg_read(arm.UC_ARM64_REG_W8),
                "original_native_sampled_two_indices":True,
                "original_native_ransac_first_trial_svd_executed":False,
                "original_native_ransac_full_loop_executed":False,
                "original_android_bionic_rand_used":False,
                "original_third_matcher_preprocessed_ray_vectors_test_injected":False,
            })
                third_probe["checkpoint383_original_first_native_sampler"]=dict(
                    checkpoint383_third_original_sampler)
            return
        if third_probe["active"] and pc==0x31082c:
            import unicorn.arm64_const as arm
            if checkpoint388_third_native_full.get("source_native_refit_entry"):
                x0=uc.reg_read(arm.UC_ARM64_REG_X0)
                x1=uc.reg_read(arm.UC_ARM64_REG_X1)
                lr=uc.reg_read(arm.UC_ARM64_REG_X30)
                assert "native_refit_svd" not in checkpoint388_third_native_full
                checkpoint388_third_native_full["native_refit_svd"]={
                    "original_svd_pc":hex(pc),"original_return_pc":hex(lr),
                    "source_owner_x0":hex(x0),
                    "original_refit_covariance_9_u32":list(struct.unpack(
                        "<9I",bytes(uc.mem_read(x1,36)))),
                    "native_svd_executed":False,
                }
                checkpoint388_third_native_full["_refit_svd_return"]=lr
                return
            if checkpoint385_third_original_svd.get(
                "native_svd_original_binary_executed"):
                # Other 549 source-original candidate SVDs run untouched.
                return
            assert checkpoint383_third_original_sampler.get(
                "original_test_rand_draws")==checkpoint383_third_original_sampler.get(
                    "source_test_controlled_first_sample_pair",[0,24])
            assert "_native_svd_return_pc" not in checkpoint385_third_original_svd
            ptrs={f"x{i}":uc.reg_read(getattr(arm,f"UC_ARM64_REG_X{i}"))
                  for i in range(3)}
            lr=uc.reg_read(arm.UC_ARM64_REG_X30)
            assert ptrs["x0"] and ptrs["x1"] and lr not in (
                0,pc,vm.ns["RET"])
            checkpoint385_third_original_svd.update({
                "original_native_first_candidate_svd_entry_pc":hex(pc),
                "original_native_first_candidate_svd_return_pc":hex(lr),
                "native_sampled_pair_indices":[
                    checkpoint383_third_original_sampler["original_selected_index_a"],
                    checkpoint383_third_original_sampler["original_selected_index_b"],
                ],
                "original_native_svd_arguments":ptrs,
                "native_svd_x1_covariance_input_36_bytes_hex":
                    bytes(uc.mem_read(ptrs["x1"],36)).hex(),
                "original_svd_output_88_bytes_before_hex":
                    bytes(uc.mem_read(ptrs["x0"],88)).hex(),
                "native_svd_original_binary_executed":False,
                "original_third_full_ransac_550_trials_executed":False,
            })
            checkpoint385_third_original_svd["_native_svd_return_pc"]=lr
            return
        if (third_probe["active"] and
            pc==checkpoint388_third_native_full.get("_refit_svd_return")):
            refit=checkpoint388_third_native_full["native_refit_svd"]
            raw=bytes(uc.mem_read(int(refit["source_owner_x0"],16),88))
            refit.update({
                "native_svd_executed":True,
                "source_return_pc":hex(pc),
                "source_svd_status_u32":struct.unpack_from("<I",raw,84)[0],
                "source_native_svd_output_88_hex":raw.hex(),
            })
            checkpoint388_third_native_full.pop("_refit_svd_return")
            return
        if (third_probe["active"] and
            pc==checkpoint385_third_original_svd.get("_native_svd_return_pc")):
            import unicorn.arm64_const as arm
            assert checkpoint385_third_original_svd.get(
                "native_svd_original_binary_executed")==False
            ptr=int(checkpoint385_third_original_svd[
                "original_native_svd_arguments"]["x0"])
            raw=bytes(uc.mem_read(ptr,88))
            output_word_bits=list(struct.unpack("<21I",raw[:84]))
            status=struct.unpack_from("<I",raw,84)[0]
            checkpoint385_third_original_svd.update({
                "original_native_first_candidate_svd_return_pc_actual":hex(pc),
                "native_svd_original_binary_executed":True,
                "original_svd_result_status_u32":status,
                "original_svd_factors_21_u32":output_word_bits,
                "native_svd_output_88_bytes_hex":raw.hex(),
                "source_original_first_candidate_svd_only":True,
                "native_ransac_candidate_scoring_executed":False,
            })
            checkpoint385_third_original_svd.pop("_native_svd_return_pc")
            checkpoint383_third_original_sampler[
                "original_native_ransac_first_trial_svd_executed"]=True
            checkpoint383_third_original_sampler[
                "original_native_ransac_full_loop_executed"]=False
            third_probe["checkpoint385_source_original_first_candidate_svd"]=(
                dict(checkpoint385_third_original_svd))
            third_probe["checkpoint383_original_first_native_sampler"]=dict(
                checkpoint383_third_original_sampler)
            # Continue source determinant gate, scoring, all 550 trials,
            # original refit and native estimator return.
            return
        if third_probe["active"] and pc==0x3100c4:
            import unicorn.arm64_const as arm
            if "first_candidate_rotation_9_u32" not in checkpoint388_third_native_full:
                regorder=(1,2,16,7,4,3,5,6,0)
                checkpoint388_third_native_full["first_candidate_rotation_9_u32"]=[
                    uc.reg_read(getattr(arm,f"UC_ARM64_REG_Q{i}")) & 0xffffffff
                    for i in regorder]
                checkpoint388_third_native_full["first_candidate_pc"]=hex(pc)
            return
        if third_probe["active"] and pc==0x3101c4:
            from unicorn.arm64_const import UC_ARM64_REG_W8
            checkpoint388_third_native_full.setdefault("first_sample_gate",{
                "original_source_pc":hex(pc),
                "first_native_reduced_w8":uc.reg_read(UC_ARM64_REG_W8),
                "source_both_sampled_pairs_pass":(uc.reg_read(UC_ARM64_REG_W8)&1)==0,
            })
            return
        if third_probe["active"] and pc==0x31039c:
            import unicorn.arm64_const as arm
            checkpoint388_third_native_full.setdefault("first_support_score",{
                "original_source_pc":hex(pc),
                "native_support_w20":uc.reg_read(arm.UC_ARM64_REG_W20),
                "native_previous_best_w28":uc.reg_read(arm.UC_ARM64_REG_W28),
                "source_original_support_score_executed":True,
            })
            checkpoint385_third_original_svd[
                "native_ransac_candidate_scoring_executed"]=True
            return
        if third_probe["active"] and pc==0x3103d8:
            import unicorn.arm64_const as arm
            idx=uc.reg_read(arm.UC_ARM64_REG_W21)
            trials=checkpoint388_third_native_full["source_third_trials"]
            assert idx==len(trials),("source third trial index mismatch",idx,len(trials))
            trials.append({
                "source_trial_index":idx,
                "native_best_support_w28":uc.reg_read(arm.UC_ARM64_REG_W28),
                "native_rand_calls":len(
                    checkpoint383_third_original_sampler["original_test_rand_draws"]),
            })
            return
        if third_probe["active"] and pc==0x310418:
            import unicorn.arm64_const as arm
            n=len(checkpoint388_third_native_full["source_third_trials"])
            draws=len(checkpoint383_third_original_sampler["original_test_rand_draws"])
            w21=uc.reg_read(arm.UC_ARM64_REG_W21)
            checkpoint388_third_native_full.update({
                "native_postloop_pc":hex(pc),
                "native_completed_trial_count_w21":w21,
                "native_source_trial_trace_count":n,
                "native_rand_calls":draws,
                "native_best_support_w28":uc.reg_read(arm.UC_ARM64_REG_W28),
                "native_third_550_trials_finished":n==550 and draws==1100 and w21==550,
            })
            assert checkpoint388_third_native_full["native_third_550_trials_finished"]
            checkpoint383_third_original_sampler[
                "original_native_ransac_full_loop_executed"]=True
            checkpoint385_third_original_svd[
                "original_third_full_ransac_550_trials_executed"]=True
            return
        if third_probe["active"] and pc==0x30f588:
            import unicorn.arm64_const as arm
            assert checkpoint388_third_native_full["native_third_550_trials_finished"]
            checkpoint388_third_native_full["source_native_refit_entry"]={
                "pc":hex(pc),
                "native_result_x2":hex(uc.reg_read(arm.UC_ARM64_REG_X2)),
                "source_return_pc":hex(uc.reg_read(arm.UC_ARM64_REG_X30)),
            }
            # Unicorn PCs are integers; source report PCs are hex strings.
            # The earlier instrumentation accidentally compared unlike
            # types here and missed a REAL original full-refit return,
            # even though source 0x31082c SVD and robust W0=1 executed.
            checkpoint388_third_native_full["_native_refit_return_pc"]=(
                uc.reg_read(arm.UC_ARM64_REG_X30))
            return
        if (third_probe["active"] and
            pc==checkpoint388_third_native_full.get(
                "_native_refit_return_pc")):
            import unicorn.arm64_const as arm
            ptr=int(checkpoint388_third_native_full[
                "source_native_refit_entry"]["native_result_x2"],16)
            checkpoint388_third_native_full["source_native_refit_result"]={
                "native_return_pc":hex(pc),
                "native_return_w0":uc.reg_read(arm.UC_ARM64_REG_W0),
                "rotation_9_f32_u32":list(struct.unpack("<9I",
                    bytes(uc.mem_read(ptr,36)))),
            }
            checkpoint388_third_native_full["native_third_refit_executed"]=True
            checkpoint388_third_native_full.pop("_native_refit_return_pc")
            return
        if third_probe["active"] and pc==0x120918:
            import unicorn.arm64_const as arm
            checkpoint388_third_native_full["native_original_robust_return"]={
                "original_return_pc":hex(pc),
                "native_return_w0":uc.reg_read(arm.UC_ARM64_REG_W0),
                "original_third_completed_all_trials":
                    checkpoint388_third_native_full["native_third_550_trials_finished"],
                "source_native_refit_executed":
                    checkpoint388_third_native_full["native_third_refit_executed"],
            }
            assert uc.reg_read(arm.UC_ARM64_REG_W0)==1
            checkpoint391_third_matcher_owned[
                "original_third_robust_return_pc"]="0x120918"
            # Unlike checkpoint388, execute original highlevel return path
            # and its own 0x122384 per-match append, not host rows.
            return
        if third_probe["active"] and pc==0x122384:
            import unicorn.arm64_const as arm
            calls=checkpoint391_third_matcher_owned["native_third_source_point_rows"]
            assert len(calls)<100,("third native row writer unbounded",len(calls))
            owner=uc.reg_read(arm.UC_ARM64_REG_X0)
            row=uc.reg_read(arm.UC_ARM64_REG_X1)
            raw=bytes(uc.mem_read(row,28))
            call={
                "source_original_writer_pc":hex(pc),
                "original_native_return_pc":hex(uc.reg_read(arm.UC_ARM64_REG_X30)),
                "original_receiver_ptr":hex(owner),
                "original_28_source_bytes_hex":raw.hex(),
                "original_point_xy_4_f32_u32":list(struct.unpack_from("<4I",raw,0)),
                "original_point_image_indices_i32":list(struct.unpack_from("<2i",raw,16)),
                "original_weight_f32_u32":struct.unpack_from("<I",raw,24)[0],
                "source_row_created_by_native_highlevel_matcher":True,
            }
            calls.append(call)
            return
        if (third_probe["active"] and pc==0x120ee0
            and checkpoint391_third_matcher_owned["native_third_source_point_rows"]):
            calls=checkpoint391_third_matcher_owned["native_third_source_point_rows"]
            owner=int(calls[-1]["original_receiver_ptr"],16)
            begin,end,capacity=struct.unpack("<3Q",
                bytes(uc.mem_read(owner+0x50,24)))
            expected=b"".join(bytes.fromhex(r["original_28_source_bytes_hex"])
                              for r in calls)
            assert begin and end-begin==28*len(calls) and capacity>=end
            actual=bytes(uc.mem_read(begin,end-begin))
            assert actual==expected,("third native point-vector content differs",len(calls))
            checkpoint391_third_matcher_owned[
                "native_third_source_vector_growth"].append({
                    "source_original_return_pc":hex(pc),
                    "native_source_row_count":len(calls),
                    "native_source_capacity_rows":(capacity-begin)//28,
                    "original_native_owned_content_equals_input_28bytes":True,
                })
            return
        if third_probe["active"] and pc==0x11db8c:
            import unicorn.arm64_const as arm
            assert checkpoint388_third_native_full[
                "native_original_robust_return"]["native_return_w0"]==1
            calls=checkpoint391_third_matcher_owned["native_third_source_point_rows"]
            owner=int(calls[-1]["original_receiver_ptr"],16) if calls else 0
            pair_bytes=bytes(uc.mem_read(owner,128)) if owner else b""
            status=struct.unpack_from("<I",pair_bytes,0x40)[0] if owner else None
            indices=list(struct.unpack_from("<ii",pair_bytes,0x44)) if owner else []
            begin,end,capacity=struct.unpack("<3Q",pair_bytes[0x50:0x68]) if owner else (0,0,0)
            rows=bytes(uc.mem_read(begin,end-begin)) if end>begin else b""
            checkpoint391_third_matcher_owned.update({
                "native_third_highlevel_matcher_return_reached":True,
                "source_original_highlevel_return_pc":hex(pc),
                "source_original_highlevel_success_w0":uc.reg_read(arm.UC_ARM64_REG_W0),
                "source_original_point_writer_pc":"0x122384",
                "source_native_row_count":len(calls),
                "native_vector_owned_row_count":len(rows)//28,
                "native_pair_full_u32_status":status,
                "native_pair_first_second_i32":indices,
                "native_all_native_owned_28_byte_rows_hex":rows.hex(),
                "native_original_pair_128_byte_numeric_bytes_hex":pair_bytes.hex(),
                "original_vector_source_memory_not_host_injected":True,
                "source_pre_graph_boundary_addimage":"0x11db8c",
                "source_stopped_before_addimage_link_calls":False,
                "source_native_robust_success_before_row_owner":True,
            })
            third_probe["checkpoint391_original_matcher_owned_point_rows"]=(
                dict(checkpoint391_third_matcher_owned))
            # Continue original AddImage TBZ and both native reciprocal
            # 0x122dbc calls; do not substitute synthetic graph links.
            return
        if third_probe["active"] and pc==0x11dba4:
            import unicorn.arm64_const as arm
            assert checkpoint391_third_matcher_owned[
                "source_original_highlevel_success_w0"]==1
            src=uc.reg_read(arm.UC_ARM64_REG_X0)
            dst=uc.reg_read(arm.UC_ARM64_REG_X1)
            assert src and dst and src!=dst
            def original_vector(owner):
                begin,end,cap=struct.unpack("<3Q",
                    bytes(uc.mem_read(owner+0x10,24)))
                assert ((begin==end==cap==0) or
                        (begin>0 and begin<=end<=cap and
                         (end-begin)%8==0 and (cap-begin)%8==0 and
                         end-begin<=4096)),(
                    "original third graph-owner 8-byte vector",hex(owner),begin,end,cap)
                raw=bytes(uc.mem_read(begin,end-begin)) if end>begin else b""
                return {
                    "native_owner_ptr":hex(owner),
                    "native_cxx_vector_offsets":"+0x10/+0x18/+0x20",
                    "native_begin_end_capacity_u64":[hex(begin),hex(end),hex(cap)],
                    "source_native_element_count":len(raw)//8,
                    "source_native_elements_8_hex":[
                        raw[i:i+8].hex() for i in range(0,len(raw),8)],
                    "source_native_memory_read_unmodified":True,
                }
            checkpoint393_third_source_graph.update({
                "native_source_first_directed_callsite":"0x11dba4",
                "native_original_link_callee":"0x122dbc",
                "source_owner_a_ptr":hex(src),
                "source_owner_b_ptr":hex(dst),
                "original_source_owner_a_before":original_vector(src),
                "original_source_owner_b_before":original_vector(dst),
                "native_original_first_call_executed":False,
            })
            return
        if third_probe["active"] and pc==0x11dbb0:
            import unicorn.arm64_const as arm
            g=checkpoint393_third_source_graph
            a=int(g["source_owner_a_ptr"],16)
            b=int(g["source_owner_b_ptr"],16)
            assert uc.reg_read(arm.UC_ARM64_REG_X0)==b
            assert uc.reg_read(arm.UC_ARM64_REG_X1)==a
            # Source first native call has returned; inspect it before
            # executing reversed second native directed link.
            def read_link(owner):
                h=struct.unpack("<3Q",bytes(uc.mem_read(owner+0x10,24)))
                begin,end,cap=h
                assert begin and begin<=end<=cap and (end-begin)%8==0
                raw=bytes(uc.mem_read(begin,end-begin))
                return {
                    "native_owner_ptr":hex(owner),
                    "source_native_element_count":len(raw)//8,
                    "source_native_elements_8_hex":[
                        raw[i:i+8].hex() for i in range(0,len(raw),8)],
                    "native_begin_end_capacity_u64":list(map(hex,h)),
                }
            g["source_owner_a_after_first"]=read_link(a)
            g["source_owner_b_after_first"]=read_link(b)
            g["original_native_first_call_return_pc"]=hex(pc)
            g["original_native_first_call_return_w0"]=uc.reg_read(arm.UC_ARM64_REG_W0)
            g["original_third_native_first_link_executed"]=True
            return
        if third_probe["active"] and pc==0x11dbb8:
            import unicorn.arm64_const as arm
            g=checkpoint393_third_source_graph
            a=int(g["source_owner_a_ptr"],16)
            b=int(g["source_owner_b_ptr"],16)
            def read_link(owner):
                h=struct.unpack("<3Q",bytes(uc.mem_read(owner+0x10,24)))
                begin,end,cap=h
                assert begin and begin<=end<=cap and (end-begin)%8==0
                raw=bytes(uc.mem_read(begin,end-begin))
                return {
                    "native_owner_ptr":hex(owner),
                    "source_native_element_count":len(raw)//8,
                    "source_native_elements_8_hex":[
                        raw[i:i+8].hex() for i in range(0,len(raw),8)],
                    "native_begin_end_capacity_u64":list(map(hex,h)),
                }
            g["source_owner_a_after_both"]=read_link(a)
            g["source_owner_b_after_both"]=read_link(b)
            g["original_native_second_call_return_pc"]=hex(pc)
            g["original_native_pair_success_w28"]=uc.reg_read(arm.UC_ARM64_REG_W28)
            g["original_third_native_second_link_executed"]=True
            g["source_original_pair_ptr"] = checkpoint391_third_matcher_owned[
                "native_third_source_point_rows"][-1]["original_receiver_ptr"]
            before_a=g["original_source_owner_a_before"]["source_native_elements_8_hex"]
            before_b=g["original_source_owner_b_before"]["source_native_elements_8_hex"]
            mid_a=g["source_owner_a_after_first"]["source_native_elements_8_hex"]
            mid_b=g["source_owner_b_after_first"]["source_native_elements_8_hex"]
            after_a=g["source_owner_a_after_both"]["source_native_elements_8_hex"]
            after_b=g["source_owner_b_after_both"]["source_native_elements_8_hex"]
            # Original directed call 1 must add one element only to the
            # first owner. Original directed call 2 reverses the owners.
            # Capture concrete bytes, never claim what they mean.
            assert len(mid_a)==len(before_a)+1 and mid_a[:-1]==before_a
            assert mid_b==before_b
            assert after_a==mid_a
            assert len(after_b)==len(before_b)+1 and after_b[:-1]==before_b
            assert uc.reg_read(arm.UC_ARM64_REG_W28)==1
            g["native_source_a_appended_element_8_hex"]=after_a[-1]
            g["native_source_b_appended_element_8_hex"]=after_b[-1]
            g["original_source_graph_link_delta_verified"]=True
            g["source_original_postlink_entry_pc"]="0x11dbb8"
            g["source_stopped_before_graph_tree_and_next_matcher"]=False
            checkpoint395_third_postlink["original_native_both_reciprocal_links_earlier"]=True
            checkpoint395_third_postlink["original_native_postlink_entry_pc"]="0x11dbb8"
            checkpoint395_third_postlink["native_original_neighbor_owner_degrees_after_links"]=[
                len(after_a),len(after_b)]
            third_probe["checkpoint393_source_original_graph_links"]=dict(g)
            # Continue source AddImage. The next entry is original
            # postlink candidate/tree selection, no host intervention.
            return
        if (third_probe["active"] and
            checkpoint395_third_postlink["original_native_both_reciprocal_links_earlier"] and
            (pc==0x11db88 or 0x11dba8<=pc<=0x11e040)):
            import unicorn.arm64_const as arm
            post=checkpoint395_third_postlink
            selected={
                0x11dbb8,0x11dbc0,0x11dc18,0x11dc6c,0x11dc84,
                0x11dcb8,0x11dcc4,0x11dcc8,0x11dccc,0x11dcd0,
                0x11dce4,0x11dcf0,0x11dd00,0x11dd40,0x11dd58,
                0x11dd60,0x11dd64,0x11dd68,0x11dd90,0x11e014,
                0x11db88,0x11de34,
            }
            if pc in selected:
                trace=post["native_original_postlink_instruction_trace"]
                assert len(trace)<192,("source third AddImage postlink trace bound",len(trace),hex(pc))
                row={
                    "source_pc":hex(pc),
                    "source_current_image_index_w21":uc.reg_read(arm.UC_ARM64_REG_W21),
                    "source_candidate_image_index_w25":uc.reg_read(arm.UC_ARM64_REG_W25),
                    "original_pair_success_flag_w28":uc.reg_read(arm.UC_ARM64_REG_W28),
                    "native_estimator_tree_head_e0":hex(vm.u64(estimator+0xe0)),
                    "native_estimator_tree_root_e8":hex(vm.u64(estimator+0xe8)),
                    "native_estimator_tree_counter_f0":vm.u64(estimator+0xf0),
                    "native_component_cache_b0_words":list(
                        struct.unpack("<3Q",bytes(uc.mem_read(estimator+0xb0,24)))),
                }
                trace.append(row)
                post["original_native_postlink_branch_reached"]=True
                if pc==0x11dc84:
                    head=vm.u64(estimator+0xe0)
                    post["original_dynamic_tree_head_dereference"]={
                        **row,
                        "source_tree_head_nonzero":bool(head),
                        "native_tree_head_e0_equals_root_e8":
                            head==vm.u64(estimator+0xe8),
                        "source_tree_head_first_8_bytes_hex":
                            bytes(uc.mem_read(head,8)).hex() if head else None,
                        "source_original_tree_body_will_execute":True,
                    }
                if pc==0x11dccc:
                    post["original_source_candidate_tree_stage_reached"]=True
                if pc==0x11dd64:
                    post["original_source_candidate_postlink_guard_reached"]=True
                    post["original_source_postlink_guard_x8"]=hex(
                        uc.reg_read(arm.UC_ARM64_REG_X8))
                    post["original_source_postlink_guard_x9"]=hex(
                        uc.reg_read(arm.UC_ARM64_REG_X9))
                if pc==0x11db88:
                    # A SECOND source highlevel call has been selected.
                    # Record the original candidate and argument ABI,
                    # stop before running original 0x120600 with another
                    # synthetic test RNG stream or allocating new records.
                    args={f"x{i}":hex(uc.reg_read(
                        getattr(arm,f"UC_ARM64_REG_X{i}"))) for i in range(8)}
                    post["source_original_next_highlevel_matcher_call"]={
                        **row,
                        "source_callsite_pc":"0x11db88",
                        "source_callee_pc":"0x120600",
                        "original_x0_through_x7":args,
                        "source_next_matcher_body_executed":False,
                    }
                    if extend_second_matcher:
                        assert row["source_current_image_index_w21"]==2
                        assert row["source_candidate_image_index_w25"]==1
                        post["original_source_endpoint"]="second_matcher_descriptor_pending"
                        # The real BL at 0x11db88 is allowed to execute.
                    else:
                        post["original_source_endpoint"]="next_matcher_callsite"
                        third_probe["checkpoint395_original_native_postlink"]=dict(post)
                        uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                    return
                if pc==0x11de34:
                    stack=uc.reg_read(UC_ARM64_REG_SP)
                    post["source_original_native_pair_constructor_call"]={
                        **row,
                        "source_callsite_pc":"0x11de34",
                        "source_constructor_target_pc":"0x316e24",
                        "native_original_first_pose_9_f32_bits":list(struct.unpack(
                            "<9I",bytes(uc.mem_read(stack+0x1a0,36)))),
                        "native_original_second_pose_9_f32_bits":list(struct.unpack(
                            "<9I",bytes(uc.mem_read(stack+0x170,36)))),
                        "source_original_pair_constructor_body_executed":False,
                    }
                    post["original_source_endpoint"]="pair_constructor_callsite"
                    third_probe["checkpoint395_original_native_postlink"]=dict(post)
                    uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                    return
            return
        if (second_addimage["active"] and not third_probe["active"]
            and second_addimage.get("reached_second_wrapper_return")):
            if pc==0x122384 and len(original_second_point_row_calls)<48:
                import unicorn.arm64_const as arm
                source_x0=uc.reg_read(arm.UC_ARM64_REG_X0)
                source_x1=uc.reg_read(arm.UC_ARM64_REG_X1)
                saved_lr=uc.reg_read(arm.UC_ARM64_REG_X30)
                try: row=bytes(uc.mem_read(source_x1,28)).hex()
                except Exception:row=None
                original_second_point_row_calls.append({
                    "caller_lr_pc":hex(saved_lr),"original_source_writer":"0x122384",
                    "original_receiver_ptr":hex(source_x0),
                    "original_input_row_ptr":hex(source_x1),
                    "source_row_bytes_hex":row,
                    "original_native_executed":True,
                })
            elif pc==0x120ee0 and original_second_point_row_calls:
                # Source ORIGINAL point-row helper just returned, before
                # later normal native C++ matcher cleanup/moves. This
                # vector is the true matcher output, not test-injected.
                rec=original_second_point_row_calls[-1]
                receiver=int(rec["original_receiver_ptr"],16)
                b,e,c=struct.unpack("<3Q",bytes(uc.mem_read(receiver+0x50,24)))
                n=len(original_second_point_row_calls)
                assert b and e-b==28*n and c>=e,(
                    "original point writer failed to increase original row vector",b,e,c,n)
                raw=bytes(uc.mem_read(b,28*n))
                expected=b"".join(bytes.fromhex(x["source_row_bytes_hex"])
                    for x in original_second_point_row_calls)
                assert raw==expected,("native vector content differs from source writer arguments",n)
                original_matcher_owned_row_vector_progression.append({
                    "row_count":n,"capacity_rows":(c-b)//28,
                    "native_row_header_source_written":True,
                    "receiver_pointer":hex(receiver),
                    "last_native_row_hex":raw[-28:].hex(),
                })
                if n==25:
                    original_matcher_owned_25_row_snapshot.update({
                        "original_writer_return_pc":"0x120ee0",
                        "original_original_25_rows_generated":True,
                        "source_exactly_25_native_owned_rows":True,
                        "native_matcher_receiver_ptr":hex(receiver),
                        "native_matcher_record_status_u32":struct.unpack("<I",bytes(uc.mem_read(receiver+0x40,4)))[0],
                        "native_matcher_image_indices_i32":list(struct.unpack("<ii",bytes(uc.mem_read(receiver+0x44,8)))),
                        "native_vector_source_header_triple":[hex(b),hex(e),hex(c)],
                        "native_row_content_all_25_hex":raw.hex(),
                        "original_native_vector_was_host_injected":False,
                        "original_f32_weight_bits_all_25":list(struct.unpack("<25I",
                            b"".join(raw[i*28+24:i*28+28] for i in range(25)))),
                    })
            elif pc in (0x120e94,0x120e9c,0x120ea8,0x120eb0) and len(original_second_weight_pcs)<32:
                import unicorn.arm64_const as arm
                original_second_weight_pcs.append({
                    "pc":hex(pc),"w0":uc.reg_read(arm.UC_ARM64_REG_W0),
                    "w1":uc.reg_read(arm.UC_ARM64_REG_W1),
                    "s0_bits":uc.reg_read(arm.UC_ARM64_REG_S0)
                })
        if third_probe["active"] and pc in (
            0x11da84,0x11db38,0x11db4c,0x11db88,
            0x11dccc,0x11dcd0,0x11dcf0,0x11dd40,0x11e014):
            import unicorn.arm64_const as arm
            third_probe["original_third_registration_pcs"].append(hex(pc))
            regs={
                "pc":hex(pc),"w21":uc.reg_read(arm.UC_ARM64_REG_W21),
                "w25":uc.reg_read(arm.UC_ARM64_REG_W25),
                "x19":hex(uc.reg_read(arm.UC_ARM64_REG_X19)),
                "x20":hex(uc.reg_read(arm.UC_ARM64_REG_X20)),
                "x0":hex(uc.reg_read(arm.UC_ARM64_REG_X0)),
                "w0":uc.reg_read(arm.UC_ARM64_REG_W0),
            }
            if pc==0x11db38:third_probe["original_third_gate_entries"].append(regs)
            if pc==0x11db4c:third_probe["original_third_gate_results"].append(regs)
            return
        if (third_probe["active"] and extend_second_matcher and pc==0x120600
                and checkpoint395_third_postlink["original_source_endpoint"]
                    == "second_matcher_descriptor_pending"):
            import unicorn.arm64_const as arm
            next_call=checkpoint395_third_postlink[
                "source_original_next_highlevel_matcher_call"]
            assert uc.reg_read(arm.UC_ARM64_REG_X30)==0x11db8c
            assert uc.reg_read(arm.UC_ARM64_REG_W21)==2
            assert uc.reg_read(arm.UC_ARM64_REG_W25)==1
            original_args={f"x{i}":hex(uc.reg_read(
                getattr(arm,f"UC_ARM64_REG_X{i}"))) for i in range(8)}
            assert original_args==next_call["original_x0_through_x7"], (
                "second candidate native caller-to-callee ABI mismatch",
                original_args,next_call["original_x0_through_x7"])
            next_call["source_next_matcher_body_executed"]=True
            checkpoint395_third_postlink["original_native_next_matcher_not_executed"]=False
            checkpoint395_third_postlink["source_original_second_matcher_entry"]={
                "source_pc":hex(pc),"original_native_return_lr":"0x11db8c",
                "candidate_image_index_w25":1,"current_image_index_w21":2,
                "native_original_arguments_x0_to_x7":original_args,
                "original_source_native_entry_executed":True,
            }
            return
        if third_probe["active"] and pc==0x120600:
            import unicorn.arm64_const as arm
            assert not third_probe["original_third_matcher_entry_reached"]
            third_probe["original_third_matcher_entry_reached"]=True
            third_probe["original_third_highlevel_matcher_entry"]={
                "pc":"0x120600",
                "original_addimage_caller_return_pc":
                    hex(uc.reg_read(arm.UC_ARM64_REG_X30)),
                "original_matcher_config_x0":
                    hex(uc.reg_read(arm.UC_ARM64_REG_X0)),
                "original_args_x1_to_x7":[
                    hex(uc.reg_read(getattr(arm,f"UC_ARM64_REG_X{i}")))
                    for i in range(1,8)],
                "original_current_image_w21":
                    uc.reg_read(arm.UC_ARM64_REG_W21),
                "original_candidate_image_w25":
                    uc.reg_read(arm.UC_ARM64_REG_W25),
                "source_features_owned_through_index2":True,
                "native_highlevel_matcher_body_executed_for_third":True,
                "original_third_robust_estimator_not_entered":True,
            }
            assert third_probe["original_third_highlevel_matcher_entry"][
                "original_addimage_caller_return_pc"]=="0x11db8c"
            # Continue native third-frame 0x120600 through original
            # descriptor matcher 0x1263f0, but STOP at the original
            # count-threshold branch before any third RANSAC.
            third_probe["original_third_descriptor_stage_will_execute"]=True
            return
        if (third_probe["active"] and extend_second_matcher and pc==0x1206e4
                and checkpoint395_third_postlink["original_source_endpoint"]
                    == "second_matcher_descriptor_pending"):
            # Native 0x1263f0 returned into its actual second 0x120600
            # caller. Capture its original 20-byte records BEFORE any
            # threshold branch, ray preprocessing, or new RANSAC.
            sp=uc.reg_read(UC_ARM64_REG_SP)
            b,e,c=struct.unpack("<3Q",bytes(uc.mem_read(sp+0x1d8,24)))
            assert (b==e==c==0) or (
                b>0 and b<=e<=c and e-b<=65536 and (e-b)%20==0), (
                "second candidate original descriptor vector",b,e,c)
            raw=bytes(uc.mem_read(b,e-b)) if e>b else b""
            next_descriptor={
                "source_second_native_descriptor_result_pc":"0x1206e4",
                "original_native_low_level_matcher_pc":"0x1263f0",
                "native_original_candidate_image_index":1,
                "native_original_current_image_index":2,
                "source_native_raw_match_count":len(raw)//20,
                "source_native_raw_match_records_20_byte_hex":raw.hex(),
                "source_native_vector_bounds_valid":True,
                "native_second_highlevel_body_executed":True,
                "native_second_ransac_or_refit_executed":False,
                "native_second_graph_pair_or_link_executed":False,
                "original_native_Bionic_rand_reproduced":False,
                "source_native_descriptor_rows_not_host_injected":True,
            }
            checkpoint395_third_postlink["source_original_second_matcher_descriptor"]=next_descriptor
            if extend_second_robust:
                checkpoint395_third_postlink["original_source_endpoint"]="second_matcher_robust_pending"
                # Let original 47-row threshold and ray preparation execute.
            else:
                checkpoint395_third_postlink["original_source_endpoint"]="second_matcher_descriptor_boundary"
                uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
            return
        if third_probe["active"] and pc==0x1206e4:
            sp=uc.reg_read(UC_ARM64_REG_SP)
            b,e,c=struct.unpack("<3Q",bytes(uc.mem_read(sp+0x1d8,24)))
            assert (b==e==c==0) or (
                b>0 and b<=e<=c and (e-b)%20==0 and e-b<=65536),(
                    "source original third-frame matcher owner",b,e,c)
            raw=bytes(uc.mem_read(b,e-b)) if e>b else b""
            third_probe["original_third_descriptor_matcher_result"]={
                "original_result_boundary_pc":"0x1206e4",
                "original_lowlevel_matcher":"0x1263f0",
                "native_original_raw_row_count":len(raw)//20,
                "native_original_raw_20byte_rows_hex":raw.hex(),
                "native_original_vector_capacity_bytes":c-b if b else 0,
                "original_test_supplied_matcher_output_rows":False,
                "original_ransac_started_for_third":False,
            }
            return
        if third_probe["active"] and pc in (0x12070c,0x1208a0):
            branch=("original_match_count_below_7" if pc==0x12070c
                    else "original_match_count_at_least_7")
            third_probe["original_third_descriptor_matcher_threshold"]={
                "pc":hex(pc),"native_branch":branch,
                "native_original_matcher_count":
                    third_probe["original_third_descriptor_matcher_result"]["native_original_raw_row_count"],
                "original_minimum_7":True,
                "native_original_ransac_not_executed":True,
            }
            third_probe["original_third_descriptor_matcher_executed"]=True
            third_probe["original_third_robust_estimator_executed"]=False
            # The 25-match >=7 native path continues through real
            # original 0x127bac ray preprocessing. Do not execute
            # the original 550-trial robust estimator in this probe.
            if pc==0x12070c:
                uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
            return
        if third_probe["active"] and pc==0x120914:
            sp=uc.reg_read(UC_ARM64_REG_SP)
            def src_vector(offset):
                begin,end,capacity=struct.unpack(
                    "<3Q",bytes(uc.mem_read(sp+offset,24)))
                assert begin and end>begin and end<=capacity and end-begin<131072
                source_raw=bytes(uc.mem_read(begin,end-begin))
                return {"native_source_begin":hex(begin),
                    "original_native_ray_bytes":end-begin,
                    "source_native_vector_capacity_bytes":capacity-begin,
                    "original_native_source_ray_bytes_hex":source_raw.hex(),
                    "original_ray_count":(end-begin)//12}
            v1=src_vector(0x1c0)
            v2=src_vector(0x1a8)
            third_probe["original_third_native_ray_preparation"]={
                "pc":"0x120914",
                "original_preprocessor":"0x127bac",
                "first_source_ray_vector":v1,
                "second_source_ray_vector":v2,
                "original_source_robust_estimator_bl_target":"0x30f860",
                "native_robust_body_not_executed":True,
            }
            return
        if third_probe["active"] and pc==0x30f860:
            import unicorn.arm64_const as arm
            assert third_probe["original_third_descriptor_matcher_executed"]
            assert third_probe["original_third_native_ray_preparation"][
                "original_source_robust_estimator_bl_target"]=="0x30f860"
            third_probe["original_third_robust_estimator_entry"]={
                "pc":"0x30f860",
                "original_return_pc":hex(uc.reg_read(arm.UC_ARM64_REG_X30)),
                "native_w3":uc.reg_read(arm.UC_ARM64_REG_W3),
                "native_robust_config_x2":hex(uc.reg_read(arm.UC_ARM64_REG_X2)),
                "native_first_ray_x0":hex(uc.reg_read(arm.UC_ARM64_REG_X0)),
                "native_second_ray_x1":hex(uc.reg_read(arm.UC_ARM64_REG_X1)),
                "original_native_ransac_trials_executed":0,
                "original_native_robust_estimator_body_executed":False,
            }
            assert third_probe["original_third_robust_estimator_entry"][
                "original_return_pc"]=="0x120918"
            third_probe["original_third_robust_entry_reached"]=True
            # Unlike checkpoint379, execute the unchanged original
            # robust estimator body through its FIRST original sample
            # pair-selection gate. Stop at source 0x30fde8 only.
            return
        if third_probe["active"] and pc==0x11d628:
            # Original source index-2 AddImage inserted one NEW 0x30-byte
            # feature-owner record. Stop old two-image-specific assertions
            # at this instruction, without patching original memory/state.
            b,e,c=struct.unpack("<3Q",bytes(uc.mem_read(estimator+0x98,24)))
            latest=vm.u64(e-8) if e>=b+8 else 0
            third_probe["original_third_feature_owner_vector_count"]=(e-b)//8
            third_probe["original_third_feature_owner_ptr"]=hex(latest)
            assert e-b==24 and latest==observed["feature_malloc_ptr"],(
                "original third source feature owner append",b,e,c,latest)
            return
        if third_probe["active"] and pc==0x11d9cc:
            import unicorn.arm64_const as arm
            assert not third_probe["original_third_wrapper_return_seen"]
            third_probe["original_third_wrapper_return_seen"]=True
            third_probe["native_original_wrapper_return_w0"] = uc.reg_read(arm.UC_ARM64_REG_W0)
            third_probe["original_provider_count_after_three"]=[
                first_count["value"],second_count["value"]]
            third_probe["original_provider_append_count_after_three"]=[
                first_count["append"],second_count["append"]]
            third_probe["native_original_feature_levels_after_three"]=[
                x["count"] for x in observed["native_converter_features"][-3:]]
            third_probe["original_native_third_rosette_pose_vector_counts"]=[
                (vm.u64(child+0x18)-vm.u64(child+0x10))//36
                for child in rosettes]
            third_probe["original_native_third_rosette_camera_vector_counts"]=[
                (vm.u64(child+0x30)-vm.u64(child+0x28))//8
                for child in rosettes]
            third_probe["original_matcher_not_called_for_third_image_at_wrapper_return"]=True
            third_probe["complete_third_original_addimage_not_executed"]=True
            third_probe["original_camera_constructor_not_stubbed"]=True
            # Continue the ORIGINAL post-wrapper AddImage into its
            # original gate & highlevel matcher CALLSITE. Stop only at
            # original 0x120600 matcher ENTRY, without running its body.
            return
        if (second_addimage["active"] and not third_probe["active"]
            and second_addimage.get("reached_second_wrapper_return")):
            # Execute original AddImage's REAL post-extractor path after
            # 0x11d9cc, retaining its actual C++ stack and registers.
            # Bound before 0x120600: source construction lacks the
            # original full robust-match config object at estimator+0x28.
            if pc == 0x11da84:
                second_addimage["post_extractor_tree_root"]={
                    "address":hex(pc),
                    "root_pointer":vm.u64(estimator+0xe8),
                    "count_estimator_f0":vm.u64(estimator+0xf0),
                    "current_index_register_w21":uc.reg_read(
                        __import__("unicorn.arm64_const",fromlist=["UC_ARM64_REG_W21"]).UC_ARM64_REG_W21)
                }
            elif pc == 0x11db38:
                second_addimage.setdefault("native_gate_entries",[]).append({
                    "pc":hex(pc),
                    "current_image_w21":uc.reg_read(
                        __import__("unicorn.arm64_const",fromlist=["UC_ARM64_REG_W21"]).UC_ARM64_REG_W21),
                    "comparison_image_w25":uc.reg_read(
                        __import__("unicorn.arm64_const",fromlist=["UC_ARM64_REG_W25"]).UC_ARM64_REG_W25),
                    "original_rosette_ptr":vm.u64(estimator+0x68)
                })
            elif pc == 0x11db4c:
                second_addimage.setdefault("native_gate_returns",[]).append({
                    "pc":hex(pc),"original_native_overlap_gate":"0x316a40",
                    "native_return_w0":uc.reg_read(UC_ARM64_REG_W0)
                })
            elif pc in (0x12070c,0x1208a0):
                branch="below_minimum_native_matches" if pc==0x12070c else "at_or_above_minimum_native_matches"
                native=second_addimage["original_high_level_matcher_raw_records"]
                raw_count=len(native["original_raw_match_records_u32"])
                cap=struct.unpack("<i",bytes(vm.uc.mem_read(native_robust_config+0x0c,4)))[0]
                assert cap==7,(name,"original native config minimum matches",cap)
                if pc==0x12070c:
                    assert raw_count<cap,(name,"below-threshold path unexpected",raw_count,cap)
                else:
                    assert raw_count>=cap,(name,"at/above-threshold path unexpected",raw_count,cap)
                second_addimage["original_native_robust_threshold_branch"]={
                    "native_instruction_pc":hex(pc),"branch":branch,
                    "original_match_count":raw_count,"original_minimum_raw_matches":cap,
                    "original_robust_config_pointer":native_robust_config,
                    "sampler_called":False,"refit_called":False
                }
                if pc==0x12070c:
                    uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                    return
                # For the original 25/7 qualified path, continue
                # to native 0x127bac ray preparation and stop just
                # BEFORE the original robust estimator 0x30f860.
                return
            elif pc == 0x120600:
                # Actual high-level 0x120600 matcher was invoked from
                # AddImage 0x11db88. Its saved LR identifies the original
                # caller and permits an unmodified return boundary.
                import unicorn.arm64_const as arm
                if second_addimage["active"]:
                    assert "_native_highlevel_return_pc" not in second_addimage
                    regs={f"x{k}":uc.reg_read(getattr(arm,f"UC_ARM64_REG_X{k}"))
                          for k in range(8)}
                    regs["x30"]=uc.reg_read(arm.UC_ARM64_REG_X30)
                    second_addimage["native_original_highlevel_entry"]={
                        "pc":hex(pc),
                        "original_caller_bl":"0x11db88",
                        "native_original_return_pc":hex(regs["x30"]),
                        "entry_sp":uc.reg_read(arm.UC_ARM64_REG_SP),
                        "original_args":regs
                    }
                    assert regs["x30"] not in (0,pc,vm.ns["RET"])
                    second_addimage["_native_highlevel_return_pc"]=regs["x30"]
                return
            elif pc == 0x30f860:
                # Actual original rotation estimator entry, reached from
                # original AddImage via high-level matcher 0x120914.
                import unicorn.arm64_const as arm
                sp=uc.reg_read(UC_ARM64_REG_SP)
                second_addimage["native_robust_estimator_original_entry"]={
                    "pc":hex(pc),"original_caller":"0x120914",
                    "original_robust_entry":"0x30f860",
                    "x0":uc.reg_read(UC_ARM64_REG_X0),
                    "x1":uc.reg_read(UC_ARM64_REG_X1),
                    "x2":uc.reg_read(UC_ARM64_REG_X2),
                    "w3":uc.reg_read(arm.UC_ARM64_REG_W3),
                    "x4":uc.reg_read(UC_ARM64_REG_X4),
                    "x5":uc.reg_read(arm.UC_ARM64_REG_X5),
                    "x6":uc.reg_read(arm.UC_ARM64_REG_X6),
                    "initial_sp":sp,
                    "original_return_pc":hex(uc.reg_read(arm.UC_ARM64_REG_X30)),
                    "first_ray_vector_length_bytes":
                        second_addimage["original_robust_estimator_input_boundary"][
                            "first_original_ray_vector"]["byte_count"],
                    "second_ray_vector_length_bytes":
                        second_addimage["original_robust_estimator_input_boundary"][
                            "second_original_ray_vector"]["byte_count"],
                }
                second_addimage["_native_robust_return_pc"]=uc.reg_read(
                    arm.UC_ARM64_REG_X30)
                assert second_addimage["_native_robust_return_pc"] not in (
                    0, pc, vm.ns["RET"])
                return
            elif pc == second_addimage.get("_native_robust_return_pc"):
                # The entire original RANSAC estimator has returned to the
                # high-level AddImage matcher caller. Capture the genuine
                # ABI return status and all live output-owner bytes, then
                # stop before downstream original graph integration.
                import unicorn.arm64_const as arm
                original_entry=second_addimage["native_robust_estimator_original_entry"]
                refit=second_addimage["native_original_full_refit_result"]
                assert refit["native_return_w0"]==1
                def read_if_mapped(pointer,size):
                    if pointer==0: return None
                    try:
                        return bytes(uc.mem_read(pointer,size)).hex()
                    except Exception:
                        return None
                sp=uc.reg_read(arm.UC_ARM64_REG_SP)
                result={
                    "pc":hex(pc),
                    "expected_native_robust_return_pc":original_entry["original_return_pc"],
                    "native_robust_return_w0":uc.reg_read(arm.UC_ARM64_REG_W0),
                    "native_robust_return_x0":uc.reg_read(arm.UC_ARM64_REG_X0),
                    "native_robust_entry_sp":original_entry["initial_sp"],
                    "native_robust_return_sp":sp,
                    "native_refit_return":"0x3106ac",
                    "native_refit_output_9_u32":refit["rotation_output_9_u32"],
                    "native_robust_out_x4_ptr":original_entry["x4"],
                    "native_robust_out_x4_48_bytes_hex":
                        read_if_mapped(original_entry["x4"],48),
                    "native_robust_out_x5_ptr":original_entry["x5"],
                    "native_robust_out_x5_48_bytes_hex":
                        read_if_mapped(original_entry["x5"],48),
                    "native_robust_out_x6_ptr":original_entry["x6"],
                    "native_robust_out_x6_48_bytes_hex":
                        read_if_mapped(original_entry["x6"],48),
                    "native_robust_return_reg_x1":uc.reg_read(arm.UC_ARM64_REG_X1),
                    "native_robust_return_reg_x2":uc.reg_read(arm.UC_ARM64_REG_X2),
                    "native_robust_return_reg_x3":uc.reg_read(arm.UC_ARM64_REG_X3),
                    "native_matches":25,
                    "native_trials":550,
                    "native_robust_rng_is_test_injected":True,
                    "outer_high_level_matcher_return_unverified":True,
                    "registration_graph_insertion_unverified":True
                }
                second_addimage["native_original_robust_return_boundary"]=result
                # Allow ORIGINAL high-level matcher instructions to run
                # after robust success, but stop at the high-level saved LR.
                return
            elif pc == second_addimage.get("_native_highlevel_return_pc"):
                # Genuine return from high-level matching back to AddImage.
                # Capture register status and returned owners before caller
                # mutates the registration graph. Do not invent success.
                import unicorn.arm64_const as arm
                highlevel=second_addimage["native_original_highlevel_entry"]
                robust=second_addimage["native_original_robust_return_boundary"]
                assert robust["native_robust_return_w0"]==1
                def safe_bytes(ptr,n):
                    if not ptr: return None
                    try: return bytes(uc.mem_read(ptr,n)).hex()
                    except Exception: return None
                reg={f"x{k}":uc.reg_read(getattr(arm,f"UC_ARM64_REG_X{k}"))
                     for k in range(8)}
                reg["w0"]=uc.reg_read(arm.UC_ARM64_REG_W0)
                second_addimage["native_original_highlevel_return"]={
                    "pc":hex(pc),
                    "expected_return_pc":highlevel["native_original_return_pc"],
                    "highlevel_entry_pc":highlevel["pc"],
                    "entry_sp":highlevel["entry_sp"],
                    "return_sp":uc.reg_read(arm.UC_ARM64_REG_SP),
                    "registers":reg,
                    "native_robust_return_w0":robust["native_robust_return_w0"],
                    "native_robust_return_pc":robust["pc"],
                    "original_args_at_entry":highlevel["original_args"],
                    "highlevel_original_arg_x4_scalar_flag":
                        highlevel["original_args"]["x4"],
                    "highlevel_original_arg_x4_64_bytes_after_hex":None,
                    "highlevel_original_arg_x5_64_bytes_after_hex":
                        safe_bytes(highlevel["original_args"]["x5"],64),
                    "highlevel_original_arg_x6_64_bytes_after_hex":
                        safe_bytes(highlevel["original_args"]["x6"],64),
                    "original_AddImage_registration_graph_unexecuted":True,
                    "actual_bionic_rng_used":False
                }
                # Continue ORIGINAL AddImage's TBZ at 0x11db8c;
                # high-level return W0 decides whether both native
                # image-owner linkage calls execute. No host patch.
                return
            elif pc == 0x11dba4:
                # First original 0x122dbc directed pair-link call.
                import unicorn.arm64_const as arm
                higher=second_addimage["native_original_highlevel_return"]
                assert higher["pc"]=="0x11db8c" and higher["registers"]["w0"]==1
                owner_a=uc.reg_read(arm.UC_ARM64_REG_X0)
                owner_b=uc.reg_read(arm.UC_ARM64_REG_X1)
                assert owner_a and owner_b and owner_a!=owner_b
                def bounded_mem(address,n):
                    try:return bytes(uc.mem_read(address,n)).hex()
                    except Exception:return None
                second_addimage["native_first_directed_pair_link_call"]={
                    "pc":hex(pc),"original_callee":"0x122dbc",
                    "owner_a_ptr":owner_a,"owner_b_ptr":owner_b,
                    "x28_owner_a":uc.reg_read(arm.UC_ARM64_REG_X28),
                    "x29_owner_b":uc.reg_read(arm.UC_ARM64_REG_X29),
                    "owner_a_128_before_hex":bounded_mem(owner_a,128),
                    "owner_b_128_before_hex":bounded_mem(owner_b,128),
                    "original_native_first_call_will_execute":True
                }
                assert owner_a==second_addimage[
                    "native_first_directed_pair_link_call"]["x28_owner_a"]
                assert owner_b==second_addimage[
                    "native_first_directed_pair_link_call"]["x29_owner_b"]
                return
            elif pc == 0x11dbb0:
                # Second original call reverses the owner direction.
                import unicorn.arm64_const as arm
                first=second_addimage["native_first_directed_pair_link_call"]
                second_addimage["native_second_directed_pair_link_call"]={
                    "pc":hex(pc),"original_callee":"0x122dbc",
                    "owner_a_ptr":uc.reg_read(arm.UC_ARM64_REG_X0),
                    "owner_b_ptr":uc.reg_read(arm.UC_ARM64_REG_X1),
                    "first_call_was_executed":True,
                    "native_first_return_reg_w0":uc.reg_read(arm.UC_ARM64_REG_W0)
                }
                second=second_addimage["native_second_directed_pair_link_call"]
                assert second["owner_a_ptr"]==first["owner_b_ptr"]
                assert second["owner_b_ptr"]==first["owner_a_ptr"]
                return
            elif pc == 0x11dbb8:
                # Executed both unmodified original 0x122dbc directed
                # calls and mov w28,#1. Stop BEFORE optional stats /
                # later graph work. Observe mutations, not infer edges.
                import unicorn.arm64_const as arm
                first=second_addimage.get("native_first_directed_pair_link_call")
                second=second_addimage.get("native_second_directed_pair_link_call")
                if first and second:
                    def bounded_mem(address,n):
                        try:return bytes(uc.mem_read(address,n)).hex()
                        except Exception:return None
                    a=first["owner_a_ptr"]; b=first["owner_b_ptr"]
                    before_a=first["owner_a_128_before_hex"]
                    before_b=first["owner_b_128_before_hex"]
                    after_a=bounded_mem(a,128)
                    after_b=bounded_mem(b,128)
                    flag=uc.reg_read(arm.UC_ARM64_REG_W28)
                    def original_neighbor_element(owner):
                        # Original C++ owner+0x10 std::vector-like 24-byte
                        # begin/end/cap pointer triple, after real native
                        # BL 0x122dbc; dereference exactly one 8-byte
                        # element, never manufacture a neighbor identifier.
                        triple=list(struct.unpack("<3Q",
                            bytes(uc.mem_read(owner+0x10,24))))
                        begin,end,capacity=triple
                        assert begin and end==begin+8 and capacity==end,(
                            name,"unexpected original graph-owner vector",triple)
                        raw=bytes(uc.mem_read(begin,8))
                        return {
                            "original_owner_ptr":owner,
                            "original_vector_owner_offset_hex":"0x10",
                            "native_begin_end_capacity_u64":triple,
                            "native_element_count":1,
                            "original_element_8_bytes_hex":raw.hex(),
                            "original_element_u64_le":struct.unpack("<Q",raw)[0],
                            "original_element_two_u32_le":
                                list(struct.unpack("<2I",raw)),
                            "native_element_semantics_not_assumed":True
                        }
                    neighbor_a=original_neighbor_element(a)
                    neighbor_b=original_neighbor_element(b)
                    second_addimage["native_original_bidirectional_pair_links"]={
                        "pc":hex(pc),"original_addimage_caller":"0x11db8c",
                        "native_matcher_success_flag":second_addimage[
                            "native_original_highlevel_return"]["registers"]["w0"],
                        "directed_call_function":"0x122dbc",
                        "first_call":first,"second_call":second,
                        "native_pair_success_flag_w28":flag,
                        "first_original_neighbor_element":neighbor_a,
                        "second_original_neighbor_element":neighbor_b,
                        "first_owner_128_after_hex":after_a,
                        "second_owner_128_after_hex":after_b,
                        "first_owner_128_changed":before_a!=after_a,
                        "second_owner_128_changed":before_b!=after_b,
                        "native_addimage_later_graph_processing_executed":False,
                        "actual_bionic_rng_used":False
                    }
                    assert flag==1
                    # Preserve the exact native pair-edge snapshot; allow
                    # the unchanged ARM64 post-link AddImage loop to run.
                    def saved_state(label):
                        import unicorn.arm64_const as arm
                        entry={
                            "pc":label,
                            "native_x20_estimator":uc.reg_read(arm.UC_ARM64_REG_X20),
                            "native_x19":uc.reg_read(arm.UC_ARM64_REG_X19),
                            "native_x21_w":uc.reg_read(arm.UC_ARM64_REG_W21),
                            "native_x25_w":uc.reg_read(arm.UC_ARM64_REG_W25),
                            "native_success_w28":uc.reg_read(arm.UC_ARM64_REG_W28),
                            "native_estimator_tree_e0":vm.u64(estimator+0xe0),
                            "native_estimator_tree_root_e8":vm.u64(estimator+0xe8),
                            "native_estimator_tree_counter_f0":vm.u64(estimator+0xf0),
                            "native_estimator_component_b0_words":list(
                                struct.unpack("<3Q",bytes(uc.mem_read(estimator+0xb0,24))))
                        }
                        return entry
                    second_addimage["native_original_postlink_entry"]=saved_state(hex(pc))
                    second_addimage["native_original_postlink_trace"]=[]
                return
            elif pc == 0x11dc84:
                # Original AddImage 0x11daa0/0x11dab0 MUTATES the
                # constructor's sentinel to the newly created tree
                # owner. Source-backed 0x11c91c/0x11c920 initialize
                # it first, but equality to the inline pointer must
                # NOT be required once native AddImage has run.
                if "native_original_postlink_entry" in second_addimage:
                    import unicorn.arm64_const as arm
                    x20=uc.reg_read(arm.UC_ARM64_REG_X20)
                    head=struct.unpack("<Q",bytes(uc.mem_read(x20+0xe0,8)))[0]
                    assert x20==estimator
                    writes=observed["original_ctor_tree_owner_writes"][:]
                    write_pcs={w["pc"] for w in writes}
                    assert {"0x11daa0","0x11dab0","0x11dae0"}.issubset(write_pcs),(
                        name,"original native tree-owner transition missing",writes)
                    assert head==vm.u64(estimator+0xe8),(
                        name,"original +e0/+e8 tree owner mismatch",
                        hex(head),hex(vm.u64(estimator+0xe8)))
                    assert head != estimator+0xe8,(
                        name,"original postlink tree has not switched from inline root")
                    root=bytes(uc.mem_read(head,8))
                    second_addimage["native_original_sentinel_diagnostic"]={
                        "pc":hex(pc),
                        "expected_constructor_inline_head":estimator+0xe8,
                        "observed_postlink_tree_head":head,
                        "original_dynamic_tree_owner_mapped":True,
                        "original_e0_equals_e8_value":True,
                        "native_field_write_pcs":sorted(write_pcs),
                        "native_field_writes":writes,
                        "native_tree_first_8_bytes_hex":root.hex(),
                        "native_tree_counter_f0":vm.u64(estimator+0xf0),
                        "native_instruction_not_skipped":True
                    }
                    second_addimage["native_original_pre_tree_dereference"]={
                        "pc":hex(pc),
                        "native_x20_estimator_ptr":x20,
                        "original_dynamic_tree_head_e0":head,
                        "original_dynamic_tree_head_e8":vm.u64(estimator+0xe8),
                        "original_tree_root_8_bytes_hex":root.hex(),
                        "native_original_tree_counter_f0":
                            vm.u64(estimator+0xf0),
                        "original_0x11dc84_and_0x11dc88_not_skipped":True
                    }
                    second_addimage["native_original_postlink_trace"].append({
                        "pc":hex(pc),
                        "native_tree_head_ptr_x20_plus_e0":head,
                        "original_tree_head_target_8_bytes":root.hex()
                    })
                return
            elif pc in (0x11dbc0,0x11dc18,0x11dc6c,
                         0x11dcb8,0x11dcc4,0x11dcc8):
                if "native_original_postlink_entry" in second_addimage:
                    import unicorn.arm64_const as arm
                    trace=second_addimage["native_original_postlink_trace"]
                    assert len(trace)<40,(name,"unexpected original postlink loop",len(trace))
                    trace.append({
                        "pc":hex(pc),
                        "w28_pair_success":uc.reg_read(arm.UC_ARM64_REG_W28),
                        "x19":uc.reg_read(arm.UC_ARM64_REG_X19),
                        "w21":uc.reg_read(arm.UC_ARM64_REG_W21),
                        "native_tree_e0":vm.u64(estimator+0xe0),
                        "native_tree_root_e8":vm.u64(estimator+0xe8),
                        "native_tree_counter_f0":vm.u64(estimator+0xf0),
                        "native_component_cache_b0":list(
                            struct.unpack("<3Q",bytes(uc.mem_read(
                                estimator+0xb0,24))))
                    })
                return
            elif pc == 0x30fd54:
                # Reached again only after ORIGINAL native loop-control
                # code decided whether another RANSAC sample is necessary.
                # Stop before executing any RNG for a new trial.
                if "native_original_first_trial_complete" in second_addimage:
                    assert "native_original_loop_header" in second_addimage
                    second_addimage.setdefault("native_original_loop_decision",{
                        "pc":hex(pc),
                        "result":"second_trial_requested",
                        "native_rand_calls_before_second_trial":len(controlled_rand_calls),
                        "native_original_loop_header":second_addimage["native_original_loop_header"]
                    })
                    assert len(second_addimage.get("native_original_trial_counts",[]))<550,(
                        name,"native sampler requested >550 trials")
                    return
                # Original real first pair-sampling instruction.
                second_addimage["native_original_first_sampling_instruction"]={
                    "pc":hex(pc),"original_native_estimator":"0x30f860",
                    "original_rand_plt":"0x3fbf30",
                    "rand_consumed":True,
                    "original_robust_estimator_entry_seen":
                        "native_robust_estimator_original_entry" in second_addimage,
                }
                return
            elif pc == 0x3fbf30:
                # Supply a DECLARED controlled test stream to native
                # libc rand PLT. This does NOT reproduce Android Bionic
                # process-global rand/srand or other consumers.
                i=len(controlled_rand_calls)
                assert i < len(controlled_rand_draws),(name,"native rand unexpectedly requested extra draw",i)
                value=controlled_rand_draws[i]
                controlled_rand_calls.append({
                    "original_plt":"0x3fbf30","call_ordinal":i,
                    "returned_w0":value,
                    "source":"synthetic controlled test stream, NOT device rand"
                })
                uc.reg_write(UC_ARM64_REG_W0,value)
                uc.reg_write(UC_ARM64_REG_PC,uc.reg_read(
                    __import__("unicorn.arm64_const",fromlist=["UC_ARM64_REG_X30"]).UC_ARM64_REG_X30))
                return
            elif pc == 0x30fde8:
                # This native instruction follows the two-draw
                # rejection/retry check in verified sampler probe.
                import unicorn.arm64_const as arm
                second_addimage.setdefault("native_original_controlled_pair",{
                    "pc":hex(pc),"original_sample_loop_entry":"0x30fd54",
                    "original_estimator":"0x30f860",
                    "selected_first_index_w23":uc.reg_read(arm.UC_ARM64_REG_W23),
                    "selected_second_index_w8":uc.reg_read(arm.UC_ARM64_REG_W8),
                    "controlled_draws":controlled_rand_calls[:2],
                    "controlled_source_values":controlled_rand_draws[:2],
                    "actual_android_rand_values_unknown":True,
                    "native_model_solver_not_executed_at_pair_boundary":True
                })
                # Checkpoint263: continue unchanged original ARM64 instructions
                # past sampler, covariance assembly and into the SVD call.
                return
            elif pc == 0x30f588:
                # Actual FULL-INLIER refitter, reached organically from
                # native RANSAC after 550 trials. Preserve original ABI.
                import unicorn.arm64_const as arm
                assert second_addimage.get("native_original_post_loop_entry"),(
                    name,"native refit entered before 550-trial loop exit")
                assert "native_original_refit_call" not in second_addimage
                regs={f"x{i}":uc.reg_read(getattr(arm,f"UC_ARM64_REG_X{i}"))
                      for i in range(8)}
                regs["x30"]=uc.reg_read(arm.UC_ARM64_REG_X30)
                assert regs["x0"]!=0 and regs["x1"]!=0 and regs["x2"]!=0
                assert regs["x30"] not in (0,pc,vm.ns["RET"])
                second_addimage["native_original_refit_call"]={
                    "pc":hex(pc),
                    "original_function":"0x30f588",
                    "input_first_ray_descriptor":regs["x0"],
                    "input_second_ray_descriptor":regs["x1"],
                    "original_matrix_output_ptr_x2":regs["x2"],
                    "original_return_pc":hex(regs["x30"]),
                    "native_output_36_bytes_before_hex":
                        bytes(uc.mem_read(regs["x2"],36)).hex(),
                    "native_full_ransac_completed":True
                }
                second_addimage["_native_refit_return_pc"]=regs["x30"]
                return
            elif pc == second_addimage.get("_native_refit_return_pc"):
                # Full original ARM64 refitter has returned. Capture the
                # real final V*U^T matrix written to x2 (f32, row major)
                # and native success status before outer estimator/graph.
                import unicorn.arm64_const as arm
                call=second_addimage["native_original_refit_call"]
                refit=second_addimage["native_original_refit_svd_entry"]
                assert refit["native_refit_svd_executed"]
                final_matrix_words=list(struct.unpack("<9I",bytes(uc.mem_read(
                    call["original_matrix_output_ptr_x2"],36))))
                second_addimage["native_original_full_refit_result"]={
                    "pc":hex(pc),
                    "expected_return_pc":call["original_return_pc"],
                    "native_return_w0":uc.reg_read(arm.UC_ARM64_REG_W0),
                    "rotation_output_9_u32":final_matrix_words,
                    "rotation_output_36_bytes_hex":
                        bytes(uc.mem_read(call["original_matrix_output_ptr_x2"],36)).hex(),
                    "rotation_output_9_f32":list(struct.unpack(
                        "<9f",bytes(uc.mem_read(
                        call["original_matrix_output_ptr_x2"],36)))),
                    "original_full_refit_rotation_executed":True,
                    "original_outer_estimator_result_unverified":True
                }
                refit["original_native_refit_svd_return"][
                    "native_refit_rotation_executed"]=True
                # The native refitter returned. Continue the unmodified
                # original robust estimator, including native cleanups and
                # final ABI status, to its real caller.
                return
            elif pc == 0x31082c:
                # Original post-loop SVD is the native full-inlier REFIT.
                # Stop here before its execution and capture input bytes.
                if "native_original_post_loop_entry" in second_addimage:
                    import unicorn.arm64_const as arm
                    regs={f"x{i}":uc.reg_read(getattr(arm,f"UC_ARM64_REG_X{i}"))
                          for i in range(8)}
                    regs["x30"]=uc.reg_read(arm.UC_ARM64_REG_X30)
                    second_addimage["native_original_refit_svd_entry"]={
                        "pc":hex(pc),
                        "after_full_native_ransac":True,
                        "native_completed_trials":len(second_addimage["native_original_trial_counts"]),
                        "original_refit_input_x1_36_bytes_hex":
                            bytes(uc.mem_read(regs["x1"],36)).hex(),
                        "original_refit_svd_x0_88_bytes_before_hex":
                            bytes(uc.mem_read(regs["x0"],88)).hex(),
                        "registers":regs,
                        "native_refit_svd_executed":False
                    }
                    return_address=regs["x30"]
                    assert return_address not in (0,pc,vm.ns["RET"]),(
                        name,"invalid original native refit SVD return",return_address)
                    second_addimage["_native_refit_svd_return_pc"]=return_address
                    return
                # Genuine 3x3 SVD entry reached from the original
                # two-sample covariance path. Stop BEFORE executing SVD:
                # these input bytes and the ABI are the new boundary.
                import unicorn.arm64_const as arm
                regs={f"x{i}":uc.reg_read(getattr(arm,f"UC_ARM64_REG_X{i}")) for i in range(8)}
                regs["x30"]=uc.reg_read(arm.UC_ARM64_REG_X30)
                regs["sp"]=uc.reg_read(arm.UC_ARM64_REG_SP)
                def read_window(pointer,n):
                    try:
                        return bytes(uc.mem_read(pointer,n)).hex()
                    except Exception:
                        return None
                second_addimage.setdefault("native_original_two_pair_svd_entry",{
                    "pc":hex(pc),"original_svd":"0x31082c",
                    "input_from_original_two_pair_sampler":True,
                    "selected_pair": [
                        second_addimage["native_original_controlled_pair"]["selected_first_index_w23"],
                        second_addimage["native_original_controlled_pair"]["selected_second_index_w8"]
                    ],
                    "registers":regs,
                    "x0_48_bytes_hex":read_window(regs["x0"],48),
                    "x1_96_bytes_hex":read_window(regs["x1"],96),
                    "x2_48_bytes_hex":read_window(regs["x2"],48),
                    "sp_512_bytes_hex":read_window(regs["sp"],512),
                    "native_svd_executed":False,
                    "native_ransac_score_executed":False,
                    "native_refit_executed":False
                })
                # Checkpoint264: preserve original ABI and execute the native
                # 3x3 SVD instead of stopping at entry. Hook the exact LR.
                # This is a bounded original-ELF run, not a host SVD substitute.
                return_address=regs["x30"]
                assert return_address not in (0,pc,vm.ns["RET"]), (name,return_address)
                second_addimage["_native_svd_return_pc"]=return_address
                return
            elif pc == second_addimage.get("_native_refit_svd_return_pc"):
                # Actual return from original full-inlier SVD, after 550
                # original native trials, *not* from first-pair candidate.
                # Capture the same 88-byte original ABI as checkpoint264:
                # U[9], V[9], singular[3] (float32), and status (u32).
                import unicorn.arm64_const as arm
                entry=second_addimage["native_original_refit_svd_entry"]
                before=entry["registers"]
                current_x0=uc.reg_read(arm.UC_ARM64_REG_X0)
                output=bytes(uc.mem_read(before["x0"],88))
                status=struct.unpack("<I",output[84:88])[0]
                entry["native_refit_svd_executed"]=True
                entry["original_native_refit_svd_return"]={
                    "pc":hex(pc),
                    "original_refit_svd_return_expected":hex(before["x30"]),
                    "native_svd_output_pointer_before_x0":before["x0"],
                    "native_svd_return_x0":current_x0,
                    "native_svd_output_88_bytes_hex":output.hex(),
                    "native_svd_factors_21_u32":
                        list(struct.unpack("<21I",output[:84])),
                    "native_svd_status_u32":status,
                    "original_refit_input_x1_after_36_bytes_hex":
                        bytes(uc.mem_read(before["x1"],36)).hex(),
                    "original_native_550_trials":len(
                        second_addimage["native_original_trial_counts"]),
                    "native_refit_rotation_executed":False,
                    "native_graph_or_device_output_executed":False
                }
                # Continue original refit determinant sign correction and
                # V*U^T nine-float output construction through function return.
                return
            elif pc == second_addimage.get("_native_svd_return_pc"):
                # First instruction AFTER the actual original ARM64 SVD returns.
                # Stop before the original candidate correction/scoring; do not
                # infer rotation, support, refit or edge acceptance.
                import unicorn.arm64_const as arm
                svd=second_addimage["native_original_two_pair_svd_entry"]
                before=svd["registers"]
                def read_window(pointer,count):
                    try:
                        return bytes(uc.mem_read(pointer,count)).hex()
                    except Exception:
                        return None
                after={f"x{i}":uc.reg_read(getattr(arm,f"UC_ARM64_REG_X{i}"))
                       for i in range(8)}
                after["sp"]=uc.reg_read(arm.UC_ARM64_REG_SP)
                after["x30"]=uc.reg_read(arm.UC_ARM64_REG_X30)
                svd["native_svd_executed"]=True
                svd["native_original_svd_return"]={
                    "pc":hex(pc),"expected_return_pc":hex(before["x30"]),
                    "registers":after,
                    "x0_output_48_bytes_hex":read_window(before["x0"],48),
                    "x0_full_svd_88_bytes_hex":read_window(before["x0"],88),
                    "x1_after_96_bytes_hex":read_window(before["x1"],96),
                    "x2_after_48_bytes_hex":read_window(before["x2"],48),
                    "sp_after_512_bytes_hex":read_window(after["sp"],512),
                    "entry_sp_512_bytes_hex":svd["sp_512_bytes_hex"],
                    "native_ransac_score_executed":False,
                    "native_refit_executed":False
                }
                # Continue the original candidate determinant correction,
                # V * U^T reconstruction, and accept/reject gate. The first
                # candidate boundary is before any support scoring.
                return
            elif pc == 0x3100c4:
                import unicorn.arm64_const as arm
                assert second_addimage["native_original_two_pair_svd_entry"][
                    "native_svd_executed"],(name,"candidate reached before native SVD return")
                accepted=True
                # Native candidate's row-major matrix is held in the low
                # f32 lanes of nine SIMD registers at original 0x3100c4.
                # Register order is independently established by the
                # original ELF model probe in native_ransac_model_probe.py.
                register_order=[1,2,16,7,4,3,5,6,0]
                bits=[uc.reg_read(getattr(arm,f"UC_ARM64_REG_Q{i}")) & 0xffffffff
                      for i in register_order] if accepted else None
                second_addimage.setdefault("native_original_candidate_boundary",{
                    "pc":hex(pc),
                    "native_svd_return_pc":second_addimage[
                        "native_original_two_pair_svd_entry"][
                        "native_original_svd_return"]["pc"],
                    "selected_pair":[0,24],
                    "candidate_determinant_gate_accepted":accepted,
                    "candidate_matrix_register_order":register_order if accepted else None,
                    "candidate_matrix_f32_u32":bits,
                    "candidate_matrix_f32":list(struct.unpack(
                        "<9f",struct.pack("<9I",*bits))) if accepted else None,
                    "native_support_scoring_executed":False,
                    "native_refit_executed":False
                })
                if not accepted:
                    # Native SVD candidate was rejected by determinant gate.
                    # Do not infer support scoring for this case.
                    uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                return
            elif pc == 0x3101c4:
                # The native two-sampled-pair residual gate has just reduced
                # both SIMD predicate lanes to w8. Original TBZ checks bit 0:
                # zero means BOTH sampled pairs pass; nonzero skips support.
                import unicorn.arm64_const as arm
                assert second_addimage.get("native_original_candidate_boundary",{}).get(
                    "candidate_determinant_gate_accepted"),(name,"sample gate without candidate")
                combined=uc.reg_read(arm.UC_ARM64_REG_W8)
                mask=uc.reg_read(arm.UC_ARM64_REG_Q17) & 0xffffffffffffffff
                second_addimage.setdefault("native_original_sampled_pair_gate",{
                    "pc":hex(pc),
                    "original_tbz_instruction":"0x3101c4",
                    "native_reduced_w8":combined,
                    "native_two_lane_mask_u64":mask,
                    "both_sampled_pairs_passed":(combined & 1)==0,
                    "original_branch_if_pass":"0x3101dc",
                    "original_branch_if_fail":"0x3101c8",
                    "controlled_pair":[0,24],
                    "native_support_scoring_executed":False
                })
                return
            elif pc == 0x3101dc:
                gate=second_addimage["native_original_sampled_pair_gate"]
                assert gate["both_sampled_pairs_passed"],(name,"native entered support after pair rejection")
                second_addimage.setdefault("native_support_score_entry",{
                    "pc":hex(pc),
                    "after_native_sampled_pair_gate":True,
                    "original_vectorized_score_pc":"0x31023c",
                    "original_scalar_score_pc":"0x31030c"
                })
                return
            elif pc == 0x31039c:
                # First full support pass finished. Before native CMP
                # w20,w28: score vs previous winner. Preserve true native
                # count and best count without evaluating a host score.
                import unicorn.arm64_const as arm
                gate=second_addimage["native_original_sampled_pair_gate"]
                assert gate["both_sampled_pairs_passed"]
                sp=uc.reg_read(arm.UC_ARM64_REG_SP)
                def ptr_at(offset):
                    return struct.unpack("<Q",bytes(uc.mem_read(sp+offset,8)))[0]
                def safe_read(pointer,n):
                    if pointer==0:
                        return None
                    try:
                        return bytes(uc.mem_read(pointer,n)).hex()
                    except Exception:
                        return None
                output_mask_ptr=ptr_at(0x50)
                native_count=uc.reg_read(arm.UC_ARM64_REG_W20)
                best_before=uc.reg_read(arm.UC_ARM64_REG_W28)
                second_addimage.setdefault("native_original_first_trial_support",{
                    "pc":hex(pc),
                    "comparison_pc":"0x31039c",
                    "native_support_count_w20":native_count,
                    "native_previous_best_w28":best_before,
                    "outperformed_previous_best":native_count>best_before,
                    "source_ray_count":25,
                    "mask_ptr_from_sp_0x50":output_mask_ptr,
                    "current_mask_25_bytes_hex":safe_read(output_mask_ptr,25),
                    "native_refit_executed":False
                })
                return
            elif pc == 0x3103d8:
                # Native increment trial at 0x3103d8 after optionally
                # saving the better rotation/mask. Stop BEFORE 0x3103dc's
                # loop termination test and any future random draw.
                import unicorn.arm64_const as arm
                gate=second_addimage.get("native_original_sampled_pair_gate")
                assert gate,(name,"first native sampled-pair gate missing")
                sp=uc.reg_read(arm.UC_ARM64_REG_SP)
                outptr=struct.unpack("<Q",bytes(uc.mem_read(sp+0x38,8)))[0]
                def safe_read(pointer,n):
                    if pointer==0:
                        return None
                    try:
                        return bytes(uc.mem_read(pointer,n)).hex()
                    except Exception:
                        return None
                first_support=second_addimage.get("native_original_first_trial_support")
                second_addimage.setdefault("native_original_first_trial_complete",{
                    "pc":hex(pc),
                    "first_trial_only":True,
                    "native_sample_gate_passed":gate["both_sampled_pairs_passed"],
                    "native_score_completed":first_support is not None,
                    "native_accepted_support_count":(
                        first_support["native_support_count_w20"] if first_support else None),
                    "native_best_count_w28_after_trial":uc.reg_read(arm.UC_ARM64_REG_W28),
                    "native_trial_counter_before_increment_w21":uc.reg_read(arm.UC_ARM64_REG_W21),
                    "best_rotation_output_pointer":outptr,
                    "best_rotation_output_36_bytes_hex":safe_read(outptr,36),
                    "native_refit_executed":False,
                    "other_rng_draws_consumed":len(controlled_rand_calls)-2
                })
                second_addimage.setdefault("native_original_trial_counts",[]).append({
                    "trial_index":uc.reg_read(arm.UC_ARM64_REG_W21),
                    "best_support":uc.reg_read(arm.UC_ARM64_REG_W28),
                    "first_candidate_support":first_support["native_support_count_w20"]
                        if first_support else None,
                    "random_draws_so_far":len(controlled_rand_calls)
                })
                return
            elif pc == 0x3103dc:
                # Original post-candidate RANSAC loop termination header.
                # Read original config w[0..3] and live best/count values.
                import unicorn.arm64_const as arm
                assert "native_original_first_trial_complete" in second_addimage
                p=uc.reg_read(arm.UC_ARM64_REG_X23)
                config_words=list(struct.unpack("<4I",bytes(uc.mem_read(p,16))))
                second_addimage.setdefault("native_original_loop_header",{
                    "pc":hex(pc),
                    "config_pointer":p,
                    "config_four_words_u32":config_words,
                    "completed_trial_count_w21":uc.reg_read(arm.UC_ARM64_REG_W21),
                    "best_support_w28":uc.reg_read(arm.UC_ARM64_REG_W28),
                    "source_match_count_w22":uc.reg_read(arm.UC_ARM64_REG_W22),
                    "native_next_branch":"original 0x310414 decides between next sample at 0x30fd54 and post-loop at 0x310418"
                })
                return
            elif pc == 0x310418:
                import unicorn.arm64_const as arm
                second_addimage["native_original_post_loop_entry"]={
                    "pc":hex(pc),
                    "native_completed_trials_w21":uc.reg_read(arm.UC_ARM64_REG_W21),
                    "native_best_support_w28":uc.reg_read(arm.UC_ARM64_REG_W28),
                    "original_random_draw_count":len(controlled_rand_calls),
                    "original_test_rand_stream_identical_pair":True,
                    "native_trial_count_trace_length":
                        len(second_addimage.get("native_original_trial_counts",[]))
                }
                return
            elif pc == 0x30f940:
                # Native estimator may return without the refit SVD when
                # finalization takes a different original branch.
                if "native_original_post_loop_entry" in second_addimage:
                    import unicorn.arm64_const as arm
                    second_addimage["native_original_robust_exit"]={
                        "pc":hex(pc),"native_return_w0":
                            uc.reg_read(arm.UC_ARM64_REG_W0),
                        "full_native_refit_svd_reached":
                            "native_original_refit_svd_entry" in second_addimage
                    }
                    # Continue original function epilogue, not a synthetic
                    # early return. New stop is original saved LR in 0x30f860.
                return
            elif pc == 0x120914:
                import hashlib
                sp=uc.reg_read(UC_ARM64_REG_SP)
                def native_vector(offset):
                    p0,p1,p2=struct.unpack("<3Q",bytes(vm.uc.mem_read(sp+offset,24)))
                    assert (p0==p1==p2==0) or (
                        p0>0 and p0<=p1<=p2 and p1-p0<=131072
                    ),(name,"original RANSAC input vector invalid",hex(offset),p0,p1,p2)
                    raw=bytes(vm.uc.mem_read(p0,p1-p0)) if p1>p0 else b""
                    return {"offset_from_current_native_sp":hex(offset),
                        "begin":p0,"end":p1,"capacity":p2,
                        "byte_count":len(raw),
                        "sha256":hashlib.sha256(raw).hexdigest(),
                        "raw_hex":raw.hex()}
                a=native_vector(0x1c0)
                b=native_vector(0x1a8)
                assert a["byte_count"]>0 and b["byte_count"]>0,(
                    name,"native robust preprocess made empty ray vectors",a,b)
                args={
                    "x0":uc.reg_read(UC_ARM64_REG_X0),
                    "x1":uc.reg_read(UC_ARM64_REG_X1),
                    "x2":uc.reg_read(UC_ARM64_REG_X2),
                    "w3":uc.reg_read(__import__("unicorn.arm64_const",fromlist=["UC_ARM64_REG_W3"]).UC_ARM64_REG_W3),
                    "x4":uc.reg_read(UC_ARM64_REG_X4),
                    "x5":uc.reg_read(__import__("unicorn.arm64_const",fromlist=["UC_ARM64_REG_X5"]).UC_ARM64_REG_X5),
                    "x6":uc.reg_read(__import__("unicorn.arm64_const",fromlist=["UC_ARM64_REG_X6"]).UC_ARM64_REG_X6)
                }
                assert args["x0"]==sp+0x1c0 and args["x1"]==sp+0x1a8
                assert args["x2"]==native_robust_config+4 and args["w3"]==1
                second_addimage["original_robust_estimator_input_boundary"]={
                    "pc":hex(pc),"original_native_robust_entry":"0x30f860",
                    "original_preprocessor":"0x127bac",
                    "preprocessor_executed":True,
                    "robust_estimator_called":False,
                    "original_robust_estimator_args":args,
                    "first_original_ray_vector":a,
                    "second_original_ray_vector":b
                }
                # Continue into actual original BL 0x30f860.
                return
            elif pc == 0x1206e4:
                # Original HIGH-LEVEL 0x120600 reached after its real
                # 0x1263f0 descriptor matcher returned. Its matcher
                # vector is on the original C++ stack at sp+0x1d8.
                sp=uc.reg_read(UC_ARM64_REG_SP)
                begin,end,capacity=struct.unpack(
                    "<3Q",bytes(vm.uc.mem_read(sp+0x1d8,24)))
                assert (begin==end==capacity==0) or (
                    begin>0 and begin<=end<=capacity
                    and end-begin<=65536 and (end-begin)%20==0
                ),(name,"original robust matcher native vector",begin,end,capacity)
                raw=bytes(vm.uc.mem_read(begin,end-begin)) if end>begin else b""
                records=[list(struct.unpack("<5I",raw[k:k+20]))
                         for k in range(0,len(raw),20)]
                second_addimage["original_high_level_matcher_raw_records"]={
                    "original_function":"0x120600",
                    "post_native_multilevel_match_pc":"0x1206e4",
                    "original_low_level_matcher":"0x1263f0",
                    "original_raw_match_records_u32":records,
                    "native_vector_byte_count":len(raw),
                    "native_robust_config_ptr":native_robust_config,
                    "native_point_row_cap":35,
                    "native_ransac_not_executed":True
                }
                second_addimage["post_extractor_registration_boundary"][
                    "status"]="original_high_level_matcher_entered_raw_matches_retained"
                # Continue through original size computation at
                # 0x1206e4..0x120708 and branch to native shortfall
                # 0x12070c or native robust path 0x1208a0. Stop at
                # the branch target BEFORE calling a robust sampler.
                return
            elif pc == 0x11db88:
                import unicorn.arm64_const as arm
                args={f"x{k}":uc.reg_read(getattr(arm,f"UC_ARM64_REG_X{k}"))
                      for k in range(8)}
                second_addimage["post_extractor_registration_boundary"]={
                    "pc":hex(pc),"status":"original_native_matcher_callsite_reached_but_not_called",
                    "bl_target":"0x120600",
                    "original_arguments_x0_to_x7":args,
                    "original_estimator_matcher_configuration":vm.u64(estimator+0x28),
                    "original_first_owner_ptr":second_addimage["original_owner_ptrs"][0],
                    "original_second_owner_ptr":second_addimage["original_owner_ptrs"][1]
                }
                assert args["x0"]==native_robust_config,(
                    name,"original constructed robust config did not reach AddImage")
                # Continue into ORIGINAL bl 0x120600, preserving the
                # actual x0..x7 argument registers and stack.
                return
            elif pc in (0x11dcd0,0x11dce4,0x11dcf0,0x11dd00,
                         0x11dd40,0x11dd58,0x11dd60,0x11dd64,
                         0x11dd68,0x11dd90,0x11e014):
                # Source-only snapshots of *actual* control flow; do not
                # change PC, flags or original x8 branch calculation.
                import unicorn.arm64_const as arm
                source_pair_provenance["postlink_branch_pcs"].append(hex(pc))
                sp=uc.reg_read(UC_ARM64_REG_SP)
                source_pair_provenance["postlink_guard_snapshots"].append({
                    "pc":hex(pc),
                    "x8_before_instruction":hex(uc.reg_read(arm.UC_ARM64_REG_X8)),
                    "x9_before_instruction":hex(uc.reg_read(arm.UC_ARM64_REG_X9)),
                    "x19_before_instruction":hex(uc.reg_read(arm.UC_ARM64_REG_X19)),
                    "x20_before_instruction":hex(uc.reg_read(arm.UC_ARM64_REG_X20)),
                    "w21_before_instruction":uc.reg_read(arm.UC_ARM64_REG_W21),
                    "w26_before_instruction":uc.reg_read(arm.UC_ARM64_REG_W26),
                    "estimator_pair_vector_header":bytes(
                        uc.mem_read(estimator+0xf8,24)).hex(),
                    "sp_0x170_36_hex":bytes(uc.mem_read(sp+0x170,36)).hex(),
                    "sp_0x1a0_36_hex":bytes(uc.mem_read(sp+0x1a0,36)).hex(),
                })
                return
            elif pc == 0x11de34:
                import unicorn.arm64_const as arm
                current_sp=uc.reg_read(UC_ARM64_REG_SP)
                first=bytes(uc.mem_read(current_sp+0x1a0,36))
                second=bytes(uc.mem_read(current_sp+0x170,36))
                native_refit=second_addimage.get("native_original_full_refit_result")
                assert native_refit and native_refit["native_return_w0"]==1
                source_pair_provenance["pair_matrix_abi_reached"]=True
                source_pair_provenance["pair_matrix_abi"]={
                    "pc":hex(pc),
                    "source_created_via_original_addimage_flow":True,
                    "original_refit_was_executed_in_same_vm":True,
                    "original_refit_f32_bits":native_refit["rotation_output_9_u32"],
                    "first_matrix_f32_bits":list(struct.unpack("<9I",first)),
                    "second_matrix_f32_bits":list(struct.unpack("<9I",second)),
                    "first_equals_original_refit_bits":first.hex()==native_refit["rotation_output_36_bytes_hex"],
                    "second_equals_original_refit_bits":second.hex()==native_refit["rotation_output_36_bytes_hex"],
                    "first_image_index_w26":uc.reg_read(arm.UC_ARM64_REG_W26),
                    "second_image_index_w21":uc.reg_read(arm.UC_ARM64_REG_W21),
                    "estimator_pair_source_header_24_hex":bytes(
                        uc.mem_read(estimator+0xf8,24)).hex(),
                    "native_pair_constructor_not_yet_executed":True,
                    "original_matrix_source_instructions_not_yet_verified":True
                }
                second_addimage["natural_source_pair_matrix_abi"]=source_pair_provenance["pair_matrix_abi"]
                uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                return
            elif pc in (0x11dccc,0x11dd00):
                postlinked="native_original_postlink_entry" in second_addimage
                if postlinked:
                    import unicorn.arm64_const as arm
                    first=second_addimage["native_first_directed_pair_link_call"]
                    a=first["owner_a_ptr"];b=first["owner_b_ptr"]
                    def native_owner(owner):
                        raw=bytes(uc.mem_read(owner,48))
                        begin,end,cap=struct.unpack("<3Q",raw[0x10:0x28])
                        assert begin and end==begin+8 and cap==end,(
                            name,"native original graph link lost",hex(owner))
                        neighbor=struct.unpack("<Q",bytes(uc.mem_read(begin,8)))[0]
                        return {
                            "node_ptr":owner,
                            "native_node_id_u32_at_plus8":
                                struct.unpack("<I",raw[8:12])[0],
                            "native_neighbor_ptr":neighbor,
                            "visited_byte_at_plus28":raw[0x28],
                            "native_vector_triple":[begin,end,cap],
                            "node_48_bytes_hex":raw.hex()
                        }
                    state={
                        "pc":hex(pc),
                        "original_pair_link_entry_pc":"0x11dbb8",
                        "native_accepted_pair_flag_w28":
                            uc.reg_read(arm.UC_ARM64_REG_W28),
                        "native_addimage_candidates_exhausted":True,
                        "native_tree_e0":vm.u64(estimator+0xe0),
                        "native_tree_root_e8":vm.u64(estimator+0xe8),
                        "native_tree_counter_f0":vm.u64(estimator+0xf0),
                        "native_component_cache_b0":list(
                            struct.unpack("<3Q",bytes(uc.mem_read(
                                estimator+0xb0,24)))),
                        "native_event_trace":second_addimage[
                            "native_original_postlink_trace"],
                        "original_first_node":native_owner(a),
                        "original_second_node":native_owner(b),
                        "postlink_graph_cache_finalized":False,
                        "original_full_addimage_return_not_executed":True
                    }
                    assert state["original_first_node"]["native_neighbor_ptr"]==b
                    assert state["original_second_node"]["native_neighbor_ptr"]==a
                    second_addimage["native_original_postlink_tree_boundary"]=state
                if postlinked:
                    second_addimage["post_extractor_registration_boundary"][
                        "original_postlink_stop_pc"]=hex(pc)
                else:
                    second_addimage["post_extractor_registration_boundary"]={
                        "pc":hex(pc),
                        "status":"original_native_candidate_loop_exhausted_before_matcher",
                        "original_overlap_gate_returns":
                            second_addimage.get("native_gate_returns",[])
                    }
                if postlinked:
                    source_pair_provenance["postlink_exit_seen"]=True
                    source_pair_provenance["postlink_exit_pc"]=hex(pc)
                    # Continue native AddImage after the original candidate
                    # tree is complete, without introducing any fabricated
                    # camera matrices, indices or pair records.
                else:
                    uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
                return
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
            if second_addimage["active"]:
                assert descriptor[2]-descriptor[1]==16, (
                    name,"native second AddImage did not grow record owner vector",descriptor)
                newest_ref=vm.u64(descriptor[2]-8)
                assert newest_ref==q and record_ref!=q, (
                    name,"original second AddImage last appended feature owner",
                    descriptor,q,record_ref,newest_ref)
                second_addimage["original_second_feature_record"]=q
                second_addimage["original_first_feature_record"]=record_ref
            else:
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
            observed["original_extractor_entry_args"]={
                "x0":uc.reg_read(UC_ARM64_REG_X0),
                "x1":uc.reg_read(UC_ARM64_REG_X1),
                "x2":uc.reg_read(UC_ARM64_REG_X2),
                "x3":uc.reg_read(UC_ARM64_REG_X3),
                "x4":uc.reg_read(UC_ARM64_REG_X4)
            }
            observed["native_original_stages"].append(hex(pc))
        elif pc == 0x3a266c:
            sp=uc.reg_read(UC_ARM64_REG_SP)
            base,end,cap=struct.unpack("<3Q",bytes(vm.uc.mem_read(sp+0x30,24)))
            count=(end-base)//8
            assert count==6,(name,"native original image-pyramid slots",count)
            dims=[]
            for k in range(count):
                item=vm.u64(base+8*k)
                descp=vm.u64(item+8)
                dims.append(list(struct.unpack("<II",bytes(vm.uc.mem_read(descp+8,8)))))
            observed["native_pyramid_dimensions"]=dims
            observed["native_original_stages"].append(hex(pc))
        elif pc == 0x3a26e8:
            sp=uc.reg_read(UC_ARM64_REG_SP)
            base,end,cap=struct.unpack("<3Q",bytes(vm.uc.mem_read(sp+0x10,24)))
            assert (base==end==cap==0) or (base>0 and base<=end<=cap and (end-base)%12==0)
            n=(end-base)//12
            assert n<=50000,(name,n)
            observed["native_detector_level_counts"].append(n)
        elif pc == 0x3a2708:
            converter_target["ptr"]=uc.reg_read(UC_ARM64_REG_X4)
        elif pc == 0x3a270c:
            ptr=converter_target["ptr"]
            assert ptr
            base,end,cap=struct.unpack("<3Q",bytes(vm.uc.mem_read(ptr,24)))
            assert (base==end==cap==0) or (base>0 and base<=end<=cap and (end-base)%64==0)
            n=(end-base)//64
            assert n<50000
            features=[]
            for k in range(n):
                raw=bytes(vm.uc.mem_read(base+64*k,64))
                db,de,dc=struct.unpack("<3Q",raw[40:64])
                assert db and de-db==64 and dc>=de
                features.append({
                    "xy_bits":list(struct.unpack("<2I",raw[8:16])),
                    "direction_bits":list(struct.unpack("<2I",raw[16:24])),
                    "descriptor":list(bytes(vm.uc.mem_read(db,64)))
                })
            observed["native_converter_features"].append({
                "level":len(observed["native_converter_features"]),
                "count":n,"features":features
            })
        elif pc == 0x3a2784:
            observed["native_extractor_scheduler_done"]=True
            observed["native_original_stages"].append(hex(pc))
        elif pc == 0x11d9cc:
            if second_addimage["active"]:
                second_addimage["reached_second_wrapper_return"]=True
                second_addimage["original_return_callsite"]="0x11d9cc"
                second_addimage["original_wrapper_return_w0"]=uc.reg_read(UC_ARM64_REG_W0)
                second_addimage["native_wrapper_args"] = dict(
                    observed["original_feature_wrapper_args"])
                second_addimage["original_detector_level_counts"] = observed[
                    "native_detector_level_counts"][3:]
                second_addimage["original_converter_features"] = observed[
                    "native_converter_features"][3:]
                assert len(second_addimage["original_converter_features"])==3
                second_addimage["original_sorted_output"]=capture_original_caller_output(
                    vm, observed["original_feature_wrapper_args"]["x4"],
                    second_addimage["original_converter_features"], processor
                )
                # Read the original estimator's *own* growable feature-
                # record pointer vector, after the second native AddImage.
                b,e,c=struct.unpack("<3Q",bytes(vm.uc.mem_read(estimator+0x98,24)))
                assert b and e==b+16 and e<=c,(name,"second AddImage original native record owner",b,e,c)
                owners=[vm.u64(b+8*i) for i in range(2)]
                assert owners[0]!=owners[1] and all(owners),owners
                second_addimage["original_owner_ptrs"]=owners
                second_addimage["original_owner_vector_words"]=[b,e,c]
                second_addimage["original_native_stages"] = observed[
                    "native_original_stages"][-8:]
                second_addimage["original_feature_provider_appends"]=[
                    first_count["append"],second_count["append"]]
                second_addimage["original_provider_counts"]=[
                    first_count["value"],second_count["value"]]
                second_addimage["original_rosette_camera_vectors"]=[
                    list(struct.unpack("<3Q",bytes(vm.uc.mem_read(child+0x28,24))))
                    for child in rosettes
                ]
                second_addimage["original_rosette_pose_vectors"]=[
                    list(struct.unpack("<3Q",bytes(vm.uc.mem_read(child+0x10,24))))
                    for child in rosettes
                ]
                for child in rosettes:
                    cb,ce,cc=struct.unpack("<3Q",bytes(vm.uc.mem_read(child+0x28,24)))
                    pb,pe,pcap=struct.unpack("<3Q",bytes(vm.uc.mem_read(child+0x10,24)))
                    assert ce-cb==16 and pe-pb==72,(name,"native second camera/pose not appended",ce-cb,pe-pb)
                second_addimage["index0_1_rosette_camera_words"]=[
                    [words(vm,vm.u64(
                        struct.unpack("<Q",bytes(vm.uc.mem_read(child+0x28,8)))[0]
                        +i*8))
                     for i in range(2)]
                    for child in rosettes
                ]
                # Checkpoint257 continues from this exact original return
                # with untouched ARM64 register/stack state; the callsite
                # is OBSERVED, not replaced with an artificial direct call.
                return
            # This instruction is the callsite return from the original
            # feature wrapper 0x126188 reached at 0x11d9c8, after full
            # original extractor/descriptor converter cleanup. Stop
            # *before* the next original matcher/registration operation.
            assert observed.get("native_extractor_scheduler_done")
            observed["terminated_at"]="0x11d9cc"
            observed["native_addimage_wrapper_return"]=True
            observed["native_original_stages"].append(hex(pc))
            p=processor+0x170
            observed["extractor_return_feature_vector_words64"]=list(
                struct.unpack("<3Q",bytes(vm.uc.mem_read(p,24))))
            observed["feature_record_owner_words64"]=list(struct.unpack(
                "<6Q",bytes(vm.uc.mem_read(estimator+0x90,0x30))))
            observed["native_retained_feature_state"] = capture_retained_feature_state(
                vm, processor, estimator, observed["feature_malloc_ptr"]
            )
            observed["native_original_matcher_output"] = capture_original_caller_output(
                vm, observed["original_feature_wrapper_args"]["x4"],
                observed["native_converter_features"], processor
            )
            observed["original_wrapper_return_w0"]=uc.reg_read(UC_ARM64_REG_W0)
            uc.reg_write(UC_ARM64_REG_PC,vm.ns["RET"])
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
    def observe_original_tree_field_write(uc,access,address,size,value,_):
        # Native writes only; preserve source-backed initialization.
        writes=observed.setdefault("original_ctor_tree_owner_writes",[])
        if len(writes)<80:
            writes.append({
                "pc":hex(uc.reg_read(UC_ARM64_REG_PC)),
                "address":hex(address),"size":size,
                "value_u64":value & ((1<<64)-1),
                "previous_words":list(struct.unpack(
                    "<4Q",bytes(uc.mem_read(estimator+0xd8,32))))
            })
    observed["original_ctor_tree_owner_writes"]=[]
    vm.uc.hook_add(UC_HOOK_MEM_WRITE,observe_original_tree_field_write,
                   begin=estimator+0xd8,end=estimator+0xf7)
    vm.uc.hook_add(UC_HOOK_CODE, native_hook)
    vm.uc.hook_add(UC_HOOK_MEM_WRITE,watch_pair_matrix_stack_write)
    vm.uc.hook_add(UC_HOOK_CODE, trace_width_branch)

    # The native AddImage prefix reads only estimator+0x78/+0x88,
    # input camera x3, and index-provider vcall; x1/x2/x4 are saved,
    # but not dereferenced before the bounded stop.
    try:
        uc=vm.uc
        uc.reg_write(UC_ARM64_REG_SP,vm.ns["STACK"]+0xf000)
        uc.reg_write(UC_ARM64_REG_X30,vm.ns["RET"])
        args=(estimator,image,0,camera,pose)
        for reg,arg in zip((UC_ARM64_REG_X0,UC_ARM64_REG_X1,
            UC_ARM64_REG_X2,UC_ARM64_REG_X3,UC_ARM64_REG_X4),args):
            uc.reg_write(reg,arg)
        for chunk in range(12):
            pc=0x11d570 if chunk==0 else uc.reg_read(UC_ARM64_REG_PC)
            uc.emu_start(pc,vm.ns["RET"],count=10_000_000)
            if uc.reg_read(UC_ARM64_REG_PC)==vm.ns["RET"]:
                observed["native_instruction_chunks"]=chunk+1
                break
        else:
            raise RuntimeError("original AddImage original feature wrapper return >120M instructions")
        assert not vm.state["bad"],vm.state["bad"]
    except Exception:
        print("FAILED CASE:", name, "OBSERVED:", observed, "TRACE:", trace[-150:],
            "ORIGINAL SOURCE WORDS:", original,
            "VM_BAD:",vm.state["bad"][-8:],
            "VM_TAIL:",vm.state["tail_log"][-40:],file=__import__("sys").stderr)
        raise
    assert observed.get("terminated_at") == "0x11d9cc", observed
    assert observed.get("native_addimage_wrapper_return")
    assert observed.get("native_extractor_scheduler_done")
    state = observed["native_retained_feature_state"]
    assert state["outer"]["record_count"] == 1, (name, "original retained level records", state["outer"])
    assert len(state["records"][0]["opaque_subrecords"]) == 3
    assert state["owner_first_record_ptr"] == observed["feature_malloc_ptr"]
    output=observed["native_original_matcher_output"]
    assert output["outer"]["byte_count"] == 3*48
    assert len(output["levels"]) == 3
    for level in output["levels"]:
        assert level["output_feature_vector"]["classification"] in ("bounded","empty")
        assert level["output_bin_boundary_vector"]["classification"] in ("bounded","empty")
    assert len(observed["native_detector_level_counts"])==3,observed
    assert len(observed["native_converter_features"])==3,observed
    assert observed["native_pyramid_dimensions"][0]==list(decoded_size)
    assert [x["count"] for x in observed["native_converter_features"]]==(
        [9,0,0] if decoded_size==(96,72) else [47,0,0]
    ),observed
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
    observed["rosette_stored_pose_bits"] = []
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
        pose_bits = list(struct.unpack("<9I", bytes(vm.uc.mem_read(pbegin,36))))
        observed["rosette_stored_pose_bits"].append(pose_bits)
        assert pose_bits == observed["supplied_pose_bits"], (name, "rosette pose copy differs", pose_bits)
    assert observed["feature_provider_appends"] == [1,1]
    # The original feature mapper calls imported hypotf once per converted
    # feature. Nonzero finite rays are required for meaningful spherical keys.
    expected_features = sum(v["count"] for v in observed["native_converter_features"])
    assert len(original_hypotf_calls) == expected_features, (
        name, "feature-to-ray call count", len(original_hypotf_calls), expected_features)
    assert all(math.isfinite(mod.value(v[2])) and mod.value(v[2]) > 0.0
               for v in original_hypotf_calls), (
        name, "invalid or zero-length original world ray", original_hypotf_calls[:10])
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
    # Bounded original native descriptor matcher, with the SAME native
    # caller-owned sorted feature vector on both sides. This is a
    # deterministic identical-input probe, NOT a real two-frame result.
    # Original ARM64 ABI 0x1263f0:
    #   x0=processor x1=level-vector-A x2=level-vector-B
    #   x3=StandardRosette x4=image index A x5=index B x6=output
    # The existing VM.call wrapper sets only x0..x5, so set x6 first.
    matcher_output = vm.alloc(0x18)
    vm.uc.mem_write(matcher_output, bytes(24))
    from unicorn.arm64_const import UC_ARM64_REG_X6
    vm.uc.reg_write(UC_ARM64_REG_X6, matcher_output)
    try:
        native_return = vm.call(
            0x1263f0, processor,
            observed["original_feature_wrapper_args"]["x4"],
            observed["original_feature_wrapper_args"]["x4"],
            rosettes[0], 0, 0,
        )
        begin, end, capacity = struct.unpack(
            "<3Q", bytes(vm.uc.mem_read(matcher_output, 24))
        )
        assert (begin == end == capacity == 0) or (
            begin > 0 and begin <= end <= capacity and end-begin <= 65536
            and (end-begin) % 20 == 0
        ), (name, "invalid original matcher output vector", begin, end, capacity)
        count=(end-begin)//20
        raw=bytes(vm.uc.mem_read(begin,end-begin)) if count else b""
        observed["native_identical_input_match"] = {
            "call": "0x1263f0", "kind": "identical_native_extracted_first_frame",
            "native_return_x0": native_return,
            "output_begin": begin, "output_end": end,
            "output_capacity": capacity,
            "record_stride_bytes": 20,
            "record_count": count,
            "record_bytes_hex": raw.hex(),
            "record_words_u32": [
                list(struct.unpack("<5I",raw[i*20:(i+1)*20]))
                for i in range(count)
            ]
        }
        print("CHECKPOINT276_ORIGINAL_MATCHER_COMPLETED",name,
              "matches", count, "original_return", native_return,
              flush=True)
    except Exception as exc:
        observed["native_identical_input_match"] = {
            "call": "0x1263f0", "kind": "identical_native_extracted_first_frame",
            "error_type": type(exc).__name__,
            "error": str(exc)[:1500],
            "fault_pc": hex(vm.uc.reg_read(UC_ARM64_REG_PC)),
            "vm_bad_tail": vm.state["bad"][-4:],
            "vm_log_tail": vm.state["tail_log"][-10:]
        }
        print("CHECKPOINT276_NATIVE_MATCHER_ERROR", name,
              json.dumps(observed["native_identical_input_match"]),
              file=__import__("sys").stderr, flush=True)
    # Run the complete original native 0x126188 wrapper again in the
    # SAME emulator/processor, with a distinct byte-backed image.
    # This is a real second extraction: all FAST detector, native rotated
    # 64-byte descriptor, native camera ray, native sort/bin work executes.
    # We still reuse the identity-pose rosette/index 0, NOT claiming
    # the estimator's multi-camera AddImage registration or refit path.
    second_pixels=bytearray([0xee]*(stride*h))
    for py in range(h):
        for px in range(w):
            second_pixels[py*stride+px]=pixel_at(px+1,py)
    assert second_pixels != pixels, (name, "second source not distinct")
    second_pixel_buffer=vm.alloc(len(second_pixels))
    vm.uc.mem_write(second_pixel_buffer,bytes(second_pixels))
    second_descriptor=vm.alloc(0x50)
    vm.uc.mem_write(second_descriptor,vm.ns["desc"](
        second_pixel_buffer,w,h,stride,1
    ))
    vm.uc.mem_write(second_descriptor+0x10,struct.pack("<I",1))
    vm.uc.mem_write(second_descriptor+0x18,struct.pack("<I",8))
    second_image=vm.alloc(0x30)
    vm.uc.mem_write(second_image+8,struct.pack("<Q",second_descriptor))
    second_output=vm.alloc(24)
    vm.uc.mem_write(second_output,bytes(24))
    observed["second_synthetic_pixels"]={
        "pattern":"original pixel_at(x+1,y), full-width changed source",
        "shape":[w,h],"stride":stride,
        "checksum_u64":sum((i+1)*p for i,p in enumerate(second_pixels))&0xffffffffffffffff,
        "distinct_from_first":second_pixels!=pixels
    }

    # Actual original first-time AddImage first-frame converter records
    # remain immutable in the caller's retained output while the second
    # wrapper rebuilds its own 3-level feature output.
    first_output=observed["original_feature_wrapper_args"]["x4"]
    original_counts=observed["native_detector_level_counts"][:]
    original_conversion=observed["native_converter_features"][:]
    first_payload=observed["native_original_matcher_output"]
    assert first_payload["outer"]["byte_count"]==3*48

    from unicorn.arm64_const import UC_ARM64_REG_SP as SPREG
    from unicorn.arm64_const import UC_ARM64_REG_X30 as LRREG
    uc=vm.uc
    uc.reg_write(SPREG,vm.ns["STACK"]+0xf000)
    uc.reg_write(LRREG,vm.ns["RET"])
    for reg,arg in zip(
        (UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2,
         UC_ARM64_REG_X3, UC_ARM64_REG_X4),
        (processor,second_image,rosettes[0],0,second_output)
    ):
        uc.reg_write(reg,arg)
    second_done=False
    for chunk in range(20):
        at=0x126188 if chunk==0 else uc.reg_read(UC_ARM64_REG_PC)
        uc.emu_start(at,vm.ns["RET"],count=10_000_000)
        if uc.reg_read(UC_ARM64_REG_PC)==vm.ns["RET"]:
            second_done=True
            observed["second_original_feature_wrapper_chunks"]=chunk+1
            break
    assert second_done, (name,"second original 0x126188 exceeded 200M instructions",
                         hex(uc.reg_read(UC_ARM64_REG_PC)))
    assert not vm.state["bad"],(name,"VM first/second native extractor fault",vm.state["bad"][-5:])
    second_converted=observed["native_converter_features"][3:]
    second_detector=observed["native_detector_level_counts"][3:]
    assert len(second_converted)==3 and len(second_detector)==3, (
        name,second_detector,[x["count"] for x in second_converted])
    second_payload=capture_original_caller_output(
        vm,second_output,second_converted,processor
    )
    assert second_payload["outer"]["byte_count"]==3*48
    observed["native_second_frame"]={
        "source_index":0,"independent_pixel_buffer":second_pixel_buffer,
        "original_wrapper":"0x126188",
        "original_detector_level_counts":second_detector,
        "original_converter_features":second_converted,
        "original_matcher_output":second_payload,
    }
    # Restore initial AddImage observations for existing checkpoint251
    # integrity validator; second source results are stored separately.
    observed["native_detector_level_counts"]=original_counts
    observed["native_converter_features"]=original_conversion
    assert observed["native_original_matcher_output"]==first_payload
    assert first_output!=second_output

    # Native per-level 0x126614 direction/SSD acceptance on two
    # genuinely distinct source images; both source/target vectors
    # are original output, never fabricated or manually reordered.
    # Bounded record decoding preserves all 5 f32 bit-words.
    def matcher_call(source, target, source_tag, target_tag):
        out=vm.alloc(24)
        vm.uc.mem_write(out,bytes(24))
        uc.reg_write(UC_ARM64_REG_X6,out)
        result=vm.call(0x1263f0,processor,source,target,rosettes[0],0,0)
        b,e,c=struct.unpack("<3Q",bytes(vm.uc.mem_read(out,24)))
        assert (b==e==c==0) or (b>0 and b<=e<=c and e-b<=65536
                               and (e-b)%20==0),(source_tag,target_tag,b,e,c)
        raw=bytes(vm.uc.mem_read(b,e-b)) if e>b else b""
        records=[list(struct.unpack("<5I",raw[k:k+20]))
                 for k in range(0,len(raw),20)]
        source_features=(
            first_payload if source_tag=="original" else second_payload
        )["levels"][0].get("decoded_stride64_features",[])
        target_features=(
            first_payload if target_tag=="original" else second_payload
        )["levels"][0].get("decoded_stride64_features",[])
        a_coords={tuple(f["xy_bits"]) for f in source_features}
        b_coords={tuple(f["xy_bits"]) for f in target_features}
        for k,v in enumerate(records):
            assert tuple(v[0:2]) in a_coords,(source_tag,target_tag,k,"source coordinate not native")
            assert tuple(v[2:4]) in b_coords,(source_tag,target_tag,k,"target coordinate not native")
            assert math.isfinite(mod.value(v[4])) and mod.value(v[4])>=0,(
                source_tag,target_tag,k,"invalid native SSD")
        assert len(records)<=len(source_features)
        return {
            "source":source_tag,"target":target_tag,
            "original_native_matcher":"0x1263f0",
            "original_return_x0":result,
            "record_stride_bytes":20,
            "count":len(records),"records_u32":records,
            "source_native_feature_count":len(source_features),
            "target_native_feature_count":len(target_features),
            "coordinates_verified_against_original_native_vectors":True
        }

    observed["native_distinct_frame_matches"]=[
        matcher_call(first_output,second_output,"original","shifted_x_plus_1"),
        matcher_call(second_output,first_output,"shifted_x_plus_1","original")
    ]
    print("CHECKPOINT276_ORIGINAL_DISTINCT_IMAGE_MATCHES",name,
          [(x["source"],x["target"],x["count"])
           for x in observed["native_distinct_frame_matches"]],
          flush=True)
    # Checkpoint256: invoke the actual ORIGINAL AlignmentEstimator::AddImage
    # entry a SECOND time, with the *same estimator* and its retained
    # original feature-owner/bitset state, but a second byte-backed image.
    # Unlike checkpoint255, do not manually append the second camera:
    # both original StandardRosette objects must be updated organically
    # by the second AddImage path and assert two valid provider counts.
    assert first_count["value"]==second_count["value"]==1
    before_owner=struct.unpack("<3Q",bytes(vm.uc.mem_read(estimator+0x98,24)))
    assert before_owner[1]-before_owner[0]==8
    second_addimage["initial_original_owner_vector"]=list(before_owner)
    # The old checkpoint251 output validator still expects the *first*
    # AddImage snapshot at the top level. Keep original first observations
    # immutable while the second original native call collects its own
    # callback lists in native_second_actual_addimage.
    import copy
    first_observations={
        key:copy.deepcopy(observed[key])
        for key in (
            "native_detector_level_counts","native_converter_features",
            "original_feature_wrapper_args","original_extractor_entry_args",
            "after_native_feature_insert","native_pyramid_dimensions"
        )
    }
    second_addimage["active"]=True
    uc.reg_write(UC_ARM64_REG_SP,vm.ns["STACK"]+0xf000)
    uc.reg_write(UC_ARM64_REG_X30,vm.ns["RET"])
    for reg,arg in zip(
        (UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
         UC_ARM64_REG_X3,UC_ARM64_REG_X4),
        (estimator,second_image,0,camera,pose)
    ):
        uc.reg_write(reg,arg)
    for chunk in range(24):
        pc=0x11d570 if chunk==0 else uc.reg_read(UC_ARM64_REG_PC)
        try:
            uc.emu_start(pc,vm.ns["RET"],count=10_000_000)
        except Exception as error:
            second_addimage["failure"]={
                "type":type(error).__name__,"message":str(error)[:1000],
                "fault_pc":hex(uc.reg_read(UC_ARM64_REG_PC)),
                "bad":vm.state.get("bad",[])[-5:],
                "tail":vm.state.get("tail_log",[])[-18:]
            }
            raise RuntimeError(
                "native original second AddImage incomplete "+
                json.dumps(second_addimage["failure"],default=str)
            ) from error
        if uc.reg_read(UC_ARM64_REG_PC)==vm.ns["RET"]:
            second_addimage["native_instruction_chunks"]=chunk+1
            break
    else:
        raise RuntimeError("native original second AddImage >240M instructions")
    second_addimage["active"]=False
    second_addimage["checkpoint371_natural_pair_provenance"]=source_pair_provenance
    assert second_addimage["reached_second_wrapper_return"], (
        name,"second AddImage did not reach native feature-wrapper return",
        hex(uc.reg_read(UC_ARM64_REG_PC)))
    assert second_addimage.get("post_extractor_registration_boundary"),(
        name,"original AddImage did not reach bounded registration decision",
        second_addimage)
    assert second_addimage["post_extractor_registration_boundary"]["pc"]=="0x11db88",(
        name,"original AddImage did not enter high-level matcher",
        second_addimage["post_extractor_registration_boundary"])
    assert "original_high_level_matcher_raw_records" in second_addimage,(
        name,"original high-level matcher did not reach native match return")
    native_matches=second_addimage["original_high_level_matcher_raw_records"][
        "original_raw_match_records_u32"]
    reference=observed["native_distinct_frame_matches"][0]["records_u32"]
    assert native_matches==reference,(
        name,"original 0x120600 did not preserve first->shifted native 20-byte records",
        len(native_matches),len(reference))
    assert len(native_matches) in (5,25),(name,len(native_matches))
    threshold=second_addimage.get("original_native_robust_threshold_branch")
    assert threshold,(name,"original native raw-count branch not reached")
    assert threshold["original_match_count"]==len(native_matches)
    assert threshold["original_minimum_raw_matches"]==7
    assert threshold["branch"]==(
        "below_minimum_native_matches" if len(native_matches)<7
        else "at_or_above_minimum_native_matches")
    if len(native_matches)>=7:
        assert second_addimage["original_robust_estimator_input_boundary"][
            "original_native_robust_entry"]=="0x30f860"
        entry=second_addimage.get("native_robust_estimator_original_entry")
        assert entry,(name,"original native robust estimator entry not reached")
        source=second_addimage["original_robust_estimator_input_boundary"][
            "original_robust_estimator_args"]
        for reg in ("x0","x1","x2","w3","x4","x5","x6"):
            assert entry[reg]==source[reg],(name,reg,entry,source)
        sample=second_addimage.get("native_original_first_sampling_instruction")
        assert sample and sample["pc"] in ("0x30fd54","0x3fbf30"),(
            name,"native original RANSAC did not reach first sample",sample)
        assert sample["original_robust_estimator_entry_seen"]
        assert sample["rand_consumed"]
        chosen=second_addimage.get("native_original_controlled_pair")
        assert chosen,(name,"original sampler pair boundary not reached")
        assert chosen["pc"]=="0x30fde8"
        assert [chosen["selected_first_index_w23"],chosen["selected_second_index_w8"]]==[0,24]
        assert len(chosen["controlled_draws"])==2
        assert [x["returned_w0"] for x in chosen["controlled_draws"]]==[0,24]
        assert chosen["actual_android_rand_values_unknown"]
        svd=second_addimage.get("native_original_two_pair_svd_entry")
        assert svd,(name,"original ARM64 two-pair SVD call boundary not reached")
        assert svd["pc"]=="0x31082c" and svd["selected_pair"]==[0,24]
        assert svd["input_from_original_two_pair_sampler"]
        assert svd["native_svd_executed"] is True
        returned=svd["native_original_svd_return"]
        assert returned["pc"]==returned["expected_return_pc"]
        assert returned["pc"]==hex(svd["registers"]["x30"])
        assert returned["x0_output_48_bytes_hex"] is not None
        assert returned["x1_after_96_bytes_hex"] is not None
        assert not returned["native_ransac_score_executed"]
        assert not returned["native_refit_executed"]
        assert svd["native_ransac_score_executed"] is False
        assert svd["native_refit_executed"] is False
        assert svd["registers"]["x0"]!=0 and svd["registers"]["x1"]!=0
        assert svd["x0_48_bytes_hex"] is not None
        assert svd["x1_96_bytes_hex"] is not None
        candidate=second_addimage.get("native_original_candidate_boundary")
        assert candidate,(name,"original candidate determinant gate not reached")
        assert candidate["pc"] in ("0x3100c4","0x3103dc")
        assert candidate["native_svd_return_pc"]==hex(svd["registers"]["x30"])
        assert candidate["selected_pair"]==[0,24]
        assert not candidate["native_support_scoring_executed"]
        assert not candidate["native_refit_executed"]
        if candidate["candidate_determinant_gate_accepted"]:
            assert candidate["pc"]=="0x3100c4"
            assert len(candidate["candidate_matrix_f32_u32"])==9
            assert all(math.isfinite(v) for v in candidate["candidate_matrix_f32"])
            gate=second_addimage.get("native_original_sampled_pair_gate")
            assert gate and gate["pc"]=="0x3101c4",gate
            assert gate["controlled_pair"]==[0,24]
            first=second_addimage.get("native_original_first_trial_complete")
            assert first and first["pc"]=="0x3103d8",first
            assert first["native_sample_gate_passed"]==gate["both_sampled_pairs_passed"]
            assert first["other_rng_draws_consumed"]==0
            assert first["native_trial_counter_before_increment_w21"]==0
            assert not first["native_refit_executed"]
            if gate["both_sampled_pairs_passed"]:
                score=second_addimage.get("native_original_first_trial_support")
                assert score and score["pc"]=="0x31039c",score
                assert first["native_score_completed"]
                assert first["native_accepted_support_count"]==score["native_support_count_w20"]
                assert 0<=score["native_support_count_w20"]<=25
                assert first["native_best_count_w28_after_trial"]>=score["native_previous_best_w28"]
                assert first["native_best_count_w28_after_trial"]>=0
            else:
                assert "native_original_first_trial_support" not in second_addimage
                assert not first["native_score_completed"]
            loop=second_addimage.get("native_original_loop_decision")
            assert loop,(name,"original first-trial branch not observed")
            assert loop["result"] in (
                "second_trial_requested","first_trial_satisfied_loop_exit")
            assert loop["native_original_loop_header"]["pc"]=="0x3103dc"
            assert loop["native_original_loop_header"]["completed_trial_count_w21"]==1
            assert loop["native_original_loop_header"]["best_support_w28"]==25
            counts=second_addimage.get("native_original_trial_counts",[])
            assert len(counts)==550,(name,"native trial count",len(counts))
            assert [x["trial_index"] for x in counts]==list(range(550))
            assert all(x["best_support"]==25 for x in counts)
            assert counts[-1]["random_draws_so_far"]==1100
            post=second_addimage.get("native_original_post_loop_entry")
            assert post and post["pc"]=="0x310418",post
            assert post["native_completed_trials_w21"]==550
            assert post["native_best_support_w28"]==25
            assert post["original_random_draw_count"]==1100
            assert "native_original_refit_svd_entry" in second_addimage,(
                name,"native 550-trial refit SVD missing")
            refit=second_addimage["native_original_refit_svd_entry"]
            assert refit["native_refit_svd_executed"] is True
            returned=refit["original_native_refit_svd_return"]
            assert returned["pc"]==hex(refit["registers"]["x30"])
            assert returned["original_native_550_trials"]==550
            assert returned["native_svd_status_u32"]==0
            assert len(returned["native_svd_factors_21_u32"])==21
            assert returned["original_refit_input_x1_after_36_bytes_hex"]==(
                refit["original_refit_input_x1_36_bytes_hex"])
            final=second_addimage.get("native_original_full_refit_result")
            assert final,(name,"genuine full refit function did not return")
            assert final["pc"]==second_addimage["native_original_refit_call"][
                "original_return_pc"]
            assert final["native_return_w0"]==1
            assert len(final["rotation_output_9_u32"])==9
            assert all(math.isfinite(x) for x in final["rotation_output_9_f32"])
            robust=second_addimage.get("native_original_robust_return_boundary")
            assert robust,(name,"native robust estimator did not return")
            assert robust["pc"]==robust["expected_native_robust_return_pc"]
            assert robust["native_robust_entry_sp"]==robust["native_robust_return_sp"]
            assert robust["native_trials"]==550
            assert robust["native_matches"]==25
            assert robust["native_refit_output_9_u32"]==final["rotation_output_9_u32"]
            higher=second_addimage.get("native_original_highlevel_return")
            assert higher,(name,"original high-level matcher did not return")
            assert higher["pc"]==higher["expected_return_pc"]
            assert higher["entry_sp"]==higher["return_sp"]
            assert higher["native_robust_return_w0"]==1
            assert higher["original_AddImage_registration_graph_unexecuted"]
            directed=second_addimage.get("native_original_bidirectional_pair_links")
            assert directed,(name,"two native directed pair link calls not both executed")
            assert directed["pc"]=="0x11dbb8"
            assert directed["native_matcher_success_flag"]==1
            assert directed["native_pair_success_flag_w28"]==1
            assert directed["first_call"]["original_callee"]=="0x122dbc"
            assert directed["second_call"]["original_callee"]=="0x122dbc"
            assert directed["first_owner_128_after_hex"] is not None
            assert directed["second_owner_128_after_hex"] is not None
            postlink=second_addimage.get("native_original_postlink_tree_boundary")
            if postlink is None:
                diagnostic=second_addimage.get("native_original_sentinel_diagnostic")
                assert diagnostic,(name,"no native tree exit or mismatch")
                assert diagnostic["pc"]=="0x11dc84"
                assert not diagnostic["head_equal_to_ctor_inline"]
                assert not diagnostic["original_deref_executed"]
                assert "field_writes" in diagnostic
            else:
                assert postlink,(name,"original post-link AddImage tree boundary not reached")
                assert postlink["pc"] in ("0x11dccc","0x11dd00")
                assert postlink["original_full_addimage_return_not_executed"]
                assert postlink["native_addimage_candidates_exhausted"]
                ctor=observed["native_original_constructor_tree_sentinel"]
                assert ctor["constructor_instructions_replayed"]
                pre=second_addimage["native_original_pre_tree_dereference"]
                assert pre["pc"]=="0x11dc84"
                assert pre["original_dynamic_tree_head_e0"]==(
                    pre["original_dynamic_tree_head_e8"])
                assert pre["original_dynamic_tree_head_e0"]!=estimator+0xe8
                assert pre["native_original_tree_counter_f0"]>=1
                assert pre["original_0x11dc84_and_0x11dc88_not_skipped"]
                assert postlink["original_first_node"]["native_neighbor_ptr"]==(
                    directed["first_call"]["owner_b_ptr"])
                assert postlink["original_second_node"]["native_neighbor_ptr"]==(
                    directed["first_call"]["owner_a_ptr"])
                assert postlink["original_full_addimage_return_not_executed"]
                for label in ("first_original_neighbor_element",
                              "second_original_neighbor_element"):
                    element=directed[label]
                    assert element["native_element_count"]==1
                    assert len(element["original_element_8_bytes_hex"])==16
                    assert len(element["original_element_two_u32_le"])==2
    else:
        assert "original_robust_estimator_input_boundary" not in second_addimage
    second_addimage["original_registration_gate_host_libm_calls"]=gate_libm_calls
    second_addimage["original_native_mutex_dispatcher"]="0x3fc6a0"
    second_addimage["original_native_mutex_calls"]=native_mutex_host_calls
    assert second_addimage["original_feature_provider_appends"]==[2,2]
    assert second_addimage["original_provider_counts"]==[2,2]
    assert len(second_addimage["original_owner_ptrs"])==2
    assert second_addimage["original_owner_ptrs"]==[
        second_addimage["original_first_feature_record"],
        second_addimage["original_second_feature_record"]
    ],(name,"original owner slot provenance",second_addimage)
    assert not vm.state["bad"],(name,"invalid VM after second native AddImage",vm.state["bad"])
    # This experiment is the FIRST same-VM original matcher output
    # owner -> original solver residual dispatch probe, using ZERO row
    # copies/injections. The real second matcher itself wrote the
    # 25x28 records to a C++ vector. The probe checks whether its
    # owner still exists as an estimator pair at original +0xf8.
    assert len(original_second_point_row_calls)==25
    assert len(original_matcher_owned_row_vector_progression)==25
    assert original_matcher_owned_25_row_snapshot["source_exactly_25_native_owned_rows"]
    pair_b,pair_e,pair_c=struct.unpack("<3Q",bytes(uc.mem_read(estimator+0xf8,24)))
    owner=int(original_matcher_owned_25_row_snapshot["native_matcher_receiver_ptr"],16)
    source_original_25_row_solver_probe.update({
        "original_same_vm_estimator_pair_header":[hex(pair_b),hex(pair_e),hex(pair_c)],
        "original_matcher_receiver_is_first_estimator_pair":owner==pair_b,
        "original_matcher_native_point_rows_written_without_replay":True,
        "original_25_native_source_rows_expected":25,
        "original_nonempty_28_solver_dispatch_executed":False,
        "original_nonempty_residual_body_executed":False,
        "original_ceres_executed":False,
        "original_point_row_owner_not_host_injected":True,
        "original_estimator_pair_status_u32":None,
        "original_28_native_vector_row_count":None,
        "original_36_native_vector_row_count":None,
    })
    if owner==pair_b and pair_e>=pair_b+128:
        status=struct.unpack("<I",bytes(uc.mem_read(owner+0x40,4)))[0]
        row_b,row_e,row_c=struct.unpack("<3Q",
            bytes(uc.mem_read(owner+0x50,24)))
        other_b,other_e,other_c=struct.unpack("<3Q",
            bytes(uc.mem_read(owner+0x68,24)))
        good28=row_b and row_e>=row_b and (row_e-row_b)%28==0
        good36=(other_b==other_e==other_c==0) or (
            other_b>0 and other_e>=other_b and (other_e-other_b)%36==0)
        n28=(row_e-row_b)//28 if good28 else None
        n36=(other_e-other_b)//36 if good36 else None
        source_original_25_row_solver_probe.update({
            "original_estimator_pair_status_u32":status,
            "original_28_native_vector_row_count":n28,
            "original_36_native_vector_row_count":n36,
            "source_owned_header_bytes_after_second_addimage":
                bytes(uc.mem_read(owner+0x50,48)).hex(),
            "native_row_25_content_still_present": bool(
                n28==25 and bytes(uc.mem_read(row_b,25*28)).hex()==
                original_matcher_owned_25_row_snapshot["native_row_content_all_25_hex"]),
            "original_native_source_pair_eligible_by_original_predicate":
                status<=10 and ((0x6a1>>status)&1)!=0,
        })
        if status in (0,5,7,10) and n28==25 and n36==0 and source_original_25_row_solver_probe[
                "native_row_25_content_still_present"]:
            # The original 0x31701c predicate allows statuses
            # 0/5/7/9/10 (source 0x6a1 mask), not only status5.
            # Status9 has a different 0x128b90 branch and is omitted.
            # Execute the ORIGINAL six-opcode native pair eligibility
            # predicate with X0=the ACTUAL matcher-owned 128-byte pair.
            import unicorn.arm64_const as arm
            saved={
                "x0":uc.reg_read(arm.UC_ARM64_REG_X0),
                "x8":uc.reg_read(arm.UC_ARM64_REG_X8),
                "x9":uc.reg_read(arm.UC_ARM64_REG_X9),
                "x10":uc.reg_read(arm.UC_ARM64_REG_X10),
                "x19":uc.reg_read(arm.UC_ARM64_REG_X19),
                "x21":uc.reg_read(arm.UC_ARM64_REG_X21),
                "x24":uc.reg_read(arm.UC_ARM64_REG_X24),
                "x25":uc.reg_read(arm.UC_ARM64_REG_X25),
                "x28":uc.reg_read(arm.UC_ARM64_REG_X28),
                "x29":uc.reg_read(arm.UC_ARM64_REG_X29),
                "nzcv":uc.reg_read(arm.UC_ARM64_REG_NZCV),
                "pc":uc.reg_read(UC_ARM64_REG_PC),
            }
            uc.reg_write(arm.UC_ARM64_REG_X0,owner)
            eligibility_trace=[]
            def watch_original_pair_status_predicate(native_vm,pc,sz,_):
                if 0x31701c<=pc<=0x317034:
                    eligibility_trace.append(hex(pc))
                if pc==0x317034:
                    # Explicitly stop BEFORE source RET instruction,
                    # after all six original predicate arithmetic ops.
                    native_vm.emu_stop()
            predicate_hook=uc.hook_add(UC_HOOK_CODE,watch_original_pair_status_predicate)
            try:
                uc.emu_start(0x31701c,vm.ns["RET"],count=24)
                assert uc.reg_read(arm.UC_ARM64_REG_W0)==1
                assert eligibility_trace==[
                    "0x31701c","0x317020","0x317024",
                    "0x317028","0x31702c","0x317030","0x317034"
                ],eligibility_trace
                source_original_25_row_solver_probe.update({
                    "original_native_status_eligibility_predicate_executed":True,
                    "original_native_predicate_pc":"0x31701c",
                    "original_native_predicate_return_w0":
                        uc.reg_read(arm.UC_ARM64_REG_W0),
                    "original_native_predicate_pc_trace":eligibility_trace,
                    "original_source_status0_is_solver_eligible":status==0,
                })
            finally:
                uc.hook_del(predicate_hook)
            uc.reg_write(arm.UC_ARM64_REG_X19,owner+0x50)
            uc.reg_write(arm.UC_ARM64_REG_X21,owner)
            uc.reg_write(arm.UC_ARM64_REG_X29,owner+0x68)
            uc.reg_write(arm.UC_ARM64_REG_X28,0)
            original_solver_dispatch_pcs=[]
            dispatch_capture_active=[True]
            def watch_original_solver_dispatch(native_vm,pc,sz,_):
                if not dispatch_capture_active[0]:
                    return
                if 0x128d84<=pc<=0x128da8:
                    original_solver_dispatch_pcs.append(hex(pc))
                if pc==0x128da8:
                    # Stop BEFORE nonempty numeric residual body on
                    # the FIRST bounded stage ONLY. Deactivate for
                    # the subsequent source first-point setup.
                    native_vm.emu_stop()
            hook=uc.hook_add(UC_HOOK_CODE,watch_original_solver_dispatch)
            try:
                uc.emu_start(0x128d84,vm.ns["RET"],count=40)
                assert original_solver_dispatch_pcs==[
                    "0x128d84","0x128d88","0x128d8c","0x128d90",
                    "0x128d94","0x128d98","0x128d9c","0x128da0",
                    "0x128da4","0x128da8"
                ],("original native 25-row solver branch",original_solver_dispatch_pcs)
                assert bytes(uc.mem_read(row_b,25*28)).hex()==(
                    original_matcher_owned_25_row_snapshot["native_row_content_all_25_hex"])
                source_original_25_row_solver_probe.update({
                    "original_nonempty_28_solver_dispatch_executed":True,
                    "original_original_pair_status_unmodified":True,
                    "original_solver_source_branch_target_pc":"0x128da8",
                    "original_exact_source_solver_dispatch_pc_trace":
                        list(original_solver_dispatch_pcs),
                    "original_solver_input_25_rows_created_by_real_matcher":True,
                    "original_solver_branch_manually_initiated_not_natural_ceres":True,
                })
                dispatch_capture_active[0]=False
                # The source 0x128da8 setup is three opcodes:
                #   MOV X25,XZR; MOV X24,XZR; B #0x128e38
                # The target starts first point row's input handling.
                # Stop at original first helper BL 0x128e40, BEFORE
                # executing any unknown model callback or Ceres math.
                first_setup_trace=[]
                def watch_original_first_row_setup(native_vm,pc,sz,_):
                    if pc in (0x128da8,0x128dac,0x128db0,
                              0x128e38,0x128e3c,0x128e40):
                        first_setup_trace.append(hex(pc))
                    if pc==0x128e40:native_vm.emu_stop()
                setup_hook=uc.hook_add(UC_HOOK_CODE,watch_original_first_row_setup)
                try:
                    uc.emu_start(0x128da8,vm.ns["RET"],count=24)
                    assert first_setup_trace==[
                        "0x128da8","0x128dac","0x128db0",
                        "0x128e38","0x128e3c","0x128e40"
                    ],("native original nonempty point setup",first_setup_trace)
                    assert uc.reg_read(arm.UC_ARM64_REG_X28)==row_b
                    assert uc.reg_read(arm.UC_ARM64_REG_X25)==0
                    assert uc.reg_read(arm.UC_ARM64_REG_X24)==0
                    assert bytes(uc.mem_read(row_b,25*28)).hex()==(
                        original_matcher_owned_25_row_snapshot["native_row_content_all_25_hex"])
                    source_original_25_row_solver_probe.update({
                        "original_first_point_residual_setup_executed":True,
                        "original_first_point_residual_source_pcs":first_setup_trace,
                        "original_source_first_helper_call_pc":"0x128e40",
                        "original_source_first_helper_target_pc":"0x129e80",
                        "original_point_record_begin_x28":hex(row_b),
                        "original_first_point_source_28_bytes_hex":
                            bytes(uc.mem_read(row_b,28)).hex(),
                        "original_point_iteration_x24":uc.reg_read(arm.UC_ARM64_REG_X24),
                        "original_point_offset_x25":uc.reg_read(arm.UC_ARM64_REG_X25),
                        "original_first_native_loss_selector_w0":
                            uc.reg_read(arm.UC_ARM64_REG_W0),
                        "original_no_nonempty_body_callback_executed":True,
                        "original_complete_solver_numerical_residuals_executed":False,
                    })
                finally:
                    uc.hook_del(setup_hook)
            finally:
                uc.hook_del(hook)
                uc.reg_write(arm.UC_ARM64_REG_X0,saved["x0"])
                uc.reg_write(arm.UC_ARM64_REG_X8,saved["x8"])
                uc.reg_write(arm.UC_ARM64_REG_X9,saved["x9"])
                uc.reg_write(arm.UC_ARM64_REG_X10,saved["x10"])
                uc.reg_write(arm.UC_ARM64_REG_X19,saved["x19"])
                uc.reg_write(arm.UC_ARM64_REG_X21,saved["x21"])
                uc.reg_write(arm.UC_ARM64_REG_X24,saved["x24"])
                uc.reg_write(arm.UC_ARM64_REG_X25,saved["x25"])
                uc.reg_write(arm.UC_ARM64_REG_X28,saved["x28"])
                uc.reg_write(arm.UC_ARM64_REG_X29,saved["x29"])
                uc.reg_write(arm.UC_ARM64_REG_NZCV,saved["nzcv"])
                uc.reg_write(UC_ARM64_REG_PC,saved["pc"])
    # Standalone original ARM64 loss-factory call with the source-proven
    # selector1 of GlobalFocalLength options+0x20 (checkpoint20).
    # It reuses the same VM but is NOT the automatic BL from 0x128e40.
    original_loss_pointer=vm.call(0x129e80,1)
    assert original_loss_pointer and original_loss_pointer%8==0
    loss_bytes=bytes(vm.uc.mem_read(original_loss_pointer,32))
    checkpoint382_huber_factory.update({
        "source_original_factory_pc":"0x129e80",
        "source_original_loss_selector_test_supplied":1,
        "source_selector1_from_original_options_checkpoint20":True,
        "original_arm64_loss_factory_function_executed":True,
        "original_returned_loss_object_ptr":hex(original_loss_pointer),
        "original_loss_object_32_bytes_hex":loss_bytes.hex(),
        "original_loss_vtable_ptr":hex(
            struct.unpack_from("<Q",loss_bytes,0)[0]),
        "original_loss_double_parameter_bits":
            struct.unpack_from("<Q",loss_bytes,8)[0],
        "original_cost_functor_and_full_ceres_executed":False,
    })
    # Execute the original Ceres HuberLoss Evaluate via its OWN vtable,
    # not the clean-room rho() implementation or any synthetic output.
    # AArch64 C++ ABI: X0=this, D0=squared norm, X1=double[3] output.
    from unicorn.arm64_const import UC_ARM64_REG_D0
    real_vtable=vm.u64(original_loss_pointer)
    assert real_vtable==int(checkpoint382_huber_factory[
        "original_loss_vtable_ptr"],16)
    original_evaluate_pc=vm.u64(real_vtable+0x10)
    assert 0x1000<=original_evaluate_pc<0x3fa000,hex(original_evaluate_pc)
    evaluate_rows=[]
    for squared_norm in (0.0,1.0,1225.0,4900.0,122500.0):
        output=vm.alloc(24)
        vm.uc.mem_write(output,bytes([0xa7])*24)
        vm.uc.reg_write(UC_ARM64_REG_D0,struct.unpack(
            "<Q",struct.pack("<d",squared_norm))[0])
        vm.call(original_evaluate_pc,original_loss_pointer,output)
        measured=struct.unpack("<3d",bytes(vm.uc.mem_read(output,24)))
        root=math.sqrt(squared_norm)
        expected=(
            (squared_norm,1.0,0.0) if squared_norm<=1225.0 else
            (70.0*root-1225.0,35.0/root,-17.5/(squared_norm*root))
        )
        assert all(math.isclose(got,want,rel_tol=1e-12,abs_tol=1e-12)
                   for got,want in zip(measured,expected)),(
            "original native Ceres HuberLoss.evaluate",squared_norm,measured,expected)
        evaluate_rows.append({
            "source_s":squared_norm,
            "original_rho3_f64_bits":list(struct.unpack("<3Q",
                bytes(vm.uc.mem_read(output,24)))),
            "original_evaluate_return_writes_all_three_doubles":True,
        })
    checkpoint385_huber_evaluate.update({
        "original_native_huber_vtable_pc":hex(real_vtable),
        "original_native_huber_evaluate_slot_offset":16,
        "original_native_huber_evaluate_entry_pc":hex(original_evaluate_pc),
        "original_huber_object_from_native_factory":True,
        "native_huber_evaluate_executed":True,
        "original_squared_norms_test_supplied":True,
        "source_original_ceres_optimizer_executed":False,
        "original_evaluations":evaluate_rows,
    })
    observed["checkpoint385_huber_evaluate"]=checkpoint385_huber_evaluate
    observed["checkpoint382_huber_factory"]=checkpoint382_huber_factory
    observed["checkpoint383_third_original_sampler"]=checkpoint383_third_original_sampler
    observed["source_original_25_row_solver_probe"]=source_original_25_row_solver_probe
    observed["original_matcher_owned_25_row_snapshot"]=original_matcher_owned_25_row_snapshot
    observed["original_matcher_owned_row_vector_progression"]=original_matcher_owned_row_vector_progression

    # Run a third ORIGINAL AddImage front-half on the SAME native source
    # estimator and BOTH source-populated rosette providers. The new input
    # has a third independent buffer but repeats the shifted synthetic
    # image pixels. This is not a third unique real camera capture.
    if checkpoint407_alternate_mode:
        # Source-owned byte-backed independent THIRD synthetic image.
        # Same native 128x96 image descriptor, no native memory/branch
        # modification: pixels generated by the established pixel_at
        # function with x+2 instead of prior x+1.
        third_pixels=bytearray([0xee]*(stride*h))
        for py in range(h):
            for px in range(w):
                third_pixels[py*stride+px]=pixel_at(px+2,py)
        third_src=bytes(third_pixels)
        assert third_src!=bytes(second_pixels)
        assert third_src!=bytes(pixels)
    else:
        third_src=bytes(vm.uc.mem_read(second_pixel_buffer,len(second_pixels)))
    third_pixel_buffer=vm.alloc(len(third_src))
    vm.uc.mem_write(third_pixel_buffer,third_src)
    third_desc=vm.alloc(0x50)
    vm.uc.mem_write(third_desc,vm.ns["desc"](
        third_pixel_buffer,w,h,stride,1))
    vm.uc.mem_write(third_desc+0x10,struct.pack("<I",1))
    vm.uc.mem_write(third_desc+0x18,struct.pack("<I",8))
    third_image=vm.alloc(0x30)
    vm.uc.mem_write(third_image+8,struct.pack("<Q",third_desc))
    assert first_count["value"]==second_count["value"]==2
    third_probe["input_image_index_expected"]=2
    third_probe["original_prior_two_image_provider_counts"]=[
        first_count["value"],second_count["value"]]
    third_probe["original_distinct_third_image_buffer"]=third_pixel_buffer not in (
        image_buffer,second_pixel_buffer)
    third_probe["third_pixel_buffer_source"]=(
        "original pixel_at(x+2,y), independent native decoded third image"
        if checkpoint407_alternate_mode else
        "copy of shifted second-frame synthetic bytes")
    third_probe["source_independent_alternate_third_pixel_content"]=(
        checkpoint407_alternate_mode)
    third_probe["source_third_pixel_sha256"]=__import__("hashlib").sha256(
        third_src).hexdigest()
    third_probe["source_second_pixel_sha256"]=__import__("hashlib").sha256(
        bytes(second_pixels)).hexdigest()
    third_probe["source_first_pixel_sha256"]=__import__("hashlib").sha256(
        bytes(pixels)).hexdigest()
    third_probe["source_native_second_pixel_x_offset"]=1
    third_probe["source_native_third_pixel_x_offset"]=(
        2 if checkpoint407_alternate_mode else 1)
    third_probe["source_actual_original_addimage_no_native_branch_patch"]=True
    third_probe["active"]=True
    uc.reg_write(UC_ARM64_REG_SP,vm.ns["STACK"]+0xf000)
    uc.reg_write(UC_ARM64_REG_X30,vm.ns["RET"])
    for reg,arg in zip((UC_ARM64_REG_X0,UC_ARM64_REG_X1,
                        UC_ARM64_REG_X2,UC_ARM64_REG_X3,UC_ARM64_REG_X4),
                       (estimator,third_image,0,camera,pose)):
        uc.reg_write(reg,arg)
    for chunk in range(16):
        at=0x11d570 if chunk==0 else uc.reg_read(UC_ARM64_REG_PC)
        try:
            uc.emu_start(at,vm.ns["RET"],count=10_000_000)
        except Exception as exc:
            third_probe["original_third_execution_error"]={
                "name":type(exc).__name__,"message":str(exc)[:300],
                "native_current_pc":hex(uc.reg_read(UC_ARM64_REG_PC)),
                "third_original_wrapper_return_seen":
                    third_probe["original_third_wrapper_return_seen"],
            }
            # Exploratory third-image stop is a bounded research
            # result, not a reason to misreport incomplete parity.
            break
        if uc.reg_read(UC_ARM64_REG_PC)==vm.ns["RET"]:
            third_probe["native_original_third_chunks"]=chunk+1
            break
    third_probe["active"]=False
    if extend_second_postlink:
        post2=checkpoint403_second_postlink
        # The actual original three-image fixture TAKES the original
        # The bitset-nonzero branch at original 0x11dd64 targets
        # 0x11e014. The genuine constructor BL is 0x11de34 and
        # is not reached for the 3-frame fixture.
        # Inspect this genuine source return instead of forcing a
        # relative-pair constructor that the binary did NOT call.
        if (uc.reg_read(UC_ARM64_REG_PC)==vm.ns["RET"]
                and not third_probe.get("original_third_execution_error")
                and post2.get("source_original_native_exit_branch_pc")=="0x11e014"):
            post2["source_original_endpoint"]="native_original_third_addimage_return"
            post2["source_native_return_sentinel_pc"]=hex(
                uc.reg_read(UC_ARM64_REG_PC))
            post2["source_original_natural_return_verified"]=True
            post2["source_original_pair_constructor_callsite_reached"]=bool(
                post2.get("source_original_pair_constructor_call"))
            checkpoint395_third_postlink["original_source_endpoint"]=(
                "second_postlink_native_return")
    if checkpoint395_third_postlink["original_native_both_reciprocal_links_earlier"] and (
        checkpoint395_third_postlink["original_source_endpoint"] is None
    ):
        # Native third AddImage may return naturally rather than request
        # more graph pairs. Do not infer a reached pair constructor.
        checkpoint395_third_postlink["original_source_endpoint"]=(
            "native_original_return" if (
                uc.reg_read(UC_ARM64_REG_PC)==vm.ns["RET"]
                and not third_probe.get("original_third_execution_error")
            ) else "source_unverified_or_error")
    checkpoint395_third_postlink["native_original_postlink_end_pc"]=hex(
        uc.reg_read(UC_ARM64_REG_PC))
    third_probe["reached_full_original_third_addimage"]=(
        checkpoint395_third_postlink["original_source_endpoint"] in (
            "native_original_return","second_postlink_native_return"))
    if extend_second_matcher:
        assert not third_probe.get("original_third_execution_error"), (
            "original source second matcher execution failed",third_probe.get(
                "original_third_execution_error"))
        expected_second_endpoint=(
            checkpoint395_third_postlink["original_source_endpoint"]
            if extend_second_postlink
            else ("second_matcher_reciprocal_links" if extend_second_graph
                else ("second_matcher_robust_return" if extend_second_robust
                      else "second_matcher_descriptor_boundary")))
        assert checkpoint395_third_postlink["original_source_endpoint"]==expected_second_endpoint, (
            "source-original second frontier not reached",
            checkpoint395_third_postlink["original_source_endpoint"],expected_second_endpoint)
        if extend_second_postlink:
            post2=checkpoint403_second_postlink
            assert post2["source_original_second_postlink_active"]
            assert post2["source_native_all_three_graph_pair_links_executed"]
            assert post2["native_source_postlink_trace"], (
                "source second postlink did not execute any selected PCs")
            assert post2["source_original_endpoint"]==(
                "native_original_third_addimage_return"), (
                "source native postlink did not finish through 0x11e014",
                post2["source_original_endpoint"],post2["native_source_postlink_trace"])
            assert (checkpoint395_third_postlink["original_source_endpoint"]
                =="second_postlink_native_return")
            assert post2["source_original_native_exit_branch_pc"]=="0x11e014"
            assert post2["source_original_natural_return_verified"]
            assert post2["source_original_second_tree_candidate_stage_reached"]
            assert post2["source_original_second_postlink_guard_reached"]
            assert post2["source_original_pair_constructor_callsite_reached"]==False
            assert not post2.get("source_original_pair_constructor_call")
            assert post2["native_source_postlink_trace"][-1]["source_pc"]=="0x11e014"

        if extend_second_robust:
            assert checkpoint399_second_robust["source_native_full_550_trials_executed"]
            assert checkpoint399_second_robust["source_native_robust_return_pc"]=="0x120918"
            assert checkpoint399_second_robust["source_original_stop_before_second_point_rows"] == (not extend_second_graph)
            assert not checkpoint399_second_robust["active"]
            if extend_second_graph:
                g=checkpoint401_second_source_graph
                assert g["second_native_highlevel_return_reached"]
                assert g["original_second_first_link_executed"]
                assert g["original_second_second_link_executed"]
                assert g["source_second_reciprocal_delta_verified"]
                assert g["native_second_pair_image_indices_i32"]==[1,2]
        assert checkpoint395_third_postlink[
            "source_original_next_highlevel_matcher_call"]["source_next_matcher_body_executed"]
        assert not checkpoint395_third_postlink["original_native_next_matcher_not_executed"]
    observed["checkpoint395_third_postlink"]=checkpoint395_third_postlink
    observed["checkpoint397_second_matcher_descriptor"]=(
        checkpoint395_third_postlink.get("source_original_second_matcher_descriptor",{}))
    if extend_second_robust:
        observed["checkpoint399_second_robust"]=dict(checkpoint399_second_robust)
    if extend_second_graph:
        observed["checkpoint401_second_source_graph"]=dict(checkpoint401_second_source_graph)
    if extend_second_postlink:
        observed["checkpoint403_second_postlink"]=dict(checkpoint403_second_postlink)
    third_probe["original_third_source_index2_input_no_host_branch_patches"]=True
    third_probe["original_third_matcher_body_or_ransac_executed"]=bool(
        third_probe.get("original_third_descriptor_matcher_executed",False))
    third_probe["original_third_ransac_executed"]=bool(
        checkpoint388_third_native_full["source_third_trials"])
    observed["checkpoint393_third_source_graph"]=checkpoint393_third_source_graph
    observed["checkpoint391_third_matcher_owned"]=checkpoint391_third_matcher_owned
    observed["checkpoint388_third_native_full"]=checkpoint388_third_native_full
    observed["checkpoint385_third_original_svd"]=checkpoint385_third_original_svd
    observed["native_third_actual_addimage_bounded"]=third_probe
    observed["original_second_matcher_point_row_calls"]=original_second_point_row_calls
    observed["original_second_matcher_weight_pcs"]=original_second_weight_pcs

    if checkpoint409_fourth_mode:
        assert third_probe["reached_full_original_third_addimage"]
        assert checkpoint393_third_source_graph["original_source_graph_link_delta_verified"]
        assert checkpoint401_second_source_graph["source_second_reciprocal_delta_verified"]
        assert checkpoint403_second_postlink["source_original_natural_return_verified"]
        assert third_probe["source_independent_alternate_third_pixel_content"]
        assert not checkpoint409_fourth_probe["active"]

        # Native-owned source record vector has three entries already.
        owner_begin,owner_end,owner_cap=struct.unpack(
            "<3Q",bytes(uc.mem_read(estimator+0x98,24)))
        assert owner_begin and owner_end==owner_begin+3*8 and owner_cap>=owner_end,(
            "fourth source native pre-image owner count",
            owner_begin,owner_end,owner_cap)
        existing_owners=[vm.u64(owner_begin+i*8) for i in range(3)]
        assert len(set(existing_owners))==3 and all(existing_owners)
        assert first_count["value"]==second_count["value"]==3,(
            "fourth native prior provider state",
            first_count["value"],second_count["value"])
        fourth_pixels=bytearray([0xee]*(stride*h))
        for py in range(h):
            for px in range(w):
                fourth_pixels[py*stride+px]=pixel_at(px+3,py)
        fourth_src=bytes(fourth_pixels)
        known_pixel_hashes=[
            third_probe["source_first_pixel_sha256"],
            third_probe["source_second_pixel_sha256"],
            third_probe["source_third_pixel_sha256"]]
        import hashlib
        fourth_sha=hashlib.sha256(fourth_src).hexdigest()
        assert len(set(known_pixel_hashes+[fourth_sha]))==4
        fourth_pixel_buffer=vm.alloc(len(fourth_src))
        vm.uc.mem_write(fourth_pixel_buffer,fourth_src)
        fourth_desc=vm.alloc(0x50)
        vm.uc.mem_write(fourth_desc,vm.ns["desc"](
            fourth_pixel_buffer,w,h,stride,1))
        vm.uc.mem_write(fourth_desc+0x10,struct.pack("<I",1))
        vm.uc.mem_write(fourth_desc+0x18,struct.pack("<I",8))
        fourth_image=vm.alloc(0x30)
        vm.uc.mem_write(fourth_image+8,struct.pack("<Q",fourth_desc))
        checkpoint409_fourth_probe.update({
            "original_distinct_pixel_offsets":[0,1,2,3],
            "original_all_four_source_pixel_sha256":known_pixel_hashes+[fourth_sha],
            "original_native_fourth_input_desc_ptr":hex(fourth_desc),
            "source_original_fourth_image_buffer_is_new":fourth_pixel_buffer not in (
                image_buffer,second_pixel_buffer,third_pixel_buffer),
            "source_original_pre_fourth_feature_owner_count":3,
            "source_original_pre_fourth_native_owner_pointers":[
                hex(x) for x in existing_owners],
            "source_original_pre_fourth_provider_counts":[
                first_count["value"],second_count["value"]],
            "source_original_original_pre_fourth_bitset_state_not_modified":True,
            "active":True,
        })
        uc.reg_write(UC_ARM64_REG_SP,vm.ns["STACK"]+0xf000)
        uc.reg_write(UC_ARM64_REG_X30,vm.ns["RET"])
        for reg,arg in zip((UC_ARM64_REG_X0,UC_ARM64_REG_X1,
                UC_ARM64_REG_X2,UC_ARM64_REG_X3,UC_ARM64_REG_X4),
                (estimator,fourth_image,0,camera,pose)):
            uc.reg_write(reg,arg)
        for chunk in range(16):
            pc=0x11d570 if chunk==0 else uc.reg_read(UC_ARM64_REG_PC)
            try:
                uc.emu_start(pc,vm.ns["RET"],count=10_000_000)
            except Exception as exc:
                checkpoint409_fourth_probe["source_original_fourth_execution_error"]={
                    "type":type(exc).__name__,"message":str(exc)[:450],
                    "source_current_pc":hex(uc.reg_read(UC_ARM64_REG_PC)),
                }
                break
            if uc.reg_read(UC_ARM64_REG_PC)==vm.ns["RET"]:
                checkpoint409_fourth_probe["source_original_fourth_chunks"]=chunk+1
                break
        checkpoint409_fourth_probe["active"]=False
        if checkpoint416_fourth_postgraph:
            post416=checkpoint409_fourth_probe["original_native_fourth_postgraph"]
            if checkpoint426_postgraph:
                post426=checkpoint409_fourth_probe[
                    "original_native_fourth_postthird_graph"]
                if (uc.reg_read(UC_ARM64_REG_PC)==vm.ns["RET"] and
                    not post426.get("source_original_endpoint") and
                    post426.get("source_native_original_exit_pc")=="0x11e014"):
                    assert post426["source_original_entered_postgraph"]
                    post426["source_original_endpoint"]="postthird_native_return"
                    post426["source_original_natural_return_verified"]=True
                    for target in (
                        checkpoint409_fourth_probe,post416,
                        checkpoint409_fourth_probe[
                            "original_native_fourth_postreject"]):
                        target["source_original_endpoint"]=post426[
                            "source_original_endpoint"]
                    checkpoint409_fourth_probe["source_original_stop_pc"]=hex(
                        uc.reg_read(UC_ARM64_REG_PC))
            if checkpoint421_postreject:
                post421=checkpoint409_fourth_probe["original_native_fourth_postreject"]
                if (uc.reg_read(UC_ARM64_REG_PC)==vm.ns["RET"] and
                    "source_original_endpoint" not in post421 and
                    post421.get("source_native_exit_pc")=="0x11e014"):
                    assert post421["source_second_original_highlevel_return_seen"]
                    post421["source_original_endpoint"]="postreject_native_return"
                    post421["source_original_natural_return_verified"]=True
                    post416["source_original_endpoint"]="postreject_native_return"
                    checkpoint409_fourth_probe["source_original_endpoint"]=(
                        "postreject_native_return")
            if (uc.reg_read(UC_ARM64_REG_PC)==vm.ns["RET"] and
                "source_original_endpoint" not in post416 and
                post416.get("source_original_native_exit_pc")=="0x11e014"):
                post416["source_original_endpoint"]=(
                    "fourth_postgraph_native_return")
                post416["source_native_original_return_verified"]=True
                checkpoint409_fourth_probe["source_original_endpoint"]=(
                    "fourth_postgraph_native_return")
                checkpoint409_fourth_probe["source_original_stop_pc"]=hex(
                    uc.reg_read(UC_ARM64_REG_PC))
            post416["source_original_postgraph_active"]=False
        checkpoint409_fourth_probe["source_original_fourth_stop_pc"]=hex(
            uc.reg_read(UC_ARM64_REG_PC))
        assert not checkpoint409_fourth_probe.get("source_original_fourth_execution_error"),(
            "native fourth-source AddImage failed",
            checkpoint409_fourth_probe.get("source_original_fourth_execution_error"))
        assert checkpoint409_fourth_probe.get(
            "source_original_fourth_feature_wrapper_returned")
        assert checkpoint409_fourth_probe["original_native_descriptor_calls"],(
            "fourth native source highlevel candidate not reached",
            checkpoint409_fourth_probe)
        assert checkpoint409_fourth_probe["original_native_fourth_matcher_threshold_events"],(
            "fourth native source descriptor threshold not reached",
            checkpoint409_fourth_probe)
        assert checkpoint409_fourth_probe.get("source_original_endpoint") in (
            "fourth_matcher_qualified_pre_ransac",
            "fourth_native_pair_constructor_callsite",
            "fourth_original_robust_return",
            "fourth_original_first_reciprocal_graph_boundary",
            "fourth_postgraph_next_matcher_callsite",
            "fourth_postgraph_constructor_callsite",
            "fourth_postgraph_native_return",
            "fourth_second_descriptor_native_threshold",
            "fourth_second_native_robust_return",
            "postreject_next_matcher_callsite",
            "postreject_constructor_callsite",
            "postreject_native_return",
            "third_descriptor_native_threshold",
            "third_native_robust_return",
            "third_original_reciprocal_graph_boundary",
            "postthird_constructor_callsite",
            "postthird_next_matcher_callsite",
            "postthird_native_return"),(
            "fourth source did not reach bounded frontier",
            checkpoint409_fourth_probe)
        if checkpoint409_fourth_probe["source_original_endpoint"]==(
            "fourth_matcher_qualified_pre_ransac"):
            assert checkpoint409_fourth_probe[
                "original_native_fourth_matcher_threshold_events"][-1][
                    "source_qualified_for_native_robust_estimator"]
        if checkpoint411_fourth_robust:
            expected=((
                "postthird_constructor_callsite",
                "postthird_next_matcher_callsite",
                "postthird_native_return")
                if checkpoint426_postgraph else (
                "third_original_reciprocal_graph_boundary",)
                if checkpoint425_third_graph else (
                "third_native_robust_return",)
                if checkpoint424_third_robust else (
                "third_descriptor_native_threshold",)
                if checkpoint423_third_descriptor else (
                "postreject_next_matcher_callsite",
                "postreject_constructor_callsite",
                "postreject_native_return")
                if checkpoint421_postreject else (
                "fourth_second_native_robust_return",)
                if checkpoint419_second_robust else (
                "fourth_second_descriptor_native_threshold",)
                if checkpoint418_second_descriptor else (
                "fourth_postgraph_next_matcher_callsite",
                "fourth_postgraph_constructor_callsite",
                "fourth_postgraph_native_return")
                if checkpoint416_fourth_postgraph else
                ("fourth_original_first_reciprocal_graph_boundary"
                 if checkpoint414_fourth_graph else "fourth_original_robust_return"))
            assert (checkpoint409_fourth_probe["source_original_endpoint"] in expected
                    if isinstance(expected,tuple) else
                    checkpoint409_fourth_probe["source_original_endpoint"]==expected), (
                "fourth original native requested frontier not reached",
                checkpoint409_fourth_probe["source_original_endpoint"],expected)
            robust=checkpoint409_fourth_probe["original_native_fourth_robust"]
            assert robust["native_original_550_trials_verified"]
            assert robust["native_original_svd_call_count"]>=550
            assert robust["source_native_robust_return_pc"]=="0x120918"
            assert robust["native_original_first_sample_indices"]==[0,10]
            assert robust["test_controlled_sampler_pair_indices"]==[0,10]
            assert robust["native_android_bionic_rand_reproduced"]==False
        checkpoint409_fourth_probe["source_fourth_original_graph_mutated_here"]=(
            checkpoint414_fourth_graph and checkpoint409_fourth_probe[
                "original_native_fourth_graph"]["source_original_reciprocal_graph_verified"])
        if checkpoint414_fourth_graph:
            g=checkpoint409_fourth_probe["original_native_fourth_graph"]
            assert g["source_original_robust_accepted_before_native_point_writer"]
            assert g["source_original_point_rows_28_hex"]
            assert g["original_native_fourth_highlevel_return_w0"]==1
            assert g["original_native_fourth_pair_indices_i32"]==[0,3]
            assert g["source_original_first_directed_link_executed"]
            assert g["source_original_second_directed_link_executed"]
            assert g["source_original_reciprocal_graph_verified"]
            assert g["original_native_fourth_graph_boundary_pc"]=="0x11dbb8"
            assert checkpoint409_fourth_probe["source_fourth_original_graph_mutated_here"]
        if checkpoint416_fourth_postgraph:
            post416=checkpoint409_fourth_probe["original_native_fourth_postgraph"]
            assert post416["source_original_postgraph_start_pc"]=="0x11dbb8"
            assert post416["source_original_first_0_to_3_reciprocal_graph_verified"]
            assert post416["source_original_postgraph_observed_pcs"]
            assert post416["source_original_postgraph_observed_pcs"][0][
                "source_pc"]=="0x11dbb8"
            assert post416["source_original_endpoint"] in (
                "fourth_postgraph_next_matcher_callsite",
                "fourth_postgraph_constructor_callsite",
                "fourth_postgraph_native_return",
                "fourth_second_descriptor_native_threshold",
                "fourth_second_native_robust_return",
                "postreject_next_matcher_callsite",
                "postreject_constructor_callsite",
                "postreject_native_return",
                "third_descriptor_native_threshold",
                "third_native_robust_return",
                "third_original_reciprocal_graph_boundary",
                "postthird_constructor_callsite",
                "postthird_next_matcher_callsite",
                "postthird_native_return")
            assert post416["native_graph_memory_host_patched"]==False
            assert post416["source_original_relative_pair_constructor_executed"]==False
            assert post416["source_original_full_ceres_executed"]==False
        if checkpoint418_second_descriptor:
            desc418=checkpoint409_fourth_probe["original_native_fourth_second_descriptor"]
            assert desc418["original_source_selected_second_candidate"]==1
            assert desc418["original_native_second_descriptor_body_entered"]
            assert desc418["original_native_second_descriptor_threshold_reached"]
            assert desc418["original_native_raw_descriptor_match_count"]>=0
            assert desc418["source_original_threshold_pc"] in (
                "0x12070c","0x1208a0")
            assert desc418["original_native_source_qualified_for_robust"]==(
                desc418["original_native_raw_descriptor_match_count"]>=7)
            if checkpoint419_second_robust:
                second_robust=checkpoint409_fourth_probe[
                    "original_native_fourth_second_robust"]
                assert desc418["original_native_second_robust_executed"]
                assert second_robust["native_original_robust_calls"]==1
                assert second_robust["native_original_trial_budget_verified"]
                assert second_robust["native_original_trial_count"] in (550,5000)
                assert len(second_robust["test_controlled_imported_rand_values"])==(
                    2*second_robust["native_original_trial_count"])
                assert second_robust["native_original_svd_call_count"]>=(
                    second_robust["native_original_trial_count"])
                assert second_robust["native_original_first_sample_indices"]==[0,10]
                assert second_robust["source_native_robust_return_pc"]=="0x120918"
                assert desc418["source_original_second_robust_return_w0"] in (0,1)
            else:
                assert not desc418["original_native_second_robust_executed"]
            assert not desc418["source_original_second_pair_graph_appended"]
            assert not desc418["source_original_second_candidate_constructor_executed"]
            assert not desc418["source_original_full_ceres_executed"]
            assert not desc418["source_host_overrode_matcher_or_native_graph"]
        if checkpoint421_postreject:
            post421=checkpoint409_fourth_probe["original_native_fourth_postreject"]
            assert post421["source_second_original_robust_rejected"]
            assert post421["source_second_original_highlevel_return_seen"]
            assert post421["source_first_pair_graph_preserved"]
            assert post421["source_postreject_pcs"]
            assert post421["source_original_endpoint"] in (
                "postreject_next_matcher_callsite",
                "postreject_constructor_callsite",
                "postreject_native_return",
                "third_descriptor_native_threshold",
                "third_native_robust_return",
                "third_original_reciprocal_graph_boundary",
                "postthird_constructor_callsite",
                "postthird_next_matcher_callsite",
                "postthird_native_return")
            assert post421["source_following_matcher_entered"]==bool(
                checkpoint423_third_descriptor)
            assert not post421["source_relative_constructor_executed"]
            assert not post421["source_ceres_executed"]
            assert not post421["source_graph_host_patched"]
        if checkpoint423_third_descriptor:
            third=checkpoint409_fourth_probe[
                "original_native_fourth_third_descriptor"]
            assert third["native_selected_candidate_image"]==2
            assert third["source_original_third_matcher_entered"]
            assert third["source_original_third_matcher_threshold_reached"]
            assert third["source_original_native_raw_matches"]>=0
            assert third["source_original_threshold_pc"] in (
                "0x12070c","0x1208a0")
            assert third["source_original_threshold_qualifies_robust"]==(
                third["source_original_native_raw_matches"]>=7)
            if checkpoint424_third_robust:
                robust3=checkpoint409_fourth_probe[
                    "original_native_fourth_third_robust"]
                assert third["source_original_third_robust_executed"]
                assert robust3["native_original_robust_calls"]==1
                assert robust3["native_original_trial_budget_verified"]
                assert robust3["native_original_trial_count"] in (550,5000)
                assert len(robust3["test_controlled_imported_rand_values"])==(
                    2*robust3["native_original_trial_count"])
                assert robust3["native_original_svd_call_count"]>=(
                    robust3["native_original_trial_count"])
                assert robust3["native_original_first_sample_indices"]==[0,18]
                assert robust3["source_native_robust_return_pc"]=="0x120918"
                assert robust3["source_native_robust_return_w0"] in (0,1)
                assert third["source_original_third_robust_return_w0"]==(
                    robust3["source_native_robust_return_w0"])
                assert third["source_original_third_refit_executed"]==bool(
                    robust3["source_native_refit_executed"])
            else:
                assert not third["source_original_third_robust_executed"]
            if checkpoint425_third_graph:
                graph3=checkpoint409_fourth_probe["original_native_fourth_third_graph"]
                assert third["source_original_third_graph_appended"]
                assert graph3["source_original_third_pair_indices_i32"]==[2,3]
                assert graph3["source_original_third_highlevel_return_w0"]==1
                assert graph3["source_original_third_point_row_count"]>0
                assert graph3["source_native_third_point_rows_28_hex"]
                assert graph3["source_original_third_first_directed_link"]
                assert graph3["source_original_third_second_directed_link"]
                assert graph3["source_original_third_reciprocal_graph_verified"]
                assert graph3["source_original_third_graph_boundary_pc"]=="0x11dbb8"
                assert graph3["source_original_third_addimage_success_w28"]==1
                assert not graph3["source_native_original_graph_host_patched"]
                assert not graph3["source_original_constructor_executed"]
                assert not graph3["source_original_ceres_executed"]
            else:
                assert not third["source_original_third_graph_appended"]
            assert not third["source_original_constructor_executed"]
            assert not third["native_source_graph_host_patched"]
        if checkpoint434_constructor:
            ctor=checkpoint409_fourth_probe[
                "original_native_fourth_pair_constructor_provenance"]
            events=ctor["source_original_temporary_pair_construction_events"]
            assert len(events)>=2 and len(events)<=3
            assert len({e["source_candidate_index"] for e in events})==len(events)
            by_candidate={e["source_candidate_index"]:e for e in events}
            assert 0 in by_candidate and 2 in by_candidate,by_candidate
            previous=checkpoint409_fourth_probe[
                "original_native_fourth_pair_status_provenance"][
                "source_original_pair_status_owner_first_seen"]
            for candidate,n in ((0,11),(2,19)):
                row=by_candidate[candidate]
                assert row["source_current_index"]==3
                assert row["source_original_robust_w24"]==1
                assert row["source_native_temp_status_after_constructor_u32"]==10
                assert row["source_native_temp_endpoints_after_constructor_i32"]==[
                    candidate,3]
                assert row["source_original_appended_pair_indices_i32"]==[
                    candidate,3]
                assert row["source_original_appended_pair_status_u32"] in (0,10)
                assert row["source_original_status_before_first_point_append_u32"]==0
                assert row["source_original_status_at_first_0x120edc_u32"]==0
                assert row["source_original_temp_status_copied_exactly"]==(
                    row["source_original_appended_pair_status_u32"]==10)
                assert row.get("source_native_last_pair_end_minus_128_verified")
                assert row.get("source_original_point_append_owner_same_as_ctor")
                assert row.get("source_original_point_append_call_count")==n
                observed_owner=next((e["source_original_pair_owner"] for e in previous
                    if e["source_original_pair_indices_i32"]==[candidate,3]),None)
                assert row["source_original_appended_pair_owner"]==observed_owner
                assert not row["_source_constructor_call_active"]
            ctor["source_original_real_native_pair_owner_verified"]=True
            ctor["source_original_native_constructor_and_append_execution_verified"]=True
            for row in events:
                assert not row["_source_constructor_call_active"]
                row.pop("_source_constructor_call_active")
        if checkpoint432_status_writes:
            provenance=checkpoint409_fourth_probe[
                "original_native_fourth_pair_status_provenance"]
            original_first=provenance["source_original_pair_status_owner_first_seen"]
            original_returns=provenance["source_original_highlevel_return_status"]
            assert [x["source_original_pair_indices_i32"] for x in original_first]==[
                [0,3],[2,3]],original_first
            assert [x["source_status_at_first_point_row_u32"]
                for x in original_first]==[0,0],original_first
            assert [(x["source_original_pair_indices_i32"],
                     x["source_original_highlevel_return_w0"],
                     x["source_original_pair_status_at_return_u32"])
                for x in original_returns]==[
                ([0,3],1,0),([2,3],1,0)],original_returns
            provenance["source_original_owner_and_return_status_verified"]=True
        if checkpoint426_postgraph:
            post426=checkpoint409_fourth_probe[
                "original_native_fourth_postthird_graph"]
            assert post426["source_original_entered_postgraph"]
            assert post426["source_original_decision_pcs"]
            assert post426["source_native_first_and_third_pairs_verified"]
            assert post426["source_native_first_pair_0_to_3_retained"]
            assert post426["source_native_third_pair_2_to_3_retained"]
            assert post426["source_original_endpoint"] in (
                "postthird_constructor_callsite",
                "postthird_next_matcher_callsite",
                "postthird_native_return")
            assert not post426["source_original_relative_constructor_entered"]
            assert not post426["source_original_global_ceres_executed"]
            assert not post426["source_native_graph_host_patched"]
        if checkpoint436_graph:
            # Controlled ABI join, NOT natural SessionImpl::Flush:
            # source fourth AddImage has returned and the actual six native
            # source-produced pair records still live at estimator+0xf8.
            import unicorn.arm64_const as arm
            graph=checkpoint409_fourth_probe[
                "original_native_fourth_finalizer_graph436"]
            assert checkpoint409_fourth_probe[
                "source_original_endpoint"]=="postthird_native_return"
            assert checkpoint409_fourth_probe[
                "original_native_fourth_pair_constructor_provenance"][
                    "source_original_real_native_pair_owner_verified"]
            header=estimator+0xf8
            b,e,c=struct.unpack("<3Q",bytes(uc.mem_read(header,24)))
            assert b and b<=e<=c and e-b==6*128 and (c-b)%128==0,(
                "original six source-owned pair records missing",hex(b),hex(e),hex(c))
            def source_pairs():
                start,stop,capacity=struct.unpack(
                    "<3Q",bytes(uc.mem_read(header,24)))
                assert start and stop-start==6*128 and stop<=capacity
                rows=[]
                for i in range(6):
                    pair=bytes(uc.mem_read(start+i*128,128))
                    rows.append({
                        "source_pair_index":i,
                        "source_original_pair_endpoints_i32":list(
                            struct.unpack_from("<2i",pair,0x44)),
                        "source_original_pair_status_u32":
                            struct.unpack_from("<I",pair,0x40)[0],
                        "source_original_pair_score_f32_u32":
                            struct.unpack_from("<I",pair,0x24)[0],
                    })
                return rows
            before=source_pairs()
            assert [x["source_original_pair_endpoints_i32"]
                for x in before[-3:]]==[[0,3],[1,3],[2,3]],before
            assert [x["source_original_pair_status_u32"]
                for x in before[-3:]]==[0,2,0],before
            def graph_headers():
                return {
                    name:[hex(v) for v in struct.unpack(
                        "<3Q",bytes(uc.mem_read(estimator+offset,24)))]
                    for name,offset in (
                        ("nodes_plus_0x110",0x110),
                        ("pair_triangles_plus_0x128",0x128),
                        ("image_triangles_plus_0x140",0x140))
                }
            graph.update({
                "source_original_abi_join_active":True,
                "source_original_pair_vector_owner":hex(header),
                "source_original_pair_begin_end_cap":
                    [hex(b),hex(e),hex(c)],
                "source_original_pair_records_before_graph":before,
                "source_original_graph_aux_headers_before":graph_headers(),
                "source_original_graph_pc_trace":[],
                "source_original_native_graph_caller_w0_test_supplied":1,
                "source_original_graph_threshold_f32_from_original_caller":10.0,
            })
            watched_graph_pcs={0x11e920,0x11e928,0x11e930,0x3172a4,
                0x317b28,0x318354,0x318084,0x3179d8,0x11e934,
                0x11eaf4,0x122fcc,0x1287c0}
            def watch_original_fourth_graph(uc,pc,size,_):
                if pc in watched_graph_pcs:
                    assert len(graph["source_original_graph_pc_trace"])<1024
                    graph["source_original_graph_pc_trace"].append(hex(pc))
                if pc in (0x11eaf4,0x122fcc,0x1287c0):
                    raise AssertionError(
                        "source original Ceres reached outside graph boundary "+hex(pc))
            hook=uc.hook_add(UC_HOOK_CODE,watch_original_fourth_graph)
            uc.reg_write(UC_ARM64_REG_SP,vm.ns["STACK"]+0xf000)
            uc.reg_write(arm.UC_ARM64_REG_X19,estimator)
            # The preceding finalizer virtual-result branch was NOT run;
            # follow checkpoint345's test-controlled W0=1 ABI setup.
            uc.reg_write(UC_ARM64_REG_X0,1)
            uc.reg_write(UC_ARM64_REG_X30,vm.ns["RET"])
            try:
                uc.emu_start(0x11e920,0x11e934,
                    timeout=30_000_000,count=1_000_000)
            except Exception as error:
                graph["source_original_graph_execution_error"]={
                    "type":type(error).__name__,
                    "message":str(error)[:400],
                    "current_pc":hex(uc.reg_read(UC_ARM64_REG_PC)),
                    "source_original_recent_graph_pcs":
                        graph["source_original_graph_pc_trace"][-25:],
                }
                raise
            finally:
                uc.hook_del(hook)
                graph["source_original_abi_join_active"]=False
            assert uc.reg_read(UC_ARM64_REG_PC)==0x11e934,(
                "source original graph did not return to finalizer",
                hex(uc.reg_read(UC_ARM64_REG_PC)),graph)
            trace=graph["source_original_graph_pc_trace"]
            assert "0x11e930" in trace and "0x3172a4" in trace,trace
            graph.update({
                "source_original_graph_entry_and_return_verified":True,
                "source_original_pair_records_after_graph":source_pairs(),
                "source_original_graph_aux_headers_after":graph_headers(),
                "source_original_solver_not_entered_verified":True,
            })
        if checkpoint437_postgraph:
            # Continue on exactly the same original four-image native estimator.
            # The new module is an opt-in fail-closed observer: no graph,
            # source pair, model callback or imported libm code is host-patched.
            from importlib.util import spec_from_file_location, module_from_spec
            postgraph_path = ROOT / (
                "research/photosphere/checkpoint437/"
                "live_fourth_original_postgraph.py")
            postgraph_spec = spec_from_file_location(
                "checkpoint437_live_original_postgraph", postgraph_path)
            postgraph_module = module_from_spec(postgraph_spec)
            postgraph_spec.loader.exec_module(postgraph_module)
            checkpoint409_fourth_probe["original_native_fourth_postgraph437"] = (
                postgraph_module.inspect_original_postgraph(
                    vm, estimator,
                    checkpoint409_fourth_probe[
                        "original_native_fourth_finalizer_graph436"],
                    host_math_439=checkpoint439_postgraph_libm,
                    branch_ledger_440=checkpoint440_fov_copy))
            if checkpoint441_solver_loop:
                solver_path=ROOT / (
                    "research/photosphere/checkpoint441/"
                    "live_six_pair_solver_gate.py")
                solver_spec=spec_from_file_location(
                    "checkpoint441_live_six_pair_solver_gate",solver_path)
                solver_module=module_from_spec(solver_spec)
                solver_spec.loader.exec_module(solver_module)
                checkpoint409_fourth_probe["original_native_fourth_solver_gate441"]=(
                    solver_module.inspect_live_original_solver_pair_loop(
                        vm,estimator,
                        checkpoint409_fourth_probe[
                            "original_native_fourth_finalizer_graph436"],
                        checkpoint409_fourth_probe[
                            "original_native_fourth_postgraph437"]))
            if checkpoint442_native_getters:
                getter_path=ROOT / (
                    "research/photosphere/checkpoint442/"
                    "live_six_pair_native_camera_getters.py")
                getter_spec=spec_from_file_location(
                    "checkpoint442_live_six_pair_native_camera_getters",getter_path)
                getter_module=module_from_spec(getter_spec)
                getter_spec.loader.exec_module(getter_module)
                checkpoint409_fourth_probe["original_native_fourth_getters442"]=(
                    getter_module.inspect_live_original_getters(
                        vm,estimator,camera,rosettes,
                        checkpoint409_fourth_probe[
                            "original_native_fourth_solver_gate441"],
                        residual_443=checkpoint443_native_residual,
                        first_point_444=checkpoint444_first_point,
                        loss_445=checkpoint445_loss_call,
                        options_446=checkpoint446_source_options,
                        point_cost_447=checkpoint447_point_cost,
                        point_owner_448=checkpoint448_cost_owner,
                        point_wiring_450=checkpoint450_point_wiring,
                        point_row_451=checkpoint451_point_row,
                        problem_ctor_453=checkpoint453_problem_ctor,
                        problem_ctor_454=checkpoint454_problem_ctor,
                        registration_455=checkpoint455_first_registration,
                        scratch_456=checkpoint456_scratch_copy,
                        sort_457=checkpoint457_small_sort,
                        postsort_458=checkpoint458_postsort,
                        parameter_459=checkpoint459_first_parameter,
                        tree_insert_460=checkpoint460_first_tree_insert,
                        second_461=checkpoint461_second_parameter,
                        second_insert_462=checkpoint462_second_tree_insert,
                        third_463=checkpoint463_third_parameter,
                        fourth_465=checkpoint465_fourth_parameter,
                        fourth_tree_466=checkpoint466_fourth_tree,
                        caller_467=checkpoint467_caller,
                        allocator_468=checkpoint468_allocator,
                        residual_ctor_469=checkpoint469_residual_ctor,
                        residual_array_470=checkpoint470_residual_array,
                        memmove_return_471=checkpoint471_memmove_return,
                        caller_frontier_472=checkpoint472_caller_frontier,
                        residual_storage_473=checkpoint473_storage,
                        residual_node_alloc_474=checkpoint474_node_allocator))
            if checkpoint440_fov_copy:
                fov_copy_path=ROOT / (
                    "research/photosphere/checkpoint440/"
                    "live_four_pair_fov_copy.py")
                fov_copy_spec=spec_from_file_location(
                    "checkpoint440_live_four_pair_fov_copy",fov_copy_path)
                fov_copy_module=module_from_spec(fov_copy_spec)
                fov_copy_spec.loader.exec_module(fov_copy_module)
                checkpoint409_fourth_probe["original_native_fourth_fov_copy440"]=(
                    fov_copy_module.inspect_original_four_vector_copy(
                        vm,estimator,
                        checkpoint409_fourth_probe[
                            "original_native_fourth_finalizer_graph436"],
                        checkpoint409_fourth_probe[
                            "original_native_fourth_postgraph437"]))
        observed["checkpoint409_fourth_source_descriptor"]={
            k:v for k,v in checkpoint409_fourth_probe.items() if k!="active"}

    observed["native_second_actual_addimage"]=second_addimage
    for key, value in first_observations.items():
        observed[key]=value
    print("CHECKPOINT276_ORIGINAL_SECOND_ADDIMAGE",name,
          "feature_levels",[x["count"] for x in
          second_addimage["original_converter_features"]],
          "native_owner_count",len(second_addimage["original_owner_ptrs"]),
          "original_appends",second_addimage["original_feature_provider_appends"],
          flush=True)
    return {
        "name": name, "source_fov_bits": mod.bits(fov), "decoded_size": list(decoded_size),
        "index": index, "matcher_width": matcher_width,
        "source_words": original, **observed, "tanf_calls": tangent,
    }

# The 128x96 image fixture is the verified 25-inlier RANSAC/refit case.
# Keep this probe bounded to one high-information experiment.
case=execute("noise_128x96_first",62.,(128,96),0,128)
native=case["native_second_actual_addimage"]
result={
    "checkpoint":379,
    "original_elf_sha256":SHA,
    "source":"original ARM64 AddImage continuous postlink execution",
    "original_550_trial_ransac_executed":bool(native.get("native_original_post_loop_entry")),
    "original_highlevel_matcher_return_w0":native.get("native_original_highlevel_return",{}).get("registers",{}).get("w0"),
    "original_bidirectional_links_executed":bool(native.get("native_original_bidirectional_pair_links")),
    "original_postlink_tree_exit_executed":bool(native.get("native_original_postlink_tree_boundary")),
    "natural_pair_matrix_provenance":native["checkpoint371_natural_pair_provenance"],
    "source_original_full_refit_rotation_output_9_u32":native.get("native_original_full_refit_result",{}).get("rotation_output_9_u32"),
    "original_pair_constructor_executed":False,
    "postlink_branch_observed":bool(native["checkpoint371_natural_pair_provenance"]["postlink_branch_pcs"]),
    "source_original_third_image_callsite":
        case.get("native_third_actual_addimage_bounded",{}),
    "source_original_second_matcher_point_rows":
        case.get("original_second_matcher_point_row_calls",[]),
    "source_original_matcher_owned_25_row_snapshot":
        case.get("original_matcher_owned_25_row_snapshot",{}),
    "source_original_matcher_owned_row_vector_progression":
        case.get("original_matcher_owned_row_vector_progression",[]),
    "source_original_25_row_solver_probe":
        case.get("source_original_25_row_solver_probe",{}),
    "checkpoint382_huber_factory":case.get("checkpoint382_huber_factory",{}),
    "checkpoint383_third_original_sampler":
        case.get("checkpoint383_third_original_sampler",{}),
    "checkpoint385_third_original_svd":
        case.get("checkpoint385_third_original_svd",{}),
    "checkpoint388_third_native_full":
        case.get("checkpoint388_third_native_full",{}),
    "checkpoint391_third_matcher_owned":
        case.get("checkpoint391_third_matcher_owned",{}),
    "checkpoint393_third_source_graph":
        case.get("checkpoint393_third_source_graph",{}),
    "checkpoint395_third_postlink":
        case.get("checkpoint395_third_postlink",{}),
    "checkpoint397_second_matcher_descriptor":
        case.get("checkpoint397_second_matcher_descriptor",{}),
    "checkpoint399_second_robust":
        case.get("checkpoint399_second_robust",{}),
    "checkpoint401_second_source_graph":
        case.get("checkpoint401_second_source_graph",{}),
    "checkpoint403_second_postlink":
        case.get("checkpoint403_second_postlink",{}),
    "checkpoint409_fourth_source_descriptor":
        case.get("checkpoint409_fourth_source_descriptor",{}),
    "checkpoint411_fourth_native_robust":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_robust",{}),
    "checkpoint414_fourth_native_graph":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_graph",{}),
    "checkpoint416_fourth_native_postgraph":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_postgraph",{}),
    "checkpoint418_fourth_second_descriptor":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_second_descriptor",{}),
    "checkpoint419_fourth_second_robust":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_second_robust",{}),
    "checkpoint421_fourth_postreject":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_postreject",{}),
    "checkpoint423_fourth_third_descriptor":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_third_descriptor",{}),
    "checkpoint424_fourth_third_robust":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_third_robust",{}),
    "checkpoint425_fourth_third_graph":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_third_graph",{}),
    "checkpoint426_fourth_postthird_graph":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_postthird_graph",{}),
    "checkpoint432_fourth_pair_status_provenance":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_pair_status_provenance",{}),
    "checkpoint434_fourth_pair_constructor_provenance":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_pair_constructor_provenance",{}),
    "checkpoint436_fourth_original_finalizer_graph":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_finalizer_graph436",{}),
    "checkpoint437_fourth_original_postgraph":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_postgraph437",{}),
    "checkpoint440_fourth_original_fov_copy":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_fov_copy440",{}),
    "checkpoint441_fourth_original_solver_gate":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_solver_gate441",{}),
    "checkpoint442_fourth_original_native_getters":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}),
    "checkpoint443_fourth_original_residual_dispatch":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_residual_branch_rows_443",[]),
    "checkpoint444_fourth_original_first_point_setup":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_first_point_setup_rows_444",[]),
    "checkpoint445_fourth_original_loss_caller":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_loss_call_445_rows",[]),
    "checkpoint446_fourth_source_original_options":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_options_native_owner_446"),
    "checkpoint447_fourth_original_point_cost_payload":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_point_cost_447_rows",[]),
    "checkpoint448_fourth_original_cost_owner":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_cost_owner_448_rows",[]),
    "checkpoint450_fourth_original_vtable_and_parameter_stack":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_point_wiring_450_stack_owner"),
    "checkpoint450_fourth_original_point_wiring":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_point_wiring_450_rows",[]),
    "checkpoint451_fourth_original_point_row_handoff":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_point_row_451_rows",[]),
    "checkpoint453_fourth_native_ceres_pimpl_initializer":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_problem_ctor_453_probe"),
    "checkpoint454_fourth_native_ceres_full_problem_constructor":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_problem_ctor_454_probe"),
    "checkpoint455_fourth_native_first_registration_entry":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_first_registration_455_probe"),
    "checkpoint474_fourth_original_residual_node_allocation":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_residual_node_allocation_474_probe"),
    "checkpoint473_fourth_original_residual_vector_storage":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_residual_vector_storage_473_probe"),
    "checkpoint472_fourth_original_residual_registration_caller":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_residual_registration_caller_472_probe"),
    "checkpoint471_fourth_original_residual_memmove_return":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_residual_memmove_return_471_probe"),
    "checkpoint470_fourth_original_residual_parameter_array":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_residual_parameter_array_470_probe"),
    "checkpoint469_fourth_original_residual_owner_constructor":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_residual_owner_ctor_469_probe"),
    "checkpoint468_fourth_original_allocator_frontier":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_post_four_allocator_468_probe"),
    "checkpoint467_fourth_original_caller_completion":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_fourth_caller_completion_467_probe"),
    "checkpoint466_fourth_original_fourth_tree":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_fourth_tree_insert_466_probe"),
    "checkpoint465_fourth_original_fourth_parameter":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_fourth_parameter_465_probe"),
    "checkpoint463_fourth_original_third_parameter":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_third_parameter_463_probe"),
    "checkpoint462_fourth_original_second_parameter_tree_insert":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_second_tree_insert_462_probe"),
    "checkpoint461_fourth_original_second_parameter":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_second_parameter_461_probe"),
    "checkpoint460_fourth_original_first_parameter_tree_insert":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_first_tree_insert_460_probe"),
    "checkpoint459_fourth_original_first_parameter_owner":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_first_parameter_459_probe"),
    "checkpoint458_fourth_original_postsort_to_parameter_lookup":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_postsort_458_probe"),
    "checkpoint457_fourth_original_four_pointer_sort":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_four_pointer_sort_457_probe"),
    "checkpoint456_fourth_original_first_scratch_copy":
        case.get("checkpoint409_fourth_source_descriptor",{}).get(
            "original_native_fourth_getters442",{}).get(
                "source_original_first_scratch_456_probe"),
    "checkpoint407_alternate_original_pixels":{
        "mode":"third-x+2" if os.environ.get("PHOTOSPHERE_THIRD_SHIFT407")=="2" else "baseline",
        "native_first_second_third_x_offsets":[0,1,2 if os.environ.get("PHOTOSPHERE_THIRD_SHIFT407")=="2" else 1],
        "source_original_third_pixel_sha256":case.get(
            "native_third_actual_addimage_bounded",{}).get("source_third_pixel_sha256"),
        "source_original_second_pixel_sha256":case.get(
            "native_third_actual_addimage_bounded",{}).get("source_second_pixel_sha256"),
        "source_original_first_pixel_sha256":case.get(
            "native_third_actual_addimage_bounded",{}).get("source_first_pixel_sha256"),
        "native_original_0_to_2_raw_matches":case.get(
            "native_third_actual_addimage_bounded",{}).get(
                "original_third_descriptor_matcher_result",{}).get(
                    "native_original_raw_row_count"),
        "native_original_1_to_2_raw_matches":case.get(
            "checkpoint395_third_postlink",{}).get(
                "source_original_second_matcher_descriptor",{}).get(
                    "source_native_raw_match_count"),
        "source_native_0_to_2_inlier_rows":case.get(
            "checkpoint391_third_matcher_owned",{}).get("source_native_row_count"),
        "source_native_1_to_2_inlier_rows":case.get(
            "checkpoint401_second_source_graph",{}).get("native_second_point_row_count"),
        "source_original_third_native_execution_error":case.get(
            "native_third_actual_addimage_bounded",{}).get("original_third_execution_error"),
        "source_original_third_postlink_endpoint":case.get(
            "checkpoint395_third_postlink",{}).get("original_source_endpoint"),
        "source_original_native_guard_x8":case.get(
            "checkpoint403_second_postlink",{}).get("source_original_postlink_guard_x8"),
        "source_original_native_guard_x9":case.get(
            "checkpoint403_second_postlink",{}).get("source_original_postlink_guard_x9"),
        "source_original_native_exit_pc":case.get(
            "checkpoint403_second_postlink",{}).get("source_original_native_exit_branch_pc"),
        "source_native_graph_pair_0_to_2_executed":case.get(
            "checkpoint393_third_source_graph",{}).get(
                "original_source_graph_link_delta_verified",False),
        "source_native_graph_pair_1_to_2_executed":case.get(
            "checkpoint401_second_source_graph",{}).get(
                "source_second_reciprocal_delta_verified",False),
        "original_bionic_rand_reproduced":False,
        "native_graph_memory_and_branch_patched":False,
    },
    "checkpoint385_huber_evaluate":
        case.get("checkpoint385_huber_evaluate",{}),
    "source_original_second_matcher_weight_pc_events":
        case.get("original_second_matcher_weight_pcs",[]),
    "original_full_solver_ceres_executed":False,
    "device_pixel_parity":False,
    "bionic_rand_stream_test_controlled":True,
}
print("CHECKPOINT395_NATIVE_POINT_SETUP_THIRD_ROBUST_ENTRY_REPORT="+json.dumps(result,sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_FOURTH_NATIVE_GRAPH436") == "1":
    proof=result["checkpoint436_fourth_original_finalizer_graph"]
    print("CHECKPOINT436_NATIVE_FOURTH_FINALIZER_GRAPH="+json.dumps(
        proof,sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_FOURTH_CONSTRUCTOR434") == "1":
    proof=result["checkpoint434_fourth_pair_constructor_provenance"]
    print("CHECKPOINT434_ORIGINAL_TEMP_PAIR_CONSTRUCTOR="+json.dumps(
        proof,sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_FOURTH_STATUS_WRITES432") == "1":
    proof=result["checkpoint432_fourth_pair_status_provenance"]
    print("CHECKPOINT432_NATIVE_PAIR_STATUS_WRITES="+json.dumps(
        proof,sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_FOURTH_POSTTHIRD_GRAPH426") == "1":
    post=result["checkpoint426_fourth_postthird_graph"]
    print("CHECKPOINT426_FOURTH_POSTTHIRD_GRAPH="+json.dumps(
        post,sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_FOURTH_THIRD_GRAPH425") == "1":
    graph=result["checkpoint425_fourth_third_graph"]
    print("CHECKPOINT425_FOURTH_THIRD_GRAPH="+json.dumps({
        k:v for k,v in graph.items() if k not in (
            "source_native_third_point_rows_28_hex",
            "source_original_third_point_vector_progression",
            "source_original_third_128byte_pair_hex",
            "source_original_third_point_vector_28_hex")
    },sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_FOURTH_THIRD_ROBUST424") == "1":
    robust=result["checkpoint424_fourth_third_robust"]
    print("CHECKPOINT424_FOURTH_THIRD_NATIVE_ROBUST="+json.dumps({
        k:v for k,v in robust.items()
        if k not in ("test_controlled_imported_rand_values",)
    },sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_FOURTH_THIRD_MATCH423") == "1":
    third=result["checkpoint423_fourth_third_descriptor"]
    print("CHECKPOINT423_FOURTH_THIRD_DESCRIPTOR="+json.dumps({
        k:v for k,v in third.items()
        if k!="source_original_native_20byte_match_vector_hex"
    },sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_FOURTH_POSTREJECT421") == "1":
    post=result["checkpoint421_fourth_postreject"]
    print("CHECKPOINT421_NATIVE_FOURTH_POSTREJECT="+json.dumps(
        post,sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_FOURTH_SECOND_ROBUST419") == "1":
    robust=result["checkpoint419_fourth_second_robust"]
    print("CHECKPOINT419_FOURTH_SECOND_ROBUST="+json.dumps({
        k:v for k,v in robust.items()
        if k not in ("test_controlled_imported_rand_values",)
    },sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_FOURTH_SECOND_MATCH418") == "1":
    desc=result["checkpoint418_fourth_second_descriptor"]
    print("CHECKPOINT418_FOURTH_SECOND_DESCRIPTOR="+json.dumps({
        k:v for k,v in desc.items() if k!="original_native_20_byte_source_match_vector_hex"
    },sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_FOURTH_POSTGRAPH416") == "1":
    post=result["checkpoint416_fourth_native_postgraph"]
    print("CHECKPOINT416_FOURTH_SOURCE_POSTGRAPH="+json.dumps({
        k:v for k,v in post.items()
        if k!="source_original_postgraph_observed_pcs"
    },sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_FOURTH_GRAPH414") == "1":
    graph=result["checkpoint414_fourth_native_graph"]
    print("CHECKPOINT414_SOURCE_FOURTH_GRAPH="+json.dumps({
        k:v for k,v in graph.items() if k not in (
            "source_original_point_rows_28_hex",
            "source_original_point_owner_progression",
            "source_native_fourth_point_vector_28_hex",
            "original_native_fourth_128byte_pair_hex")
    },sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_FOURTH_ROBUST411") == "1":
    robust=result["checkpoint411_fourth_native_robust"]
    print("CHECKPOINT411_FOURTH_ORIGINAL_NATIVE_ROBUST="+json.dumps({
        k:v for k,v in robust.items()
        if k not in ("test_controlled_imported_rand_values",)
    },sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_FOURTH409") == "1":
    fourth=result["checkpoint409_fourth_source_descriptor"]
    print("CHECKPOINT409_NATIVE_FOURTH_MATCHER_BOUNDARY="+json.dumps({
        "native_offsets":fourth.get("original_distinct_pixel_offsets"),
        "original_native_prior_feature_owner_count":
            fourth.get("source_original_pre_fourth_feature_owner_count"),
        "source_original_fourth_wrapper_returned":
            fourth.get("source_original_fourth_feature_wrapper_returned"),
        "original_native_descriptor_calls":[{
            "candidate":r.get("native_candidate_index_w25"),
            "current":r.get("native_current_image_index_w21"),
            "native_raw_matches":r.get("native_original_source_match_count"),
        } for r in fourth.get("original_native_descriptor_calls",[])],
        "original_native_fourth_matcher_threshold_events":
            fourth.get("original_native_fourth_matcher_threshold_events"),
        "source_original_endpoint":fourth.get("source_original_endpoint"),
        "source_original_execution_error":fourth.get(
            "source_original_fourth_execution_error"),
        "source_original_graph_pair_created_for_fourth":False,
    },sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_THIRD_SHIFT407") == "2":
    print("CHECKPOINT407_ALTERNATE_THIRD_SOURCE="+json.dumps(
        result["checkpoint407_alternate_original_pixels"],sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_EXTEND_SECOND_MATCHER") == "1":
    print("CHECKPOINT397_SECOND_NATIVE_DESCRIPTOR_BOUNDARY="+json.dumps(
        result["checkpoint397_second_matcher_descriptor"],sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_EXTEND_SECOND_POSTLINK") == "1":
    p=result["checkpoint403_second_postlink"]
    print("CHECKPOINT403_SOURCE_SECOND_POSTLINK="+json.dumps({
        k:v for k,v in p.items() if k!="native_source_postlink_trace"
    },sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_EXTEND_SECOND_GRAPH") == "1":
    g=result["checkpoint401_second_source_graph"]
    print("CHECKPOINT401_NATIVE_SECOND_PAIR_GRAPH="+json.dumps({
        k:v for k,v in g.items()
        if k not in ("native_source_point_row_calls","native_source_point_vector_growth",
                     "native_original_point_rows_28_hex","native_original_pair_128_byte_hex")
    },sort_keys=True,separators=(",",":")))
if os.environ.get("PHOTOSPHERE_EXTEND_SECOND_ROBUST") == "1":
    print("CHECKPOINT399_SECOND_NATIVE_ROBUST_RETURN="+json.dumps({
        k:v for k,v in result["checkpoint399_second_robust"].items()
        if k not in ("source_native_rand_draws","original_source_ray_vectors")
    },sort_keys=True,separators=(",",":")))
print("CHECKPOINT395_NATIVE_PAIR_MATRIX_BOUNDARY_REACHED="+str(bool(
    result["natural_pair_matrix_provenance"]["pair_matrix_abi_reached"])).lower())
print("CHECKPOINT395_NATURAL_POSTLINK_CONTROL_PCS="+json.dumps(
    result["natural_pair_matrix_provenance"]["postlink_branch_pcs"]))
print("CHECKPOINT395_THIRD_MATCHER_THRESHOLD="+json.dumps(
    result["source_original_third_image_callsite"],sort_keys=True))
print("CHECKPOINT395_SECOND_MATCHER_SOURCE_POINT_ROWS="+json.dumps(
    result["source_original_second_matcher_point_rows"],sort_keys=True))

print("CHECKPOINT395_ORIGINAL_HUBER_FACTORY="+json.dumps(
    result["checkpoint382_huber_factory"],sort_keys=True))
print("CHECKPOINT383_ORIGINAL_THIRD_SAMPLER="+json.dumps(
    result["checkpoint383_third_original_sampler"],sort_keys=True))
print("CHECKPOINT395_ORIGINAL_CERES_HUBER_EVALUATE="+json.dumps(
    result["checkpoint385_huber_evaluate"],sort_keys=True))
print("CHECKPOINT395_ORIGINAL_THIRD_FIRST_PAIR_SVD="+json.dumps(
    result["checkpoint385_third_original_svd"],sort_keys=True))
print("CHECKPOINT395_NATIVE_THIRD_FULL_RANSAC_SUMMARY="+json.dumps({
    k:v for k,v in result["checkpoint388_third_native_full"].items()
    if k!="source_third_trials"},sort_keys=True))
print("CHECKPOINT395_THIRD_ORIGINAL_MATCHER_OWNED_RECORD="+json.dumps({
    k:v for k,v in result["checkpoint391_third_matcher_owned"].items()
    if k not in ("native_third_source_point_rows","native_third_source_vector_growth")
},sort_keys=True))
print("CHECKPOINT395_NATIVE_THIRD_RECIPROCAL_GRAPH_SUMMARY="+json.dumps(
    result["checkpoint393_third_source_graph"],sort_keys=True))

print("CHECKPOINT395_POSTLINK_SOURCE_ENDPOINT="+json.dumps({
    k:v for k,v in result["checkpoint395_third_postlink"].items()
    if k!="native_original_postlink_instruction_trace"
},sort_keys=True))
