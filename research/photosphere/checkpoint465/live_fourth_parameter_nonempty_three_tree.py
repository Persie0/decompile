"""Checkpoint465: original fourth size-one Ceres parameter owner on three-node tree.

Continue source-original ARM64 caller at 0x134858 after verified checkpoint464
third lookup return. The original fourth parameter (stack solver_sp+0x4a8,
dimension 1) is strictly lower than the adjacent size-two third parameter
(solver_sp+0x4b0). Execute caller loop, source Ceres map search, original
overlap helper, and native 80-byte metadata initialization. STOP before
fourth RB-tree insertion at original 0x133ddc.

The original ELF, native camera, cost, loss, and parameter storage are not
patched. Imported malloc is still the explicit VM host allocator service.
"""
import hashlib
import struct
import os
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_X0,
    UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X19,
    UC_ARM64_REG_X20, UC_ARM64_REG_X21, UC_ARM64_REG_X22,
    UC_ARM64_REG_X24, UC_ARM64_REG_X25, UC_ARM64_REG_W0,
    UC_ARM64_REG_W1, UC_ARM64_REG_W2, UC_ARM64_REG_W3,
)

ENTRY = 0x134858
LOOKUP_CALL = 0x134854
LOOKUP_ENTRY = 0x133bd0
TREE_ROOT_CHECK = 0x133c00
TREE_COMPARE = 0x133c0c
OVERLAP_CALLS = {0x133d68, 0x133d84}
OVERLAP_ENTRY = 0x134004
OVERLAP_RETURN = 0x134048
OWNER_ALLOC_BL = 0x133d8c
IMPORT_MALLOC = 0x3f19f4
OWNER_ALLOC_RETURN = 0x133d90
STOP = 0x133ddc

CALLER_PCS = set(range(0x134840, 0x13486c, 4))
OWNER_PCS = (set(range(0x133bd0, 0x133ca8, 4))
             | set(range(0x133d28, 0x133de0, 4)))
OVERLAP_PCS = set(range(OVERLAP_ENTRY, OVERLAP_RETURN+4, 4))
PINS = {
    ENTRY: ("add", "x24, x24, #1"),
    0x134864: ("str", "x0, [x8, x26]"),
    0x134868: ("b.ne", "#0x134840"),
    LOOKUP_CALL: ("bl", "#0x133bd0"),
    LOOKUP_ENTRY: ("sub", "sp, sp, #0x60"),
    TREE_ROOT_CHECK: ("cbz", "x8, #0x133c70"),
    TREE_COMPARE: ("ldr", "x11, [x10, #0x20]"),
    0x133d68: ("bl", "#0x134004"),
    0x133d84: ("bl", "#0x134004"),
    OVERLAP_ENTRY: ("sub", "sp, sp, #0x40"),
    0x134038: ("b.eq", "#0x13404c"),
    OVERLAP_RETURN: ("ret", ""),
    0x133d88: ("mov", "w0, #0x50"),
    OWNER_ALLOC_BL: ("bl", "#0x3f19f4"),
    0x133da0: ("str", "x20, [x0]"),
    0x133da4: ("str", "w21, [x0, #8]"),
    0x133dd0: ("cbz", "w9, #0x133ddc"),
}

