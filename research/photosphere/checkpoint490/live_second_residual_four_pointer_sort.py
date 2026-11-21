"""Checkpoint490: original four-pointer Ceres sort on the live second residual.

Checkpoint489 executed original 32-byte allocation and imported memmove
using the same GCam 8.8.225 native VM that contains a first registered
Ceres residual. Execute the ORIGINAL 0x1347b4 BL -> 0x3cedb0
four-element table dispatch 0x3cf0e0, including PAC/autiasp and the
source sort. Stop at the original caller 0x1347b8 BEFORE it executes.
No second residual registration, original Bionic import, or optimizer.
"""
import hashlib
import struct
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC,UC_ARM64_REG_SP,UC_ARM64_REG_X0,
    UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X8,
    UC_ARM64_REG_X10,UC_ARM64_REG_X19,UC_ARM64_REG_X20,
    UC_ARM64_REG_X21,UC_ARM64_REG_X22,UC_ARM64_REG_X23,
    UC_ARM64_REG_X25,UC_ARM64_REG_X26,UC_ARM64_REG_X28,
)
CALL=0x1347b4
SORT_ENTRY=0x3cedb0
SMALL_COUNT_BRANCH=0x3cedf4
SMALL_SORT_ENTRY=0x3cf080
DISPATCH_BR=0x3cf094
FOUR_ENTRY=0x3cf0e0
SORT_EPILOGUE=0x3cf2f0
SORT_RET=0x3cf30c
RETURN=0x1347b8
JUMP_TABLE=0x917f4
JUMP_BYTES=bytes((0x96,0x96,0,8,0x12,0x26))
JUMP_BASE=0x3cf098
LIMIT=300

PINS={
    CALL:("bl","#0x3cedb0"),
    SORT_ENTRY:("paciasp",""),
    0x3cedec:("asr","x8, x9, #3"),
    0x3cedf0:("cmp","x8, #5"),
    SMALL_COUNT_BRANCH:("b.ls","#0x3cf080"),
    SMALL_SORT_ENTRY:("adrp","x9, #0x91000"),
    DISPATCH_BR:("br","x10"),
    FOUR_ENTRY:("bti","j"),
    SORT_EPILOGUE:("bti","j"),
    0x3cf308:("autiasp",""),
    SORT_RET:("ret",""),
    RETURN:("cbz","x26, #0x1347e4"),
}

