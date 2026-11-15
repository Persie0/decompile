"""Checkpoint458: original Ceres AddResidualBlock post-sort, through first parameter lookup BL.

This continues source-native checkpoint457 at actual return PC 0x1347b8.
Exact original binary branch and callsite gates are required. The first
0x133bd0 parameter-owner lookup is *not* executed in this checkpoint.
The imported free/malloc/memset boundaries use the existing declared VM
host service implementations; native Android bionic semantics are not proven.
"""
import hashlib
import struct
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec

from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC,UC_ARM64_REG_SP,
    UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
    UC_ARM64_REG_X8,UC_ARM64_REG_X9,UC_ARM64_REG_X19,
    UC_ARM64_REG_X21,UC_ARM64_REG_X22,UC_ARM64_REG_X23,
    UC_ARM64_REG_X24,UC_ARM64_REG_X25,UC_ARM64_REG_X26,
    UC_ARM64_REG_X27,UC_ARM64_REG_W1,UC_ARM64_REG_W2,
)
ENTRY=0x1347b8
FIRST_ADJACENT_PAIR=0x1347cc
FREE_BL=0x1347ec
IMPORTED_FREE=0x3f1a98
FREE_RETURN=0x1347f0
FRAME_INIT=0x134804
NEXT_ALLOC_BL=0x134818
IMPORTED_ALLOC=0x3f19f4
NEXT_ALLOC_RETURN=0x13481c
ZERO_BL=0x134830
IMPORTED_MEMSET=0x3fbba0
ZERO_RETURN=0x134834
LOOKUP_BL_STOP=0x134854
MAX_NATIVE_SOURCE_PCS=120
ALLOWED_CALLER_PCS={
    0x1347b8,0x1347bc,0x1347c0,0x1347c4,0x1347c8,
    0x1347cc,0x1347d0,0x1347d4,0x1347d8,0x1347dc,
    0x1347e4,0x1347e8,0x1347ec,0x1347f0,
    0x134804,0x134808,0x13480c,0x134810,0x134814,
    0x134818,0x13481c,0x134820,0x134824,0x134828,
    0x13482c,0x134830,0x134834,0x134838,0x13483c,
    0x134840,0x134844,0x134848,0x13484c,0x134850,
    0x134854,
}
PINS={
    ENTRY:("cbz","x26, #0x1347e4"),
    FIRST_ADJACENT_PAIR:("ldp","x10, x11, [x9, #-8]"),
    0x1347dc:("b.ne","#0x1347c4"),
    0x1347e0:("cbnz","x8, #0x134cb8"),
    FREE_BL:("bl","#0x3f1a98"),
    FREE_RETURN:("b","#0x134804"),
    FRAME_INIT:("stp","xzr, xzr, [sp, #0x48]"),
    NEXT_ALLOC_BL:("bl","#0x3f19f4"),
    ZERO_BL:("bl","#0x3fbba0"),
    LOOKUP_BL_STOP:("bl","#0x133bd0"),
}

