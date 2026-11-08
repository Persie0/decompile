#!/usr/bin/env python3
"""Checkpoint359: original camera/provider + native status5 pair creator -> solver.

ONE persistent ARM64 Unicorn VM executes native 0x331344 camera construction,
native 0x3315f8 clones, original factory virtual clone, original AddImage
clone, source provider +0x60 append (including real source-model child
clone), and original solver provider/child getter callbacks.  No child
pointer, camera intrinsics or child vptr is injected into the provider.

TEST seams: fresh Init input FOVs and 1600x1200 size, estimator/provider
headers, preallocated vector capacity, synthetic 36-byte metadata,
configuration +0x20 count callback and synthetic eligible solver pair
sample table. Pair matrices and indices are test inputs but the actual
status5 pair constructor, append, eligibility and solver cursor execute
original ARM64. Imported tanf uses host math.tan rounded to f32.
The original C++ constructor/solver main functions and residual/Ceres
are NOT executed from entry to return. No real panorama/device pixels.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
import struct
import sys
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_SP, UC_ARM64_REG_X0, UC_ARM64_REG_X19,
    UC_ARM64_REG_X20, UC_ARM64_REG_X21, UC_ARM64_REG_X22,
    UC_ARM64_REG_X23, UC_ARM64_REG_X24, UC_ARM64_REG_X25,
    UC_ARM64_REG_X26, UC_ARM64_REG_X28, UC_ARM64_REG_X30,
    UC_ARM64_REG_W21, UC_ARM64_REG_W26,
    UC_ARM64_REG_S0, UC_ARM64_REG_S1,
)

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/photosphere/checkpoint218"))
from native_linear_clone_probe import VM, bits, value

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
ORIGINAL_CAMERA_VPTR = 0x40D540
ORIGINAL_ESTIMATOR_VPTR = 0x3FDCA0
ORIGINAL_PROVIDER_VPTR = 0x40DC10
CAMERA_CONSTRUCTOR = 0x331344
CAMERA_CLONE = 0x3315F8
FACTORY_CLONE_START = 0x10F39C
FACTORY_CLONE_STOP = 0x10F3AC
ADDIMAGE_CLONE_START = 0x11D5B4
ADDIMAGE_CLONE_STOP = 0x11D5D0
ADDIMAGE_PROVIDER_START = 0x11D794
ADDIMAGE_PROVIDER_STOP = 0x11D7AC
ORIGINAL_PROVIDER_APPEND = 0x3450DC
ORIGINAL_PROVIDER_RETURN = 0x34532C
ORIGINAL_PROVIDER_GETTER = 0x3448D0
ORIGINAL_CENTER_GETTER = 0x330EBC
ORIGINAL_FOCAL_GETTER = 0x330EB4
SOLVER_START = 0x128B3C
SOLVER_STOP = 0x128D84
PRODUCER_START = 0x11DE1C
PRODUCER_STOP = 0x11DE4C
PAIR_INIT = 0x316E24
PAIR_APPEND = 0x3171CC
PAIR_COPY_CONSTRUCTOR = 0x1246E8
PAIR_MEMBER_COPY = 0x3F1E70
SOLVER_LOOP_START = 0x128B10
SOLVER_LOOP_STOP = 0x128B3C

PINS = {
    0x10F39C: ("ldr", "x8, [x0]"),
    0x10F3A0: ("ldr", "x8, [x8, #0x10]"),
    0x10F3A4: ("blr", "x8"),
    0x10F3A8: ("mov", "x22, x0"),
    0x11D5B4: ("ldr", "x8, [x19]"),
    0x11D5BC: ("mov", "x0, x19"),
    0x11D5C0: ("ldr", "x8, [x8, #0x10]"),
    0x11D5C4: ("blr", "x8"),
    0x11D5CC: ("mov", "x28, x0"),
    0x11D794: ("ldr", "x0, [x20, #0x70]"),
    0x11D798: ("mov", "x1, x28"),
    0x11D79C: ("mov", "x2, x25"),
    0x11D7A4: ("ldr", "x8, [x8, #0x60]"),
    0x11D7A8: ("blr", "x8"),
    0x345104: ("ldr", "x8, [x8, #0x10]"),
    0x345108: ("blr", "x8"),
    0x34511C: ("str", "x21, [x25], #8"),
    0x3451DC: ("str", "w9, [x8, #0x20]"),
    0x345304: ("blr", "x8"),
    0x3448F4: ("ldr", "x0, [x8, x0, lsl #3]"),
    0x128B3C: ("ldr", "x8, [x24]"),
    0x128B50: ("mov", "w1, w23"),
    0x128B54: ("blr", "x8"),
    0x128B70: ("blr", "x8"),
    0x128B80: ("blr", "x8"),
    0x128B90: ("b.ne", "#0x128d84"),
    0x11DE20: ("add", "x0, sp, #0xf0"),
    0x11DE24: ("add", "x3, sp, #0x1a0"),
    0x11DE28: ("add", "x4, sp, #0x170"),
    0x11DE2C: ("mov", "w1, w26"),
    0x11DE30: ("mov", "w2, w21"),
    0x11DE34: ("bl", "#0x316e24"),
    0x11DE38: ("mov", "w8, #5"),
    0x11DE3C: ("add", "x1, sp, #0xf0"),
    0x11DE40: ("ldr", "x0, [sp, #0x28]"),
    0x11DE44: ("str", "w8, [sp, #0x130]"),
    0x11DE48: ("bl", "#0x3171cc"),
    0x316E4C: ("stp", "w8, w1, [x0, #0x40]"),
    0x316E50: ("str", "w2, [x0, #0x48]"),
    0x128B10: ("ldp", "x21, x8, [x25]"),
    0x128B28: ("add", "x26, x21, x20, lsl #7"),
    0x128B30: ("bl", "#0x31701c"),
    0x128B34: ("tbz", "w0, #0, #0x128b0c"),
    0x128B38: ("ldpsw", "x23, x22, [x26, #0x44]"),
}
SLOTS = {
    ORIGINAL_CAMERA_VPTR + 0x10: CAMERA_CLONE,
    ORIGINAL_CAMERA_VPTR + 0x28: ORIGINAL_FOCAL_GETTER,
    ORIGINAL_CAMERA_VPTR + 0x30: ORIGINAL_CENTER_GETTER,
    ORIGINAL_PROVIDER_VPTR + 0x28: ORIGINAL_PROVIDER_GETTER,
    ORIGINAL_PROVIDER_VPTR + 0x60: ORIGINAL_PROVIDER_APPEND,
}
CAPTURES = [(62.0, 1600, 1200), (74.5, 1600, 1200),
            (91.0, 1600, 1200), (105.25, 1600, 1200)]
# Original pair-append requires signed 0 <= first < second.
# 3x3 rotations are controlled matcher-output inputs.
PAIRS = [(0, 1, 0, 0), (1, 2, 0, 30), (2, 3, -30, 30),
         (0, 2, 30, 0), (1, 3, -30, 0)]
def rotation_z(degrees: int) -> bytes:
    t=math.radians(degrees)
    c=math.cos(t)
    si=math.sin(t)
    return struct.pack("<9f",c,-si,0.,si,c,0.,0.,0.,1.)

def u64(vm: VM, addr: int) -> int:
    return struct.unpack("<Q", bytes(vm.uc.mem_read(addr, 8)))[0]

def words(vm: VM, obj: int) -> list[int]:
    assert u64(vm, obj) == ORIGINAL_CAMERA_VPTR
    assert u64(vm, obj+0x30) == 0
    return list(struct.unpack("<9I", bytes(vm.uc.mem_read(obj+8, 36))))

def assert_original_elf(path: Path) -> None:
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    assert actual == SHA, ("unexpected original ELF hash",actual)
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        assert elf["e_machine"] == "EM_AARCH64"
        rel = {}
        for sec in elf.iter_sections():
            if not isinstance(sec, RelocationSection):
                continue
            for row in sec.iter_relocations():
                at = int(row["r_offset"])
                if at in SLOTS:
                    assert at not in rel and row.is_RELA()
                    assert int(row["r_info_type"]) == 1027
                    rel[at] = int(row["r_addend"])
        assert rel == SLOTS, ("original RELATIVE vtables",rel,SLOTS)
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    raw = path.read_bytes()
    for pc, expected in PINS.items():
        instr = list(md.disasm(raw[pc:pc+4], pc))
        assert len(instr) == 1 and (instr[0].mnemonic,instr[0].op_str) == expected, (
            hex(pc),expected,[(x.mnemonic,x.op_str) for x in instr]
        )

def run() -> dict:
    vm=VM()
    # The preexisting checkpoint218 original-camera emulator already has
    # original relocations and native allocator/storage services installed.
    # Only imported tanf is replaced with host math.tan rounded to f32.
    tangent_stub = vm.ns["RET"]+0x480
    vm.uc.mem_write(0x415188,struct.pack("<Q",tangent_stub))
    tangent_calls=[]
    def tangent(v):
        arg = v.uc.reg_read(UC_ARM64_REG_S0) & 0xffffffff
        result = bits(math.tan(value(arg)))
        tangent_calls.append([arg,result])
        v.uc.reg_write(UC_ARM64_REG_S0,result)
        v.ret()
    vm.overrides[tangent_stub]=tangent

    estimator=vm.alloc(0x278)
    provider=vm.alloc(0x40)
    config=vm.alloc(0x40)
    config_vtable=vm.alloc(0x50)
    capacity=len(CAPTURES)
    child_ptrs=vm.alloc(capacity*8)
    meta_rows=vm.alloc(capacity*36)
    pair_capacity=len(PAIRS)
    pair_records=vm.alloc(pair_capacity*128)
    pair_header=estimator+0xf8
    solver_samples=vm.alloc(capacity*32)
    temporary_stack=vm.alloc(0x2500)
    provider_count_stub=vm.ns["RET"]+0x640
    counter={"expected":0}
    def count_callback(v):
        v.ret(counter["expected"])
    vm.overrides[provider_count_stub]=count_callback
    # The original pair-copy routine invokes an imported opaque C++
    # member copier at offset 0x28. For source records with empty owned
    # nested arrays use checkpoint339's explicit test-only noop shim.
    member_copy_calls=[]
    def member_copy(v):
        member_copy_calls.append(1)
        v.ret()
    vm.overrides[PAIR_MEMBER_COPY]=member_copy
    vm.uc.mem_write(estimator,struct.pack("<Q",ORIGINAL_ESTIMATOR_VPTR))
    vm.uc.mem_write(estimator+0x70,struct.pack("<Q",provider))
    vm.uc.mem_write(estimator+0x88,bytes(4))
    vm.uc.mem_write(provider,struct.pack("<Q",ORIGINAL_PROVIDER_VPTR))
    vm.uc.mem_write(provider+8,struct.pack("<Q",config))
    vm.uc.mem_write(provider+0x10,struct.pack("<QQQ",meta_rows,meta_rows,meta_rows+capacity*36))
    vm.uc.mem_write(provider+0x28,struct.pack("<QQQ",child_ptrs,child_ptrs,child_ptrs+capacity*8))
    vm.uc.mem_write(config,struct.pack("<Q",config_vtable))
    vm.uc.mem_write(config_vtable+0x20,struct.pack("<Q",provider_count_stub))
    vm.uc.mem_write(solver_samples,bytes((i*11+7)&255 for i in range(capacity*32)))
    # Only pair VECTOR CAPACITY is test-preallocated: pair payloads are
    # constructed and appended by the actual original instructions.
    vm.uc.mem_write(pair_header,struct.pack("<QQQ",
        pair_records,pair_records,pair_records+pair_capacity*128))

    stage=None
    hits=[]
    centers=[]
    focals=[]
    stop=None
    def hook(uc,pc,size,_):
        if stage is None:
            return
        hits.append(pc)
        if pc==0x128B74:
            centers.append([uc.reg_read(UC_ARM64_REG_S0)&0xffffffff,
                            uc.reg_read(UC_ARM64_REG_S1)&0xffffffff])
        if pc==0x128B84:
            focals.append([uc.reg_read(UC_ARM64_REG_S0)&0xffffffff,
                           uc.reg_read(UC_ARM64_REG_S1)&0xffffffff])
        if pc==stop:
            uc.emu_stop()
    vm.uc.hook_add(UC_HOOK_CODE,hook)

    def execute(stage_name,entry,stop_pc,setup,max_instructions=100000):
        nonlocal stage,stop
        stage=stage_name
        stop=stop_pc
        hits.clear()
        setup()
        vm.uc.emu_start(entry,stop_pc+4,timeout=5_000_000,count=max_instructions)
        assert hits and hits[0]==entry and hits[-1]==stop_pc,(
            stage_name,[hex(i) for i in hits[-30:]]
        )
        visited=list(hits)
        stage=None
        return visited

    def setup_common():
        vm.uc.reg_write(UC_ARM64_REG_SP,temporary_stack+0x1000)
        vm.uc.reg_write(UC_ARM64_REG_X30,vm.ns["RET"])

    cloned_children=[]
    capture_rows=[]
    for i,(fov,width,height) in enumerate(CAPTURES):
        # Actual native initializer 0x331344 -> 0x331118/0x331954.
        initial=vm.alloc(0x38)
        vm.uc.reg_write(UC_ARM64_REG_S0,bits(fov))
        vm.call(CAMERA_CONSTRUCTOR,initial,width,height)
        source_before=bytes(vm.uc.mem_read(initial,0x38))
        assert words(vm,initial)[-2:]==[width,height]
        # Original manager +0x10 clone implementation (source 0x10f140).
        first=vm.call(CAMERA_CLONE,initial)
        assert first!=initial and words(vm,first)[-2:]==[width,height]
        assert bytes(vm.uc.mem_read(initial,0x38))==source_before
        # Execute the ACTUAL original factory virtual clone instructions.
        def setup_factory():
            setup_common()
            vm.uc.reg_write(UC_ARM64_REG_X0,first)
        factory_trace=execute("factory clone",FACTORY_CLONE_START,
                              FACTORY_CLONE_STOP,setup_factory)
        assert CAMERA_CLONE in factory_trace and factory_trace.count(0x10F3A4)==1
        session=vm.uc.reg_read(UC_ARM64_REG_X22)
        assert session not in (0,initial,first)
        session_before=bytes(vm.uc.mem_read(session,0x38))
        assert words(vm,session)[-2:]==[width,height]
        # Original AddImage X3.vptr+0x10 -> X28, no test clone callback.
        def setup_addimage_clone():
            setup_common()
            vm.uc.reg_write(UC_ARM64_REG_X19,session)
            vm.uc.reg_write(UC_ARM64_REG_X20,estimator)
            vm.uc.reg_write(UC_ARM64_REG_X0,0)
        addimage_trace=execute("AddImage clone",ADDIMAGE_CLONE_START,
                               ADDIMAGE_CLONE_STOP,setup_addimage_clone)
        assert CAMERA_CLONE in addimage_trace and addimage_trace.count(0x11D5C4)==1
        working=vm.uc.reg_read(UC_ARM64_REG_X28)
        assert working not in (0,initial,first,session)
        working_before=bytes(vm.uc.mem_read(working,0x38))
        assert bytes(vm.uc.mem_read(session,0x38))==session_before

        metadata=bytes(((i*29+j*17+5)&255) for j in range(36))
        metadata_input=vm.alloc(36)
        vm.uc.mem_write(metadata_input,metadata)
        counter["expected"]=i+1
        def setup_append():
            setup_common()
            vm.uc.reg_write(UC_ARM64_REG_X20,estimator)
            vm.uc.reg_write(UC_ARM64_REG_X28,working)
            vm.uc.reg_write(UC_ARM64_REG_X25,metadata_input)
        append_trace=execute("provider append",ADDIMAGE_PROVIDER_START,
                             ADDIMAGE_PROVIDER_STOP,setup_append)
        assert ORIGINAL_PROVIDER_APPEND in append_trace
        assert ORIGINAL_PROVIDER_RETURN in append_trace
        assert CAMERA_CLONE in append_trace, "no real child constructor clone"
        assert append_trace.count(0x345108)==1
        assert append_trace.count(provider_count_stub)==1
        assert u64(vm,provider+0x28)==child_ptrs
        assert u64(vm,provider+0x30)==child_ptrs+(i+1)*8
        assert u64(vm,provider+0x10)==meta_rows
        assert u64(vm,provider+0x18)==meta_rows+(i+1)*36
        child=u64(vm,child_ptrs+i*8)
        assert child not in (0,initial,first,session,working)
        child_bytes=bytes(vm.uc.mem_read(child,0x38))
        child_words=words(vm,child)
        assert child_words[-2:]==[width,height]
        assert bytes(vm.uc.mem_read(working,0x38))==working_before
        assert bytes(vm.uc.mem_read(meta_rows+i*36,36))==metadata
        assert bytes(vm.uc.mem_read(metadata_input,36))==metadata
        assert child not in cloned_children
        cloned_children.append(child)
        capture_rows.append({
            "case":i,"fov_input_bits":bits(fov),
            "source_dimensions":[width,height],
            "real_original_constructor_pc":hex(CAMERA_CONSTRUCTOR),
            "real_original_factory_clone_callsite":"0x10f3a4",
            "real_original_addimage_clone_callsite":"0x11d5c4",
            "real_original_provider_append_pc":hex(ORIGINAL_PROVIDER_APPEND),
            "real_original_provider_child_clone_callsite":"0x345108",
            "original_camera_source_words":words(vm,initial),
            "original_provider_child_camera_words":child_words,
            "original_provider_child_camera_record_hex":child_bytes.hex(),
            "original_provider_child_pointer":hex(child),
            "original_metadata36_hex":metadata.hex(),
            "native_factory_stage_pc_hooks_including_stop":len(factory_trace),
            "native_addimage_clone_pc_hooks_including_stop":len(addimage_trace),
            "native_provider_append_pc_hooks_including_stop":len(append_trace),
            "real_original_ctor_and_four_clone_bodies_executed":True,
            "test_child_pointer_injection":False,
        })
    assert len(cloned_children)==capacity
    before_children=[bytes(vm.uc.mem_read(c,0x38)) for c in cloned_children]
    before_child_ptrs=bytes(vm.uc.mem_read(child_ptrs,capacity*8))
    before_meta=bytes(vm.uc.mem_read(meta_rows,capacity*36))
    solver_rows=[]
    for j,(a,b) in enumerate(PAIRS):
        pair = bytearray(128)
        struct.pack_into("<Iii",pair,0x40,5,a,b)
        vm.uc.mem_write(solver_pair,bytes(pair))
        before_pair=bytes(vm.uc.mem_read(solver_pair,128))
        centers.clear()
        focals.clear()
        def setup_solver():
            setup_common()
            sp=vm.uc.reg_read(UC_ARM64_REG_SP)
            vm.uc.mem_write(sp+0x4c8,struct.pack("<Q",solver_samples))
            vm.uc.reg_write(UC_ARM64_REG_X24,provider)
            vm.uc.reg_write(UC_ARM64_REG_X26,solver_pair)
            vm.uc.reg_write(UC_ARM64_REG_X21,solver_pair)
            vm.uc.reg_write(UC_ARM64_REG_X20,0)
            vm.uc.reg_write(UC_ARM64_REG_X23,a)
            vm.uc.reg_write(UC_ARM64_REG_X22,b)
        solver_trace=execute("original solver three callbacks",SOLVER_START,
                             SOLVER_STOP,setup_solver)
        assert solver_trace.count(ORIGINAL_PROVIDER_GETTER)==1
        assert solver_trace.count(ORIGINAL_CENTER_GETTER)==1
        assert solver_trace.count(ORIGINAL_FOCAL_GETTER)==1
        assert all(solver_trace.count(pc)==1 for pc in (0x128B54,0x128B70,0x128B80))
        assert len(centers)==len(focals)==1
        child_words=capture_rows[a]["original_provider_child_camera_words"]
        # 9 word camera record +8: [fov,fx,fy,invfx,invfy,cx,cy,w,h].
        assert centers[0]==child_words[5:7],(j,centers,child_words)
        assert focals[0]==child_words[1:3],(j,focals,child_words)
        assert bytes(vm.uc.mem_read(solver_pair,128))==before_pair
        assert bytes(vm.uc.mem_read(child_ptrs,capacity*8))==before_child_ptrs
        assert bytes(vm.uc.mem_read(meta_rows,capacity*36))==before_meta
        assert all(bytes(vm.uc.mem_read(c,0x38))==before
                   for c,before in zip(cloned_children,before_children))
        assert vm.uc.reg_read(UC_ARM64_REG_X23)==solver_samples+a*32
        assert vm.uc.reg_read(UC_ARM64_REG_X22)==solver_samples+b*32
        solver_rows.append({
            "pair":j,"first_image_index":a,"second_image_index":b,
            "source_original_provider_child_pointer":hex(cloned_children[a]),
            "source_original_principal_point_bits":centers[0],
            "source_original_focal_length_bits":focals[0],
            "source_original_solver_getter_pc_hooks_including_stop":len(solver_trace),
            "real_original_provider_and_two_child_getters_executed":True,
            "source_original_provider_child_is_from_native_clone_and_append":True,
            "original_pair_camera_and_metadata_unchanged":True,
        })

    return {
        "checkpoint":358,"original_elf_sha256":SHA,
        "original_verified_opcode_pins":len(PINS),
        "original_verified_rel_vtable_slots":len(SLOTS),
        "original_fresh_camera_constructor_native_executed":True,
        "original_factory_model_source_clone_native_executed":True,
        "original_addimage_model_source_clone_native_executed":True,
        "original_provider_append_real_child_clone_native_executed":True,
        "original_solver_real_provider_and_two_child_getters_native_executed":True,
        "original_model_children_test_injected":False,
        "original_configuration_count_test_stubbed":True,
        "original_provider_vectors_preallocated_test_supplied":True,
        "original_cameras_fresh_null_correction_only":True,
        "original_tanf_host_math_tan_f32_shim":True,
        "original_entire_addimage_entry_to_return_executed":False,
        "original_entire_native_estimator_and_provider_ctor_executed":False,
        "original_full_solver_ceres_and_residuals_executed":False,
        "original_device_pixels_or_seam_parity_proven":False,
        "original_tanf_calls":tangent_calls,
        "source_original_native_capture_cases":capture_rows,
        "source_original_native_solver_pair_cases":solver_rows,
    }

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("elf",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    assert_original_elf(args.elf)
    expected=ROOT/"research/native/liblightcycle.so"
    assert expected.resolve()==args.elf.resolve(),(
        "checkpoint218 VM expects original source in research/native",str(args.elf)
    )
    report=run()
    if args.output:
        args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    else:
        print(json.dumps(report,indent=2,sort_keys=True))
    print("CHECKPOINT358_ORIGINAL_CAMERA_PROVIDER_SOLVER_ONE_VM_PASS",
          len(PINS),len(SLOTS),
          len(report["source_original_native_capture_cases"]),
          len(report["source_original_native_solver_pair_cases"]))

if __name__=="__main__":
    main()