def source_original_second_residual_four_pointer_sort_490(
        vm,solver_sp,*,scratch_pointer,source_parameter_bytes,
        pimpl_pointer,first_node_pointer,loss_node_pointer,
        cost_owner,loss_owner,second_owner_pointer,
        second_param_sizes_pointer,second_huber_pointer,
        second_cost_data_pointer,original_row_pointer,
        protected_snapshots):
    uc=vm.uc
    assert uc.reg_read(UC_ARM64_REG_PC)==CALL
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0
    assert uc.reg_read(UC_ARM64_REG_X0)==scratch_pointer
    assert uc.reg_read(UC_ARM64_REG_X1)==scratch_pointer+32
    assert uc.reg_read(UC_ARM64_REG_X2)==solver_sp-0xa0
    assert uc.reg_read(UC_ARM64_REG_X25)==scratch_pointer
    assert uc.reg_read(UC_ARM64_REG_X26)==32
    assert uc.reg_read(UC_ARM64_REG_X28)==4
    assert uc.reg_read(UC_ARM64_REG_X19)==pimpl_pointer
    assert uc.reg_read(UC_ARM64_REG_X20)==second_huber_pointer
    assert uc.reg_read(UC_ARM64_REG_X21)==second_owner_pointer
    assert uc.reg_read(UC_ARM64_REG_X22)==4
    assert uc.reg_read(UC_ARM64_REG_X23)==solver_sp+0x2b0
    assert len(source_parameter_bytes)==32
    assert bytes(uc.mem_read(scratch_pointer,32))==source_parameter_bytes
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==source_parameter_bytes
    original_pointers=struct.unpack("<4Q",source_parameter_bytes)
    assert len(set(original_pointers))==4
    assert all(original_pointers)
    expected_pointers=tuple(sorted(original_pointers))
    assert expected_pointers!=original_pointers,(
        "checkpoint490 source parameters unexpectedly already sorted",
        [hex(p) for p in original_pointers])

    jump=bytes(uc.mem_read(JUMP_TABLE,6))
    assert jump==JUMP_BYTES,("checkpoint490 original jump-table bytes",jump.hex())
    assert JUMP_BASE+jump[4]*4==FOUR_ENTRY
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    def decode(pc):
        inst=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(inst)==1,("checkpoint490 original ARM64 decode",hex(pc))
        return inst[0]
    for pc,expected in PINS.items():
        ins=decode(pc)
        assert (ins.mnemonic,ins.op_str)==expected,(
            "checkpoint490 original-source opcode differs",hex(pc),
            (ins.mnemonic,ins.op_str),expected)

    watched=[
        (pimpl_pointer,192,"ceres_problem_first_residual"),
        (first_node_pointer,48,"first_cost_tree_node"),
        (loss_node_pointer,48,"first_huber_tree_node"),
        (second_owner_pointer,56,"second_cost_wrapper"),
        (second_param_sizes_pointer,16,"second_size_array"),
        (second_huber_pointer,24,"second_huber_loss"),
        (second_cost_data_pointer,40,"second_cost_data"),
        (original_row_pointer,28,"native_second_matcher_row"),
        (solver_sp+0x2b0,32,"native_original_parameter_pointer_array"),
        (solver_sp+0x4a0,8,"native_problem_wrapper"),
    ]
    watched += [(p,len(b),f"native_first_residual_predecessor_{i}")
                for i,(p,b) in enumerate(protected_snapshots)]
    original_snapshots=[
        (ptr,length,label,bytes(uc.mem_read(ptr,length)))
        for ptr,length,label in watched]
    source_pc=[]
    source_opcodes=[]
    native_writes=[]
    scratch_writes=[]
    stack_writes=[]
    protected_writes=[]
    branch_count=None
    dispatch_target=None
    returned=False
    def on_code(u,pc,size,_):
        nonlocal branch_count,dispatch_target,returned
        if len(source_pc)>=LIMIT:
            u.emu_stop()
            raise AssertionError(("checkpoint490 source sort exceeded limit",source_pc[-12:]))
        source_pc.append(pc)
        allowed=(
            pc in (CALL,RETURN) or
            SORT_ENTRY<=pc<=SMALL_COUNT_BRANCH or
            SMALL_SORT_ENTRY<=pc<=SORT_RET)
        if not allowed:
            u.emu_stop()
            raise AssertionError((
                "checkpoint490 source sorter left verified native range",
                hex(pc),[hex(x) for x in source_pc[-14:]]))
        if pc==RETURN:
            assert source_pc[0:2]==[CALL,SORT_ENTRY]
            assert SMALL_COUNT_BRANCH in source_pc
            assert SMALL_SORT_ENTRY in source_pc
            assert DISPATCH_BR in source_pc
            assert FOUR_ENTRY in source_pc
            assert SORT_EPILOGUE in source_pc
            assert SORT_RET in source_pc
            assert 0x3cf130 not in source_pc
            returned=True
            u.emu_stop()
            return
        ins=decode(pc)
        source_opcodes.append([hex(pc),ins.mnemonic,ins.op_str])
        if pc==DISPATCH_BR:
            assert u.reg_read(UC_ARM64_REG_X8)==4
            dispatch_target=u.reg_read(UC_ARM64_REG_X10)
            assert dispatch_target==FOUR_ENTRY
        if pc==SMALL_COUNT_BRANCH:
            branch_count=u.reg_read(UC_ARM64_REG_X8)
            assert branch_count==4
    def on_write(u,access,address,size,value,_):
        pc=u.reg_read(UC_ARM64_REG_PC)
        entry={"pc":hex(pc),"address":hex(address),
               "size":size,"value":hex(value)}
        native_writes.append(entry)
        assert len(native_writes)<=160,(
            "checkpoint490 unexpected native sort write count",len(native_writes))
        ranges=[label for ptr,n,label,_ in original_snapshots
                if address<ptr+n and address+size>ptr]
        if ranges:
            protected_writes.append({**entry,"regions":ranges})
        if scratch_pointer<=address and address+size<=scratch_pointer+32:
            scratch_writes.append(entry)
        elif solver_sp-0x500<=address and address+size<=solver_sp:
            stack_writes.append(entry)
        else:
            raise AssertionError((
                "checkpoint490 original sort wrote outside scratch and call frame",
                entry))
    ch=uc.hook_add(UC_HOOK_CODE,on_code)
    wh=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    try:
        uc.emu_start(CALL,vm.ns["RET"],timeout=5_000_000,count=400)
    finally:
        uc.hook_del(wh)
        uc.hook_del(ch)
    assert returned and uc.reg_read(UC_ARM64_REG_PC)==RETURN
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0
    assert source_pc[0:2]==[CALL,SORT_ENTRY]
    assert source_pc[-2:]==[SORT_RET,RETURN]
    assert branch_count==4 and dispatch_target==FOUR_ENTRY
    assert source_pc.count(FOUR_ENTRY)==1
    assert source_pc.count(DISPATCH_BR)==1
    assert len(source_pc)<LIMIT
    assert scratch_writes,(
        "checkpoint490 original sorter did not change any native scratch bytes")
    after=bytes(uc.mem_read(scratch_pointer,32))
    actual_pointers=struct.unpack("<4Q",after)
    assert actual_pointers==expected_pointers,(
        "checkpoint490 original four-pointer sorter wrong permutation",
        [hex(x) for x in actual_pointers],
        [hex(x) for x in expected_pointers])
    assert sorted(actual_pointers)==sorted(original_pointers)
    assert uc.reg_read(UC_ARM64_REG_X25)==scratch_pointer
    assert uc.reg_read(UC_ARM64_REG_X26)==32
    for ptr,length,label,before in original_snapshots:
        assert bytes(uc.mem_read(ptr,length))==before,(
            "checkpoint490 changed previously registered native Ceres state",
            label,hex(ptr))
    assert not protected_writes,(
        "checkpoint490 original sort wrote protected state",protected_writes)
    return {
        "checkpoint":490,
        "source_original_sort_callsite":hex(CALL),
        "source_original_sort_entry":hex(SORT_ENTRY),
        "source_original_four_pointer_dispatch_target":hex(FOUR_ENTRY),
        "source_original_four_pointer_jump_table_address":hex(JUMP_TABLE),
        "source_original_four_pointer_jump_table_bytes":jump.hex(),
        "source_original_four_pointer_jump_table_entry_source_verified":True,
        "source_original_sort_native_branch_count":branch_count,
        "source_original_sort_native_dispatch_target":hex(dispatch_target),
        "source_original_sort_return_pc":hex(RETURN),
        "source_original_sort_return_pc_unexecuted":True,
        "source_original_second_sort_native_executed":True,
        "source_original_sort_stack_restored":True,
        "source_original_second_original_pointer_order":[hex(p) for p in original_pointers],
        "source_original_second_expected_sorted_pointers":[hex(p) for p in expected_pointers],
        "source_original_second_actual_sorted_pointers":[hex(p) for p in actual_pointers],
        "source_original_second_sort_byte_exact":True,
        "source_original_second_unsorted_sha256":
            hashlib.sha256(source_parameter_bytes).hexdigest(),
        "source_original_second_sorted_sha256":hashlib.sha256(after).hexdigest(),
        "source_original_second_sorted_32bytes":after.hex(),
        "source_original_second_native_sort_pc_trace":[hex(pc) for pc in source_pc],
        "source_original_second_native_sort_opcode_trace":source_opcodes,
        "source_original_second_native_sort_write_trace":native_writes,
        "source_original_second_native_scratch_writes":scratch_writes,
        "source_original_second_native_frame_writes":stack_writes,
        "source_original_second_native_protected_writes":protected_writes,
        "source_original_second_original_parameter_array_unchanged":True,
        "source_original_second_cost_owner_huber_and_data_unchanged":True,
        "source_original_first_residual_and_parameter_trees_unchanged":True,
        "source_original_first_cost_loss_owner_trees_unchanged":True,
        "source_original_native_sort_import_host_substitution_not_used":True,
        "source_original_second_postsort_duplicate_check_not_executed":True,
        "source_original_second_residual_registration_unverified":True,
        "source_original_ceres_optimizer_unexecuted":True,
        "source_original_panorama_pixel_parity_unverified":True,
    }