def source_original_postsort_to_first_lookup_458(vm,solver_sp,*,source_parameter_bytes,
                                                  sorted_scratch_pointer,cost_owner,
                                                  loss_owner,point_source,pimpl_pointer,
                                                  aux216_pointer,parameter_459=False,tree_insert_460=False,
                                                  second_461=False,second_insert_462=False,third_463=False):
    assert not third_463 or second_insert_462, "463 requires source two-node tree"
    assert not second_insert_462 or second_461, "462 requires native second node"
    assert not second_461 or tree_insert_460, "461 requires first parameter tree registration"
    assert not tree_insert_460 or parameter_459, "460 requires native 459 first parameter node"
    uc=vm.uc
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0
    assert uc.reg_read(UC_ARM64_REG_X25)==sorted_scratch_pointer
    assert uc.reg_read(UC_ARM64_REG_X26)==32
    assert uc.reg_read(UC_ARM64_REG_X22)==4
    assert uc.reg_read(UC_ARM64_REG_X27)==16
    assert uc.reg_read(UC_ARM64_REG_X19)==pimpl_pointer
    assert uc.reg_read(UC_ARM64_REG_X21)==cost_owner
    assert uc.reg_read(UC_ARM64_REG_X23)==solver_sp+0x2b0
    assert len(source_parameter_bytes)==32
    four_original=struct.unpack("<4Q",source_parameter_bytes)
    sorted_four=struct.unpack("<4Q",bytes(uc.mem_read(sorted_scratch_pointer,32)))
    assert sorted_four==tuple(sorted(four_original)) and len(set(sorted_four))==4
    cost_before=bytes(uc.mem_read(cost_owner,56))
    loss_before=bytes(uc.mem_read(loss_owner,16))
    point_before=bytes(uc.mem_read(point_source,28))
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    aux_before=bytes(uc.mem_read(aux216_pointer,216))
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==source_parameter_bytes
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,pin in PINS.items():
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==pin,(
            "source-original post-sort opcode mismatch",hex(pc),pin,
            [(x.mnemonic,x.op_str) for x in ins])

    source_trace=[]
    imports=[]
    adjacent=[]
    new_array_ptr=None
    reached_stop=False
    def hook(u,pc,size,_):
        nonlocal new_array_ptr,reached_stop
        if len(source_trace)>=MAX_NATIVE_SOURCE_PCS:
            u.emu_stop()
            raise AssertionError(("source Ceres post-sort PC bound exceeded",
                                  [hex(x) for x in source_trace[-10:]]))
        source_trace.append(pc)
        if pc not in ALLOWED_CALLER_PCS and pc not in (
                IMPORTED_FREE,IMPORTED_ALLOC,IMPORTED_MEMSET):
            u.emu_stop()
            raise AssertionError(("unexpected source post-sort branch or import",
                                  hex(pc),[hex(x) for x in source_trace[-15:]]))
        if pc==ENTRY:
            assert len(source_trace)==1
        if pc==FIRST_ADJACENT_PAIR:
            array_index=len(adjacent)
            assert array_index<3
            assert u.reg_read(UC_ARM64_REG_X9)==sorted_scratch_pointer+8*(array_index+1)
            pair=struct.unpack("<2Q",bytes(uc.mem_read(
                u.reg_read(UC_ARM64_REG_X9)-8,16)))
            assert pair==(sorted_four[array_index],sorted_four[array_index+1])
            assert pair[0]<pair[1]
            adjacent.append([hex(v) for v in pair])
        if pc==FREE_BL:
            assert len(adjacent)==3 and u.reg_read(UC_ARM64_REG_X0)==sorted_scratch_pointer
        if pc==IMPORTED_FREE:
            assert u.reg_read(UC_ARM64_REG_X0)==sorted_scratch_pointer
            imports.append("free-host")
        if pc==FREE_RETURN:
            assert "free-host" in imports
        if pc==NEXT_ALLOC_BL:
            assert u.reg_read(UC_ARM64_REG_X0)==32
            assert u.reg_read(UC_ARM64_REG_X22)==4
            assert u.reg_read(UC_ARM64_REG_X27)==16
        if pc==IMPORTED_ALLOC:
            # The inherited VM allocator hook may already have replaced X0
            # with the returned heap pointer before this observer runs.
            # Source-requested size is pinned at the original 0x134818 BL,
            # while returned pointer ownership is checked at 0x13481c.
            imports.append("malloc-host")
        if pc==NEXT_ALLOC_RETURN:
            new_array_ptr=u.reg_read(UC_ARM64_REG_X0)
            assert new_array_ptr and new_array_ptr%16==0
            assert new_array_ptr!=sorted_scratch_pointer
        if pc==IMPORTED_MEMSET:
            assert new_array_ptr is not None
            assert u.reg_read(UC_ARM64_REG_X0)==new_array_ptr
            assert u.reg_read(UC_ARM64_REG_W1)==0
            assert u.reg_read(UC_ARM64_REG_X2)==32
            imports.append("memset-host")
        if pc==ZERO_RETURN:
            assert "memset-host" in imports
            assert bytes(uc.mem_read(new_array_ptr,32))==bytes(32)
        if pc==LOOKUP_BL_STOP:
            reached_stop=True
            u.emu_stop()

    h=uc.hook_add(UC_HOOK_CODE,hook)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=240)
    finally:
        uc.hook_del(h)
    assert reached_stop and uc.reg_read(UC_ARM64_REG_PC)==LOOKUP_BL_STOP
    assert imports==["free-host","malloc-host","memset-host"],imports
    assert len(adjacent)==3
    assert FREE_BL in source_trace and FREE_RETURN in source_trace
    assert FRAME_INIT in source_trace
    assert NEXT_ALLOC_BL in source_trace and NEXT_ALLOC_RETURN in source_trace
    assert ZERO_BL in source_trace and ZERO_RETURN in source_trace
    assert LOOKUP_BL_STOP==source_trace[-1]
    assert 0x134cb8 not in source_trace
    assert 0x1347f4 not in source_trace
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0
    assert uc.reg_read(UC_ARM64_REG_X19)==pimpl_pointer
    assert uc.reg_read(UC_ARM64_REG_X0)==pimpl_pointer
    assert uc.reg_read(UC_ARM64_REG_X1)==four_original[0]
    assert uc.reg_read(UC_ARM64_REG_W2)==4
    assert uc.reg_read(UC_ARM64_REG_X24)==0
    assert uc.reg_read(UC_ARM64_REG_X25)==4
    assert uc.reg_read(UC_ARM64_REG_X26)==0
    # New 4-entry temporary result vector: begin/end/cap addresses are
    # source-original stack writes. We do not inject any result owner.
    sp=solver_sp-0xd0
    assert struct.unpack("<3Q",bytes(uc.mem_read(sp+0x48,24)))==(
        new_array_ptr,new_array_ptr+32,new_array_ptr+32)
    assert bytes(uc.mem_read(new_array_ptr,32))==bytes(32)
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==source_parameter_bytes
    assert bytes(uc.mem_read(cost_owner,56))==cost_before
    assert bytes(uc.mem_read(loss_owner,16))==loss_before
    assert bytes(uc.mem_read(point_source,28))==point_before
    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    assert bytes(uc.mem_read(aux216_pointer,216))==aux_before
    first_parameter_459=None
    if parameter_459:
        assert uc.reg_read(UC_ARM64_REG_PC)==LOOKUP_BL_STOP
        source_459=(Path(__file__).resolve().parents[1] /
                    "checkpoint459/live_first_parameter_owner.py")
        spec_459=spec_from_file_location("photosphere_original_first_param_459",source_459)
        assert spec_459 and spec_459.loader
        mod_459=module_from_spec(spec_459)
        spec_459.loader.exec_module(mod_459)
        first_parameter_459=mod_459.source_original_first_parameter_owner_459(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            parameter_pointer=four_original[0],parameter_size=4,
            cost_owner=cost_owner,loss_owner=loss_owner,
            point_source=point_source,
            original_four_parameter_pointer_bytes=source_parameter_bytes,
            source_zero_buffer_pointer=new_array_ptr,
            source_zero_buffer_bytes_before=bytes(uc.mem_read(new_array_ptr,32)),
            tree_insert_460=tree_insert_460,second_461=second_461,
            second_insert_462=second_insert_462,third_463=third_463)
        assert first_parameter_459["original_first_parameter_native_tree_insertion_unexecuted"]
        assert first_parameter_459["original_first_parameter_80byte_malloc_BL_executed"]
    return {
        "checkpoint":458,
        "original_source_3_adjacent_sorted_unique_pointer_checks":len(adjacent),
        "original_source_native_duplicate_rejection_not_taken":True,
        "original_source_postsort_free_BL_executed":True,
        "original_source_free_import_host_substituted":True,
        "original_source_second_32byte_allocation_BL_executed":True,
        "original_source_second_allocation_host_mapped":True,
        "original_source_32byte_zero_memset_BL_executed":True,
        "original_source_memset_import_host_substituted":True,
        "original_source_parameter_result_pointer_buffer_32byte_zero_verified":True,
        "original_source_first_parameter_lookup_callsite_reached":hex(LOOKUP_BL_STOP),
        "original_source_first_parameter_lookup_unexecuted":True,
        "original_source_four_parameter_block_sizes":[4,4,2,1],
        "original_source_first_parameter_data_pointer_unchanged":True,
        "original_source_pimpl_at_first_lookup_verified":True,
        "original_source_problem_owner_heap_unchanged":True,
        "original_source_four_camera_parameter_input_bytes_unchanged":True,
        "original_source_first_point_observation_unchanged":True,
        "original_source_native_postsort_PC_trace":[hex(v) for v in source_trace],
        "original_source_next_parameter_buffer_address":hex(new_array_ptr),
        "original_source_next_parameter_buffer_sha256":hashlib.sha256(bytes(
            uc.mem_read(new_array_ptr,32))).hexdigest(),
        "original_source_residual_registration_unexecuted":True,
        "original_source_ceres_solver_unexecuted":True,
        "original_source_459_first_parameter_probe":first_parameter_459,
        "original_source_460_first_tree_insert_probe":(
            first_parameter_459.get("original_source_460_first_tree_insert_probe")
            if first_parameter_459 is not None else None),
        "original_source_461_second_parameter_probe":(
            first_parameter_459.get("original_source_461_second_parameter_probe")
            if first_parameter_459 is not None else None),
        "original_source_462_second_tree_insert_probe":(
            first_parameter_459.get("original_source_462_second_tree_insert_probe")
            if first_parameter_459 is not None else None),
        "original_source_463_third_parameter_probe": (
            first_parameter_459.get("original_source_463_third_parameter_probe")
            if first_parameter_459 is not None else None),
    }