def source_original_fourth_parameter_owner_465(
        vm, solver_sp, *, pimpl_pointer,
        original_four_parameter_pointer_bytes,
        first_object_pointer, second_object_pointer, third_object_pointer,
        first_tree_pointer, second_tree_pointer, third_tree_pointer,
        three_owner_vector_pointer, parameter_result_buffer,
        cost_owner, loss_owner, point_source):
    uc = vm.uc
    caller_sp = solver_sp - 0xd0
    assert uc.reg_read(UC_ARM64_REG_PC) == ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP) == caller_sp
    assert uc.reg_read(UC_ARM64_REG_X0) == third_object_pointer
    assert uc.reg_read(UC_ARM64_REG_X24) == 2
    assert uc.reg_read(UC_ARM64_REG_X25) == 4
    a,b,c,d = struct.unpack("<4Q",original_four_parameter_pointer_bytes)
    assert d == solver_sp+0x4a8 and c == solver_sp+0x4b0
    assert d+8 == c and c+16 <= a < b
    assert bytes(uc.mem_read(solver_sp+0x2b0,32)) == original_four_parameter_pointer_bytes
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32))) == (
        first_object_pointer,second_object_pointer,0,0)

    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    assert struct.unpack_from("<3Q",pimpl_before,0x30) == (
        third_tree_pointer,first_tree_pointer,3)
    first_tree_before=bytes(uc.mem_read(first_tree_pointer,48))
    second_tree_before=bytes(uc.mem_read(second_tree_pointer,48))
    third_tree_before=bytes(uc.mem_read(third_tree_pointer,48))
    assert struct.unpack_from("<3Q",first_tree_before,0)==(
        third_tree_pointer,second_tree_pointer,pimpl_pointer+0x38)
    assert first_tree_before[24] == 1
    assert struct.unpack_from("<2Q",first_tree_before,32)==(a,first_object_pointer)
    assert struct.unpack_from("<3Q",second_tree_before,0)==(
        0,0,first_tree_pointer)
    assert second_tree_before[24] == 0
    assert struct.unpack_from("<2Q",second_tree_before,32)==(b,second_object_pointer)
    assert struct.unpack_from("<3Q",third_tree_before,0)==(
        0,0,first_tree_pointer)
    assert third_tree_before[24] == 0
    assert struct.unpack_from("<2Q",third_tree_before,32)==(c,third_object_pointer)
    original_owners=[bytes(uc.mem_read(p,80)) for p in (
        first_object_pointer,second_object_pointer,third_object_pointer)]
    assert [struct.unpack_from("<QI",x,0) for x in original_owners] == (
        [(a,4),(b,4),(c,2)])
    vector_owner=struct.unpack_from("<Q",pimpl_before,0x70)[0]
    assert vector_owner
    vector_header=bytes(uc.mem_read(vector_owner,56))
    assert struct.unpack_from("<3Q",vector_header,0)==(
        three_owner_vector_pointer,three_owner_vector_pointer+24,
        three_owner_vector_pointer+32)
    used_vector=bytes(uc.mem_read(three_owner_vector_pointer,32))
    assert struct.unpack_from("<3Q",used_vector,0)==(
        first_object_pointer,second_object_pointer,third_object_pointer)
    cost_before=bytes(uc.mem_read(cost_owner,56))
    loss_before=bytes(uc.mem_read(loss_owner,16))
    point_before=bytes(uc.mem_read(point_source,28))

    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,pin in PINS.items():
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==pin,(
            "checkpoint465 original Ceres opcode mismatch",hex(pc),pin,
            [(x.mnemonic,x.op_str) for x in ins])

    pcs=[]
    caller_pcs=[]
    tree_checks=0
    tree_compares=0
    overlap_calls=[]
    overlap_returns=0
    malloc_calls=0
    fourth_object=None
    reached=False
    def observe(u,pc,size,_):
        nonlocal tree_checks,tree_compares,overlap_returns
        nonlocal malloc_calls,fourth_object,reached
        pcs.append(pc)
        if len(pcs)>420 or pc not in CALLER_PCS|OWNER_PCS|OVERLAP_PCS|{IMPORT_MALLOC}:
            u.emu_stop()
            raise AssertionError(("checkpoint465 unverified original Ceres PC",
                hex(pc),[hex(x) for x in pcs[-32:]]))
        if pc in CALLER_PCS:caller_pcs.append(pc)
        if pc==0x134864:
            assert u.reg_read(UC_ARM64_REG_X0)==third_object_pointer
            assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==(
                first_object_pointer,second_object_pointer,0,0)
        if pc==LOOKUP_CALL:
            assert u.reg_read(UC_ARM64_REG_X0)==pimpl_pointer
            assert u.reg_read(UC_ARM64_REG_X1)==d
            assert u.reg_read(UC_ARM64_REG_W2)==1
            assert u.reg_read(UC_ARM64_REG_X24)==3
            assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==(
                first_object_pointer,second_object_pointer,third_object_pointer,0)
        if pc==LOOKUP_ENTRY:
            assert u.reg_read(UC_ARM64_REG_X0)==pimpl_pointer
            assert u.reg_read(UC_ARM64_REG_X1)==d
        if pc==TREE_ROOT_CHECK:
            tree_checks+=1
            assert u.reg_read(UC_ARM64_REG_X19)==pimpl_pointer
            assert u.reg_read(UC_ARM64_REG_X20)==d
            assert struct.unpack("<3Q",bytes(uc.mem_read(pimpl_pointer+0x30,24)))==(
                third_tree_pointer,first_tree_pointer,3)
        if pc==TREE_COMPARE:
            tree_compares+=1
            assert tree_checks==1
        if pc in OVERLAP_CALLS:
            assert tree_compares>=1
            assert u.reg_read(UC_ARM64_REG_X0) in (a,b,c)
            assert u.reg_read(UC_ARM64_REG_X2)==d
            assert u.reg_read(UC_ARM64_REG_W1) in (2,4)
            assert u.reg_read(UC_ARM64_REG_W3)==1
        if pc==OVERLAP_ENTRY:
            existing=u.reg_read(UC_ARM64_REG_X0)
            existing_size=u.reg_read(UC_ARM64_REG_W1)
            assert (existing,existing_size) in ((a,4),(b,4),(c,2))
            assert u.reg_read(UC_ARM64_REG_X2)==d
            assert u.reg_read(UC_ARM64_REG_W3)==1
            assert d+8 <= existing or existing+existing_size*8<=d,(
                "source-original fourth Ceres parameter overlaps source owner",
                hex(d),hex(existing),existing_size)
            overlap_calls.append(existing)
        if pc==OVERLAP_RETURN:
            assert pcs[-18:] == list(range(OVERLAP_ENTRY,OVERLAP_RETURN+4,4)),(
                "checkpoint465 original overlap throw path unexpectedly taken",
                [hex(x) for x in pcs[-24:]])
            overlap_returns+=1
        if pc==OWNER_ALLOC_BL:
            assert tree_checks==1 and tree_compares>=2
            assert len(overlap_calls)==overlap_returns>=1
            assert u.reg_read(UC_ARM64_REG_W0)==80
            assert u.reg_read(UC_ARM64_REG_X20)==d
            assert u.reg_read(UC_ARM64_REG_X21)==1
        if pc==IMPORT_MALLOC:
            malloc_calls+=1
            assert malloc_calls==1
        if pc==OWNER_ALLOC_RETURN:
            assert malloc_calls==1
            fourth_object=u.reg_read(UC_ARM64_REG_X0)
            assert fourth_object and fourth_object%16==0
            assert fourth_object not in (
                first_object_pointer,second_object_pointer,third_object_pointer,
                first_tree_pointer,second_tree_pointer,third_tree_pointer,
                three_owner_vector_pointer)
        if pc==STOP:
            reached=True
            u.emu_stop()

    hook=uc.hook_add(UC_HOOK_CODE,observe)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=450)
    finally:
        uc.hook_del(hook)
    assert reached and uc.reg_read(UC_ARM64_REG_PC)==STOP
    assert pcs[0]==ENTRY and pcs[-1]==STOP
    assert pcs.count(LOOKUP_CALL)==pcs.count(LOOKUP_ENTRY)==1
    assert tree_checks==1 and tree_compares>=2
    assert len(overlap_calls)==overlap_returns>=1
    assert c in overlap_calls,(
        "original source immediate successor for fourth stack parameter not checked",
        [hex(x) for x in overlap_calls])
    assert malloc_calls==1 and fourth_object is not None
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp-0x60
    assert uc.reg_read(UC_ARM64_REG_X19)==pimpl_pointer
    assert uc.reg_read(UC_ARM64_REG_X20)==d
    assert uc.reg_read(UC_ARM64_REG_X21)==1
    assert uc.reg_read(UC_ARM64_REG_X22)==fourth_object
    created=bytes(uc.mem_read(fourth_object,80))
    assert struct.unpack_from("<QI",created,0)==(d,1)
    assert created[12]==0
    assert struct.unpack_from("<Q",created,16)[0]==0
    assert struct.unpack_from("<Q",created,24)[0]==d
    assert struct.unpack_from("<Q",created,32)[0]==0
    assert struct.unpack_from("<I",created,40)[0]==3
    assert created[44:52]==b"\xff"*8
    assert struct.unpack_from("<3Q",created,56)==(0,0,0)

    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    assert bytes(uc.mem_read(first_tree_pointer,48))==first_tree_before
    assert bytes(uc.mem_read(second_tree_pointer,48))==second_tree_before
    assert bytes(uc.mem_read(third_tree_pointer,48))==third_tree_before
    for p,expected in zip(
            (first_object_pointer,second_object_pointer,third_object_pointer),
            original_owners):
        assert bytes(uc.mem_read(p,80))==expected
    assert bytes(uc.mem_read(vector_owner,56))==vector_header
    assert bytes(uc.mem_read(three_owner_vector_pointer,32))==used_vector
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==(
        first_object_pointer,second_object_pointer,third_object_pointer,0)
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert bytes(uc.mem_read(cost_owner,56))==cost_before
    assert bytes(uc.mem_read(loss_owner,16))==loss_before
    assert bytes(uc.mem_read(point_source,28))==point_before
    # All checkpoint465 pre-insertion checks above have completed. The
    # opt-in checkpoint466 executes genuine source instructions from that
    # exact stop, without modifying the 465 pre-insertion receipt.
    fourth_tree_466=None
    if (os.environ.get("PHOTOSPHERE_FOURTH_CERES466")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES467")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES468")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES469")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES470")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES471")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES472")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES473")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES474")=="1"):
        source466=(Path(__file__).resolve().parents[1] /
                   "checkpoint466/live_fourth_parameter_tree_insert.py")
        spec466=spec_from_file_location("photosphere_fourth_tree_466",source466)
        assert spec466 and spec466.loader
        module466=module_from_spec(spec466)
        spec466.loader.exec_module(module466)
        fourth_tree_466=module466.source_original_fourth_parameter_tree_insert_466(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            original_four_parameter_pointer_bytes=original_four_parameter_pointer_bytes,
            first_object_pointer=first_object_pointer,
            second_object_pointer=second_object_pointer,
            third_object_pointer=third_object_pointer,
            fourth_object_pointer=fourth_object,
            first_tree_pointer=first_tree_pointer,
            second_tree_pointer=second_tree_pointer,
            third_tree_pointer=third_tree_pointer,
            three_owner_vector_pointer=three_owner_vector_pointer,
            parameter_result_buffer=parameter_result_buffer,
            cost_owner=cost_owner,loss_owner=loss_owner,point_source=point_source)
        assert fourth_tree_466["original_fourth_tree_native_lookup_return_executed"]
        assert fourth_tree_466["original_fourth_tree_original_caller_stop_pc"]=="0x134858"
    return {
        "checkpoint":465,
        "original_source_466_fourth_tree_insert_probe":fourth_tree_466,
        "original_fourth_parameter_caller_advance_executed":True,
        "original_fourth_parameter_native_lookup_executed":True,
        "original_fourth_parameter_three_node_tree_traversed":True,
        "original_fourth_parameter_original_overlap_helper_executed":True,
        "original_fourth_parameter_adjacent_third_nonoverlap_verified":True,
        "original_fourth_parameter_dimension_one":True,
        "original_fourth_parameter_original_80byte_allocator_BL_executed":True,
        "original_fourth_parameter_native_80byte_metadata_initialized":True,
        "original_fourth_parameter_tree_count_still_three":True,
        "original_fourth_parameter_existing_three_tree_nodes_unchanged":True,
        "original_fourth_parameter_existing_three_80byte_objects_unchanged":True,
        "original_fourth_parameter_existing_three_owner_vector_unchanged":True,
        "original_fourth_parameter_native_result_array_three_pointers":True,
        "original_fourth_parameter_input_point_cost_loss_unchanged":True,
        "original_fourth_parameter_80byte_pointer":hex(fourth_object),
        "original_fourth_parameter_80byte_sha256":hashlib.sha256(created).hexdigest(),
        "original_fourth_parameter_overlap_checked_keys":[hex(x) for x in overlap_calls],
        "original_fourth_parameter_native_pc_trace":[hex(x) for x in pcs],
        "original_fourth_parameter_native_caller_pc_trace":[hex(x) for x in caller_pcs],
        "original_fourth_parameter_native_insertion_stop_pc":hex(STOP),
        "original_fourth_parameter_native_tree_insertion_unexecuted":True,
        "original_ceres_residual_registration_unexecuted":True,
        "original_ceres_optimizer_unexecuted":True,
    }
