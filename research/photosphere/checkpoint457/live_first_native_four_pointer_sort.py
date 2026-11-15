"""Checkpoint457: source-native small-span pointer sort on original four-image VM.

This resumes at actual original Ceres caller 0x1347b4 after checkpoint456's
32-byte original-allocator and host-imported memmove. It executes the actual
0x3cedb0 sort dispatch, its original four-item rodata-selected branch
0x3cf0e0 and returns only to 0x1347b8; no residual registration proceeds.
"""
import hashlib
import struct
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_X0,
    UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X8,
    UC_ARM64_REG_X10, UC_ARM64_REG_X25,
)
SORT_CALL = 0x1347b4
SORT_ENTRY = 0x3cedb0
SMALL_COUNT_BRANCH = 0x3cedf4
SMALL_SORT_ENTRY = 0x3cf080
DISPATCH_BR = 0x3cf094
FOUR_SORT_ENTRY = 0x3cf0e0
SORT_EPILOGUE = 0x3cf2f0
SORT_RET = 0x3cf30c
CALLER_RETURN_STOP = 0x1347b8
JUMP_TABLE_ADDRESS = 0x917f4
JUMP_TABLE_EXPECTED = bytes((0x96, 0x96, 0x00, 0x08, 0x12, 0x26))
JUMP_BASE = 0x3cf098
MAX_SOURCE_INSTRUCTIONS = 300
PINS = {
    SORT_CALL:("bl","#0x3cedb0"),
    SORT_ENTRY:("paciasp",""),
    0x3cedec:("asr","x8, x9, #3"),
    0x3cedf0:("cmp","x8, #5"),
    SMALL_COUNT_BRANCH:("b.ls","#0x3cf080"),
    SMALL_SORT_ENTRY:("adrp","x9, #0x91000"),
    DISPATCH_BR:("br","x10"),
    FOUR_SORT_ENTRY:("bti","j"),
    SORT_EPILOGUE:("bti","j"),
    0x3cf308:("autiasp",""),
    SORT_RET:("ret",""),
}
def source_original_small_four_pointer_sort_457(
        vm, solver_sp, *, original_pointer_bytes, scratch_pointer,
        cost_owner, loss_owner, point_source, pimpl_pointer, aux216_pointer,
        postsort_458=False,parameter_459=False,tree_insert_460=False,
        second_461=False,second_insert_462=False,third_463=False):
    assert not third_463 or second_insert_462, "463 requires source two-node tree"
    assert not second_insert_462 or second_461, "462 requires second native node"
    assert not second_461 or tree_insert_460, "461 requires native first source tree"
    assert not tree_insert_460 or parameter_459, "460 requires native 459 node"
    assert not parameter_459 or postsort_458, "459 requires 458 source handoff"
    uc=vm.uc
    assert uc.reg_read(UC_ARM64_REG_PC)==SORT_CALL
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0
    assert uc.reg_read(UC_ARM64_REG_X0)==scratch_pointer
    assert uc.reg_read(UC_ARM64_REG_X1)==scratch_pointer+32
    assert uc.reg_read(UC_ARM64_REG_X2)==solver_sp-0xd0+0x30
    assert uc.reg_read(UC_ARM64_REG_X25)==scratch_pointer
    assert len(original_pointer_bytes)==32
    assert bytes(uc.mem_read(scratch_pointer,32))==original_pointer_bytes
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_pointer_bytes
    # Source-original jump-table indexes correspond to element count, so 4
    # selects 0x3cf0e0 (index 5 would be 0x3cf130).
    jump_bytes=bytes(uc.mem_read(JUMP_TABLE_ADDRESS,6))
    assert jump_bytes==JUMP_TABLE_EXPECTED, ("source-native sort rodata mismatch",jump_bytes.hex())
    assert JUMP_BASE + jump_bytes[4]*4 == FOUR_SORT_ENTRY
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,expected in PINS.items():
        ops=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ops)==1 and (ops[0].mnemonic,ops[0].op_str)==expected,(
            "native sort opcode pin failure",hex(pc),expected,
            [(x.mnemonic,x.op_str) for x in ops])
    old_cost=bytes(uc.mem_read(cost_owner,56))
    old_loss=bytes(uc.mem_read(loss_owner,16))
    old_point=bytes(uc.mem_read(point_source,28))
    old_pimpl=bytes(uc.mem_read(pimpl_pointer,192))
    old_aux=bytes(uc.mem_read(aux216_pointer,216))
    old_source_params=bytes(uc.mem_read(solver_sp+0x2b0,32))
    source_pcs=[]
    reached_stop=False
    def trace(u,pc,size,_):
        nonlocal reached_stop
        if len(source_pcs)>=MAX_SOURCE_INSTRUCTIONS:
            u.emu_stop()
            raise AssertionError(("original small-sort exceeded fixed instruction bound",source_pcs[-10:]))
        source_pcs.append(pc)
        allowed=(
            pc in (SORT_CALL,CALLER_RETURN_STOP)
            or SORT_ENTRY<=pc<=SMALL_COUNT_BRANCH
            or SMALL_SORT_ENTRY<=pc<=SORT_RET
        )
        if not allowed:
            u.emu_stop()
            raise AssertionError(("original native four-item sort escaped audited source windows",
                                  hex(pc),[hex(x) for x in source_pcs[-15:]]))
        if pc==SORT_CALL:
            assert len(source_pcs)==1
        if pc==SMALL_COUNT_BRANCH:
            assert u.reg_read(UC_ARM64_REG_X8)==4
        if pc==DISPATCH_BR:
            assert u.reg_read(UC_ARM64_REG_X8)==4
            assert u.reg_read(UC_ARM64_REG_X10)==FOUR_SORT_ENTRY
        if pc==CALLER_RETURN_STOP:
            reached_stop=True
            u.emu_stop()
    hook=uc.hook_add(UC_HOOK_CODE,trace)
    try:
        uc.emu_start(SORT_CALL,vm.ns["RET"],timeout=5_000_000,count=400)
    finally:
        uc.hook_del(hook)
    assert reached_stop and uc.reg_read(UC_ARM64_REG_PC)==CALLER_RETURN_STOP
    assert source_pcs[0:2]==[SORT_CALL,SORT_ENTRY]
    assert SMALL_COUNT_BRANCH in source_pcs
    assert SMALL_SORT_ENTRY in source_pcs
    assert DISPATCH_BR in source_pcs and FOUR_SORT_ENTRY in source_pcs
    assert SORT_EPILOGUE in source_pcs and SORT_RET in source_pcs
    assert 0x3cf130 not in source_pcs, "unexpected original five-element sort path"
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0, "native sort did not restore SP"
    expected=sorted(struct.unpack("<4Q",original_pointer_bytes))
    result=struct.unpack("<4Q",bytes(uc.mem_read(scratch_pointer,32)))
    assert result==tuple(expected),("original four-pointer sorting mismatch",
                                    [hex(x) for x in result],
                                    [hex(x) for x in expected])
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==old_source_params
    assert bytes(uc.mem_read(cost_owner,56))==old_cost
    assert bytes(uc.mem_read(loss_owner,16))==old_loss
    assert bytes(uc.mem_read(point_source,28))==old_point
    assert bytes(uc.mem_read(pimpl_pointer,192))==old_pimpl
    assert bytes(uc.mem_read(aux216_pointer,216))==old_aux
    original_sorted_sha256=hashlib.sha256(bytes(uc.mem_read(scratch_pointer,32))).hexdigest()
    postsort_receipt_458=None
    if postsort_458:
        source_458=(Path(__file__).resolve().parents[1] /
                    "checkpoint458/live_original_postsort_to_lookup.py")
        spec_458=spec_from_file_location("photosphere_original_postsort_458",source_458)
        assert spec_458 and spec_458.loader
        mod_458=module_from_spec(spec_458)
        spec_458.loader.exec_module(mod_458)
        postsort_receipt_458=mod_458.source_original_postsort_to_first_lookup_458(
            vm,solver_sp,source_parameter_bytes=original_pointer_bytes,
            sorted_scratch_pointer=scratch_pointer,cost_owner=cost_owner,
            loss_owner=loss_owner,point_source=point_source,
            pimpl_pointer=pimpl_pointer,aux216_pointer=aux216_pointer,
            parameter_459=parameter_459,tree_insert_460=tree_insert_460,
            second_461=second_461,second_insert_462=second_insert_462,third_463=third_463)
        assert postsort_receipt_458["original_source_first_parameter_lookup_unexecuted"]
        assert postsort_receipt_458["original_source_3_adjacent_sorted_unique_pointer_checks"]==3
    return {
        "checkpoint":457,
        "source_original_sort_callsite_executed":True,
        "source_original_sort_entry_executed":True,
        "source_original_small_sort_rodata_jump_table_native_read":True,
        "source_original_four_pointer_dispatch_target":hex(FOUR_SORT_ENTRY),
        "source_original_four_pointer_short_branch_taken":True,
        "source_original_four_pointer_sorted_ascending_verified":True,
        "source_original_ceres_native_sort_return_pc":hex(CALLER_RETURN_STOP),
        "source_original_sort_stack_restored":True,
        "source_original_original_parameter_input_unchanged":True,
        "source_original_native_problem_owner_unchanged":True,
        "source_original_native_pimpl_unchanged":True,
        "source_original_native_aux216_unchanged":True,
        "source_original_source_observation_unchanged":True,
        "source_original_sorted_pointer_sha256":original_sorted_sha256,
        "source_original_native_sort_executed_pcs":[hex(p) for p in source_pcs],
        "source_original_first_parameter_lookup_executed":False,
        "source_original_residual_registration_completed":False,
        "source_original_ceres_optimizer_unexecuted":True,
        "source_original_458_postsort_probe":postsort_receipt_458,
        "source_original_459_first_parameter_probe":(
            postsort_receipt_458.get("original_source_459_first_parameter_probe")
            if postsort_receipt_458 is not None else None),
        "source_original_460_first_tree_insert_probe":(
            postsort_receipt_458.get("original_source_460_first_tree_insert_probe")
            if postsort_receipt_458 is not None else None),
        "source_original_461_second_parameter_probe":(
            postsort_receipt_458.get("original_source_461_second_parameter_probe")
            if postsort_receipt_458 is not None else None),
        "source_original_462_second_tree_insert_probe":(
            postsort_receipt_458.get("original_source_462_second_tree_insert_probe")
            if postsort_receipt_458 is not None else None),
        "source_original_463_third_parameter_probe": (
            postsort_receipt_458.get("original_source_463_third_parameter_probe")
            if postsort_receipt_458 is not None else None),
    }
