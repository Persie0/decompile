#!/usr/bin/env python3
"""Checkpoint374: original camera/provider + native status5 pair creator -> solver.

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
    UC_ARM64_REG_X26, UC_ARM64_REG_X28, UC_ARM64_REG_X29, UC_ARM64_REG_X30,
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
POSE_GETTER_SOURCE_START = 0x11DDD4
POSE_GETTER_SLOT_OFFSET = 0x30
POSE_GETTER_FIRST_CALL = 0x11DE00
POSE_GETTER_SECOND_CALL = 0x11DE18
NONEMPTY_RESIDUAL_28_TARGET = 0x128DA8
NONEMPTY_RESIDUAL_36_TARGET = 0x129A64
FINALIZER_START = 0x11EC00
FINALIZER_STOP = 0x11EC18
ORIGINAL_PAIR_TO_FOV_COPY = 0x124098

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
    0x128D84: ("ldr", "x8, [x21, #0x70]"),
    0x128D90: ("b.ne", "#0x129a64"),
    0x128DA4: ("b.eq", "#0x128ed4"),
    0x11DDFC: ("add", "x8, sp, #0x1a0"),
    0x11DE00: ("blr", "x9"),
    0x11DE14: ("add", "x8, sp, #0x170"),
    0x11DE18: ("blr", "x9"),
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
POSE_DEGREES = [0,15,-30,45]

# Camera orientations here are explicit test-supplied source provider
# metadata, NOT original RANSAC or actual captured-device poses.
# Crucially, the 3x3 matrices at AddImage pair ABI are produced by
# unchanged native provider+0x30 virtual calls; they are not injected.
EMPTY_RESIDUAL_HOOKS = [
    0x128D84,0x128D88,0x128D8C,0x128D90,0x128D94,
    0x128D98,0x128D9C,0x128DA0,0x128DA4,
    0x128ED4,0x128ED8,0x128EDC,0x128B10,
]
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

def original_pose_getter_relocation(elf_path: Path) -> int:
    slot = ORIGINAL_PROVIDER_VPTR + POSE_GETTER_SLOT_OFFSET
    with elf_path.open("rb") as fd:
        elf=ELFFile(fd)
        hits=[]
        for section in elf.iter_sections():
            if not isinstance(section,RelocationSection):
                continue
            for r in section.iter_relocations():
                if int(r["r_offset"])==slot:
                    assert r.is_RELA() and int(r["r_info_type"])==1027, (
                        "provider pose slot must be original R_AARCH64_RELATIVE")
                    hits.append(int(r["r_addend"]))
        assert len(hits)==1,("original pose vtable relocation",hits)
        return hits[0]

def run() -> dict:
    vm=VM()
    original_pose_pc=original_pose_getter_relocation(
        ROOT/"research/native/liblightcycle.so")
    assert u64(vm,ORIGINAL_PROVIDER_VPTR+POSE_GETTER_SLOT_OFFSET)==original_pose_pc
    assert 0x1000<=original_pose_pc<0x3fa000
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
    fov_owner=vm.alloc(0x100)
    fov_vector=fov_owner+0x48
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
    # Actual AddImage pose-provider calls load estimator+0x68.
    # Both native offsets refer to this same source-created provider
    # in the bounded experiment; full estimator construction is not run.
    vm.uc.mem_write(estimator+0x68,struct.pack("<Q",provider))
    vm.uc.mem_write(estimator+0x88,bytes(4))
    # Native finalizer uses estimator+0x270 to reach FOV-owner+0x48.
    # Only the owner pointer/header are test supplied; copy is native.
    vm.uc.mem_write(estimator+0x270,struct.pack("<Q",fov_owner))
    vm.uc.mem_write(fov_vector,bytes(24))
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

        metadata=rotation_z(POSE_DEGREES[i])
        assert len(metadata)==36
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
    # Source ORIGINAL AddImage constructs every 128-byte status5 record.
    # No synthetic pair fields are written into the estimator vector.
    produced=[]
    for j,(a,b,mat_a,mat_b) in enumerate(PAIRS):
        assert 0<=a<b<capacity
        first_matrix_input=rotation_z(POSE_DEGREES[a])
        second_matrix_input=rotation_z(POSE_DEGREES[b])
        provider_pose_getter=u64(vm,ORIGINAL_PROVIDER_VPTR+POSE_GETTER_SLOT_OFFSET)
        assert 0x1000<=provider_pose_getter<0x3fa000, hex(provider_pose_getter)
        def setup_producer():
            setup_common()
            sp=vm.uc.reg_read(UC_ARM64_REG_SP)
            # Only pair vector OWNER is seeded. Both matrix stack
            # regions are 0xa7-poisoned; original native +0x30 getters
            # must overwrite their full 36-byte values.
            vm.uc.mem_write(sp+0x1a0,bytes([0xa7])*36)
            vm.uc.mem_write(sp+0x170,bytes([0xa7])*36)
            vm.uc.mem_write(sp+0x28,struct.pack("<Q",pair_header))
            vm.uc.reg_write(UC_ARM64_REG_X20,estimator)
            vm.uc.reg_write(UC_ARM64_REG_W26,a)
            vm.uc.reg_write(UC_ARM64_REG_W21,b)
        trace=execute("original AddImage native pose getters + pair constructor",
            POSE_GETTER_SOURCE_START,PRODUCER_STOP,setup_producer)
        assert trace.count(POSE_GETTER_FIRST_CALL)==1
        assert trace.count(POSE_GETTER_SECOND_CALL)==1
        assert trace.count(provider_pose_getter)==2,(
            "both AddImage native pose getter calls must reach original callee",
            hex(provider_pose_getter),trace[-35:])
        sp=vm.uc.reg_read(UC_ARM64_REG_SP)
        actual_first=bytes(vm.uc.mem_read(sp+0x1a0,36))
        actual_second=bytes(vm.uc.mem_read(sp+0x170,36))
        assert actual_first==first_matrix_input,(
            j,"original provider first pose read differs from owned metadata")
        assert actual_second==second_matrix_input,(
            j,"original provider second pose read differs from owned metadata")
        assert PAIR_INIT in trace and PAIR_APPEND in trace,(
            j,"original pair constructor and append must execute")
        assert PAIR_COPY_CONSTRUCTOR in trace,(
            j,"original pair copy constructor must execute")
        assert trace.count(0x11DE44)==1
        assert len(member_copy_calls)==j+1
        assert u64(vm,pair_header)==pair_records
        assert u64(vm,pair_header+8)==pair_records+(j+1)*128
        assert u64(vm,pair_header+16)==pair_records+pair_capacity*128
        record=bytes(vm.uc.mem_read(pair_records+j*128,128))
        assert struct.unpack_from("<Iii",record,0x40)==(5,a,b),(
            j,record[0x40:0x4c].hex())
        assert record[0x50:0x80]==bytes(48),(
            j,"source record empty nested vector headers")
        assert all(bytes(vm.uc.mem_read(pair_records+k*128,128))==
            bytes.fromhex(prev["source_original_pair_record_128_hex"])
            for k,prev in enumerate(produced)),(
            j,"original append must preserve previously constructed records")
        produced.append({
            "pair":j,"first_image_index":a,"second_image_index":b,
            "test_first_camera_pose_z_degrees":POSE_DEGREES[a],
            "test_second_camera_pose_z_degrees":POSE_DEGREES[b],
            "native_source_pose_getter_vtable_slot":hex(ORIGINAL_PROVIDER_VPTR+POSE_GETTER_SLOT_OFFSET),
            "native_source_pose_getter_function_pc":hex(provider_pose_getter),
            "first_and_second_pose_getter_native_executed":True,
            "test_pair_matrices_directly_injected":False,
            "test_first_matrix_f32_bits":
                list(struct.unpack("<9I",first_matrix_input)),
            "test_second_matrix_f32_bits":
                list(struct.unpack("<9I",second_matrix_input)),
            "source_original_pair_record_128_hex":record.hex(),
            "source_original_pair_matrix_bits":
                list(struct.unpack_from("<9I",record,0)),
            "source_original_pair_status_u32":
                struct.unpack_from("<I",record,0x40)[0],
            "source_original_pair_ctor_pc":hex(PAIR_INIT),
            "source_original_pair_append_pc":hex(PAIR_APPEND),
            "source_original_status_patch_pc":"0x11de44",
            "original_native_constructor_append_hooks_including_stop":len(trace),
            "synthetic_pair_record_injected":False,
        })
    assert len(produced)==len(PAIRS)
    original_pair_records=bytes(vm.uc.mem_read(pair_records,128*len(PAIRS)))
    assert u64(vm,pair_header+8)-u64(vm,pair_header)==128*len(PAIRS)
    solver_rows=[]
    for j,(_a,_b,_r1,_r2) in enumerate(PAIRS):
        centers.clear()
        focals.clear()
        # Original solver cursor calls actual status predicate on
        # the 128-byte record just produced by original AddImage.
        def setup_solver_loop():
            setup_common()
            vm.uc.reg_write(UC_ARM64_REG_X25,pair_header)
            vm.uc.reg_write(UC_ARM64_REG_X20,(j-1)&0xffffffffffffffff)
        loop_trace=execute("original solver pair cursor and eligibility",
            SOLVER_LOOP_START,SOLVER_LOOP_STOP,setup_solver_loop)
        assert loop_trace.count(0x31701C)==1
        assert loop_trace.count(0x128B30)==1
        assert loop_trace.count(0x128B38)==1
        original_pair_ptr=vm.uc.reg_read(UC_ARM64_REG_X26)
        assert original_pair_ptr==pair_records+j*128
        a=vm.uc.reg_read(UC_ARM64_REG_X23)
        b=vm.uc.reg_read(UC_ARM64_REG_X22)
        assert [a,b]==[produced[j]["first_image_index"],
            produced[j]["second_image_index"]]
        before_pair=bytes(vm.uc.mem_read(original_pair_ptr,128))
        assert before_pair==bytes.fromhex(
            produced[j]["source_original_pair_record_128_hex"])
        def setup_solver():
            setup_common()
            sp=vm.uc.reg_read(UC_ARM64_REG_SP)
            vm.uc.mem_write(sp+0x4c8,struct.pack("<Q",solver_samples))
            vm.uc.reg_write(UC_ARM64_REG_X24,provider)
            vm.uc.reg_write(UC_ARM64_REG_X21,original_pair_ptr)
            vm.uc.reg_write(UC_ARM64_REG_X20,0)
            # No writes to X26, X23 or X22: they retain the
            # ORIGINAL solver-cursor-selected record/endpoints.
        solver_trace=execute("original solver real model getters",SOLVER_START,
                             SOLVER_STOP,setup_solver)
        assert solver_trace.count(ORIGINAL_PROVIDER_GETTER)==1
        assert solver_trace.count(ORIGINAL_CENTER_GETTER)==1
        assert solver_trace.count(ORIGINAL_FOCAL_GETTER)==1
        assert all(solver_trace.count(pc)==1
                   for pc in (0x128B54,0x128B70,0x128B80))
        assert len(centers)==len(focals)==1
        # Continue SAME live original ARM64 solver state through its
        # status5, empty nested 36/28-byte residual dispatch.
        # Unlike checkpoint351, the pair was constructed by original
        # AddImage and the real camera getters have already executed.
        residual_trace=execute("original solver empty residual branch",
            SOLVER_STOP,SOLVER_LOOP_START,lambda:None)
        assert residual_trace==EMPTY_RESIDUAL_HOOKS, (
            j,"unexpected original residual branch",list(map(hex,residual_trace)))
        assert bytes(vm.uc.mem_read(original_pair_ptr,128))==before_pair
        child_words=capture_rows[a]["original_provider_child_camera_words"]
        assert centers[0]==child_words[5:7],(j,centers,child_words)
        assert focals[0]==child_words[1:3],(j,focals,child_words)
        assert bytes(vm.uc.mem_read(original_pair_ptr,128))==before_pair
        assert bytes(vm.uc.mem_read(pair_records,128*len(PAIRS)))==original_pair_records
        assert bytes(vm.uc.mem_read(child_ptrs,capacity*8))==before_child_ptrs
        assert bytes(vm.uc.mem_read(meta_rows,capacity*36))==before_meta
        assert all(bytes(vm.uc.mem_read(c,0x38))==before
                   for c,before in zip(cloned_children,before_children))
        assert vm.uc.reg_read(UC_ARM64_REG_X23)==solver_samples+a*32
        assert vm.uc.reg_read(UC_ARM64_REG_X22)==solver_samples+b*32
        solver_rows.append({
            "pair":j,"first_image_index":a,"second_image_index":b,
            "source_original_pair_record_pointer":hex(original_pair_ptr),
            "source_original_pair_status_from_native_constructor":5,
            "source_original_pair_record_128_hex":before_pair.hex(),
            "source_original_provider_child_pointer":hex(cloned_children[a]),
            "source_original_principal_point_bits":centers[0],
            "source_original_focal_length_bits":focals[0],
            "source_original_solver_loop_pc_hooks_including_stop":len(loop_trace),
            "source_original_solver_getter_pc_hooks_including_stop":len(solver_trace),
            "real_original_provider_and_two_child_getters_executed":True,
            "source_original_empty_residual_branch_executed":True,
            "source_original_empty_residual_pc_sequence":
                [hex(pc) for pc in residual_trace],
            "source_original_empty_residual_next_cursor_pc":hex(SOLVER_LOOP_START),
            "source_original_empty_residual_pair_unchanged":True,
            "source_original_provider_child_is_from_native_clone_and_append":True,
            "source_original_pair_record_is_from_native_addimage_creator":True,
            "original_pair_camera_and_metadata_unchanged":True,
        })

    # Both probes use original source-created status5 pair 0 and two
    # TEST-OWNED nested record vector headers. No original Ceres rows
    # or callback bodies are inferred. STOP at branch entry, before body.
    original_first_pair=bytes(vm.uc.mem_read(pair_records,128))
    assert original_first_pair[0x50:0x80]==bytes(48)
    nested28=vm.alloc(28)
    nested36=vm.alloc(36)
    source28=bytes((3*i+11)&0xff for i in range(28))
    source36=bytes((7*i+19)&0xff for i in range(36))
    vm.uc.mem_write(nested28,source28)
    vm.uc.mem_write(nested36,source36)
    def setup_residual_probe():
        setup_common()
        vm.uc.reg_write(UC_ARM64_REG_X21,pair_records)
        vm.uc.reg_write(UC_ARM64_REG_X19,pair_records+0x50)
        vm.uc.reg_write(UC_ARM64_REG_X29,pair_records+0x68)
        vm.uc.reg_write(UC_ARM64_REG_X28,0)

    # 28-only: native 36-vector empty gate, then 28 nonempty fallthrough.
    vm.uc.mem_write(pair_records+0x50,struct.pack("<QQQ",
        nested28,nested28+28,nested28+28))
    nonempty28_trace=execute("original 28-only residual dispatch",
        SOLVER_STOP,NONEMPTY_RESIDUAL_28_TARGET,setup_residual_probe)
    assert nonempty28_trace==[
        0x128d84,0x128d88,0x128d8c,0x128d90,0x128d94,
        0x128d98,0x128d9c,0x128da0,0x128da4,0x128da8
    ],list(map(hex,nonempty28_trace))
    assert bytes(vm.uc.mem_read(nested28,28))==source28
    assert bytes(vm.uc.mem_read(pair_records+0x68,24))==bytes(24)

    # Original native 36-vector test preempts even a nonempty 28 vector.
    vm.uc.mem_write(pair_records+0x68,struct.pack("<QQQ",
        nested36,nested36+36,nested36+36))
    nonempty36_trace=execute("original 36-priority residual dispatch",
        SOLVER_STOP,NONEMPTY_RESIDUAL_36_TARGET,setup_residual_probe)
    assert nonempty36_trace==[
        0x128d84,0x128d88,0x128d8c,0x128d90,0x129a64
    ],list(map(hex,nonempty36_trace))
    assert bytes(vm.uc.mem_read(nested28,28))==source28
    assert bytes(vm.uc.mem_read(nested36,36))==source36
    assert bytes(vm.uc.mem_read(pair_records,0x50))==original_first_pair[:0x50]
    vm.uc.mem_write(pair_records,original_first_pair)
    assert bytes(vm.uc.mem_read(pair_records,len(PAIRS)*128))==original_pair_records
    synthetic_nonempty_residuals={
        "original_pair_status5_from_native_constructor":True,
        "original_28_nested_row_header_test_supplied":True,
        "original_36_nested_row_header_test_supplied":True,
        "nonempty_28_source_pc_sequence_before_body":[hex(x) for x in nonempty28_trace],
        "nonempty_36_source_pc_sequence_before_body":[hex(x) for x in nonempty36_trace],
        "source_nonempty_28_first_instruction_reached":True,
        "source_nonempty_36_first_instruction_reached":True,
        "nonempty_36_preempts_28_when_both_present":True,
        "original_nonempty_body_executed":False,
        "original_ceres_optimizer_executed":False,
        "original_pair_record_restored_after_probe":True,
        "source28_row_bytes_hex":source28.hex(),
        "source36_row_bytes_hex":source36.hex(),
    }

    # Checkpoint370: original point-observation row vector append helper.
    # The 28-byte record's CONTENT is synthetic but the source 0x122384
    # C++ vector append, native allocation/growth and resulting header
    # are executed on an ORIGINAL AddImage-constructed 128-byte pair.
    # The original AddImage loop at 0x11df00..0x11df1c computes such
    # rows only after its matcher callback. That callback is not run in
    # this bounded ABI experiment.
    original_point_writer=0x122384
    source_point=struct.pack("<4fiif",
        13.25, 27.5, 17.75, 31.125, 0, 1, .25)
    assert len(source_point)==28
    row_input=vm.alloc(28)
    vm.uc.mem_write(row_input,source_point)
    src_begin=bytes(vm.uc.mem_read(pair_records+0x50,24))
    assert src_begin==bytes(24)
    source_append_trace=[]
    source_append_active=[False]
    def trace_source_row_writer(uc,pc,sz,_):
        if source_append_active[0] and len(source_append_trace)<400:
            source_append_trace.append(pc)
    vm.uc.hook_add(UC_HOOK_CODE,trace_source_row_writer)
    source_append_active[0]=True
    try:
        # Original 0x122384 receives the 128-byte pair receiver, not
        # the 28-byte vector subobject. The source function internally
        # accesses that vector. Record a bounded instruction snapshot
        # on failure rather than patching imported libc/C++ aborts.
        writer_return=vm.call(original_point_writer,pair_records,row_input)
    except Exception:
        for label,entry,count in [
            ("source AddImage original row caller",0x11df00,12),
            ("source original 0x122384 helper entry",0x122384,22)
        ]:
            print("CHECKPOINT370_DIAGNOSTIC_BEGIN",label,flush=True)
            code=bytes(vm.uc.mem_read(entry,count*4))
            for ins in Cs(CS_ARCH_ARM64,CS_MODE_ARM).disasm(code,entry):
                print("CHECKPOINT370_SOURCE_INST",hex(ins.address),
                    ins.mnemonic,ins.op_str,flush=True)
        print("CHECKPOINT370_TRACE_TAIL",
            [hex(pc) for pc in source_append_trace[-25:]],flush=True)
        raise
    finally:
        source_append_active[0]=False
    begin,end,capacity_bytes=struct.unpack(
        "<3Q",bytes(vm.uc.mem_read(pair_records+0x50,24)))
    assert begin and end==begin+28 and end<=capacity_bytes,(
        "original 28-byte source vector writer did not append one row",
        hex(begin),hex(end),hex(capacity_bytes),
        list(map(hex,source_append_trace[:80])))
    assert bytes(vm.uc.mem_read(begin,28))==source_point
    assert original_point_writer in source_append_trace
    assert bytes(vm.uc.mem_read(pair_records,0x50))==original_first_pair[:0x50]
    assert bytes(vm.uc.mem_read(pair_records+0x68,24))==bytes(24)
    # Genuine source-appended 28-byte row now causes the ORIGINAL solver
    # to enter its 28-byte path; no host-written vector header here.
    native_row_branch=execute("original source writer to solver 28-row",
        SOLVER_STOP,NONEMPTY_RESIDUAL_28_TARGET,setup_residual_probe)
    assert native_row_branch==nonempty28_trace
    assert bytes(vm.uc.mem_read(begin,28))==source_point
    native_point_append={
        "original_28byte_row_append_helper_pc":hex(original_point_writer),
        "original_28byte_row_append_native_return_x0":writer_return,
        "original_28byte_row_helper_executed":True,
        "original_source_row_content_test_supplied":True,
        "original_source_row_vector_header_test_supplied":False,
        "native_28byte_vector_stride":28,
        "native_28byte_vector_capacity_bytes":capacity_bytes-begin,
        "original_28byte_row_hex":source_point.hex(),
        "original_28byte_row_f32_bits":list(
            struct.unpack("<4I",source_point[:16])),
        "original_28byte_row_source_image_indices":list(
            struct.unpack("<ii",source_point[16:24])),
        "original_28byte_row_weight_f32_bits":struct.unpack(
            "<I",source_point[24:28])[0],
        "original_source_to_solver_28_nonempty_pc_sequence":
            [hex(pc) for pc in native_row_branch],
        "original_28byte_point_append_executed_with_matcher_generated_row":False,
        "native_original_fov_pair_source_restored_after_test":True,
        "original_append_pc_hook_count":len(source_append_trace),
    }
    # Additional native C++ vector GROWTH, not just its empty->one
    # allocation. Three distinct TEST-SUPPLIED rows exercise repeated
    # original 0x122384 appends and source-owned old-data relocation.
    source_rows=[source_point]
    original_point_row_header_progression=[
        {"row_count":1,"source_native_begin":hex(begin),
         "native_capacity_rows":(capacity_bytes-begin)//28,
         "original_first_row_hex":source_point.hex()}]
    for extra in [
        struct.pack("<4fiif",24.,16.,28.,17.,0,1,.125),
        struct.pack("<4fiif",50.,60.,48.,58.,0,1,.25)
    ]:
        row_storage=vm.alloc(28)
        vm.uc.mem_write(row_storage,extra)
        source_append_active[0]=True
        try:
            vm.call(original_point_writer,pair_records,row_storage)
        finally:
            source_append_active[0]=False
        source_rows.append(extra)
        begin_n,end_n,cap_n=struct.unpack(
            "<3Q",bytes(vm.uc.mem_read(pair_records+0x50,24)))
        count=len(source_rows)
        assert begin_n and end_n-begin_n==28*count
        assert cap_n>=end_n and (cap_n-begin_n)%28==0
        assert bytes(vm.uc.mem_read(begin_n,28*count))==b"".join(source_rows)
        original_point_row_header_progression.append({
            "row_count":count,
            "source_native_begin":hex(begin_n),
            "native_capacity_rows":(cap_n-begin_n)//28,
            "new_source_test_row_hex":extra.hex(),
        })
    multi_native_branch=execute("original 3-row vector to solver 28 nonempty",
        SOLVER_STOP,NONEMPTY_RESIDUAL_28_TARGET,setup_residual_probe)
    assert multi_native_branch==native_row_branch
    native_point_append["original_source_native_multirow_growth"]={
        "original_helper":"0x122384",
        "original_native_append_count":len(source_rows),
        "original_rows_test_supplied":True,
        "original_original_vector_headers_not_injected":True,
        "original_native_owned_source_rows_hex":[x.hex() for x in source_rows],
        "original_native_header_progression":original_point_row_header_progression,
        "original_status5_three_row_solver_entry_pc_sequence":
            [hex(p) for p in multi_native_branch],
        "original_native_point_writer_pc_hooks_total":len(source_append_trace),
    }
    vm.uc.mem_write(pair_records,original_first_pair)
    assert bytes(vm.uc.mem_read(pair_records,len(PAIRS)*128))==original_pair_records

    # Unlike checkpoint370's predecessor, join original AddImage-created
    # estimator+0xf8 records to the ORIGINAL finalizer's FOV+0x48 copy.
    # Do this AFTER original solver reads, preserving the prior join.
    def setup_finalizer():
        setup_common()
        vm.uc.reg_write(UC_ARM64_REG_X19,estimator)
        vm.uc.reg_write(UC_ARM64_REG_X22,0)
    finalizer_trace=execute("original estimator to FOV copy",
        FINALIZER_START,FINALIZER_STOP,setup_finalizer)
    assert ORIGINAL_PAIR_TO_FOV_COPY in finalizer_trace, (
        "native finalizer did not call original pair vector copy")
    source_start,source_end,source_cap=struct.unpack(
        "<QQQ",bytes(vm.uc.mem_read(pair_header,24)))
    assert (source_start,source_end,source_cap)==(
        pair_records,pair_records+len(PAIRS)*128,
        pair_records+pair_capacity*128)
    fov_start,fov_end,fov_cap=struct.unpack(
        "<QQQ",bytes(vm.uc.mem_read(fov_vector,24)))
    assert fov_start!=0 and fov_start!=source_start
    assert fov_end-fov_start==len(PAIRS)*128
    assert fov_cap-fov_start==len(PAIRS)*128
    fov_bytes=bytes(vm.uc.mem_read(fov_start,len(PAIRS)*128))
    assert fov_bytes==original_pair_records,(
        "original finalizer output differs from original AddImage records")
    assert bytes(vm.uc.mem_read(pair_records,len(PAIRS)*128))==original_pair_records
    assert bytes(vm.uc.mem_read(child_ptrs,capacity*8))==before_child_ptrs
    assert bytes(vm.uc.mem_read(meta_rows,capacity*36))==before_meta
    assert all(bytes(vm.uc.mem_read(c,0x38))==before
               for c,before in zip(cloned_children,before_children))
    copied_pairs=[]
    for j,item in enumerate(produced):
        record=fov_bytes[j*128:(j+1)*128]
        assert record==bytes.fromhex(item["source_original_pair_record_128_hex"])
        assert struct.unpack_from("<Iii",record,0x40)==(
            5,item["first_image_index"],item["second_image_index"])
        copied_pairs.append({
            "pair":j,
            "original_fov_record_128_hex":record.hex(),
            "source_created_pair_128_hex":item["source_original_pair_record_128_hex"],
            "fov_status_u32":struct.unpack_from("<I",record,0x40)[0],
            "fov_first_second_indices":list(struct.unpack_from("<ii",record,0x44)),
        })

    return {
        "checkpoint":374,
        "original_addimage_native_pose_getters_executed":True,
        "original_pair_matrices_test_supplied":False,
        "original_pose_metadata_test_supplied":True,
        "original_natural_matcher_to_pair_constructor_executed":False,
        "original_provider_pose_vtable_slot":hex(ORIGINAL_PROVIDER_VPTR+POSE_GETTER_SLOT_OFFSET),
        "original_provider_pose_getter_pc":hex(provider_pose_getter),
        "source_native_nonempty_residual_branch_probe":synthetic_nonempty_residuals,
        "source_original_point_row_append_probe":native_point_append,
        "original_provider_pose_vtable_relocation_verified":True,
        "source_original_empty_residual_for_native_created_pairs_executed":True,
        "source_original_empty_residual_branch_cases":len(PAIRS),
        "original_real_residual_model_callbacks_executed":False,
        "original_pair_to_fov_finalizer_native_executed":True,
        "original_fov_pair_copy_helper_native_executed":True,
        "original_fov_pairs_independently_owned":True,
        "original_fov_pairs_bitwise_identical_to_source":True,
        "original_fov_pair_copy_count":len(copied_pairs),
        "original_fov_pair_copy_pc_hooks_including_stop":len(finalizer_trace),
        "source_original_native_fov_pair_copy_cases":copied_pairs,"original_elf_sha256":SHA,
        "original_verified_opcode_pins":len(PINS),
        "original_verified_rel_vtable_slots":len(SLOTS),
        "original_fresh_camera_constructor_native_executed":True,
        "original_factory_model_source_clone_native_executed":True,
        "original_addimage_model_source_clone_native_executed":True,
        "original_provider_append_real_child_clone_native_executed":True,
        "original_solver_real_provider_and_two_child_getters_native_executed":True,
        "original_model_children_test_injected":False,
        "original_pair_records_test_injected":False,
        "original_addimage_pair_constructor_native_executed":True,
        "original_pair_status10_to5_source_patch_native_executed":True,
        "original_pair_append_source_native_executed":True,
        "original_solver_status_predicate_source_native_executed":True,
        "original_pair_vector_capacity_test_supplied":True,
        "original_pair_rotation_matrices_test_supplied":True,
        "original_pair_nested_member_copy_external_stub":True,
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
        "source_original_native_pair_creator_cases":produced,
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
    print("CHECKPOINT374_NATIVE_MULTI_POINT_ROW_GROWTH_SOLVER_BRANCH_PASS",
          len(PINS),len(SLOTS),
          len(report["source_original_native_capture_cases"]),
          len(report["source_original_native_pair_creator_cases"]),
          len(report["source_original_native_solver_pair_cases"]),
          len(report["source_original_native_fov_pair_copy_cases"]))

if __name__=="__main__":
    main()
