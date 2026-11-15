"""Checkpoint461: source-native second Ceres parameter owner, nonempty tree.

Resume the verified 460 original return at 0x134858, execute the source
caller loop and original 0x133bd0 lookup against a real nonempty native
red-black tree, then create the second 80-byte parameter object using
original ARM64 instructions. Stop BEFORE 0x133ddc tree insertion.
The imported malloc implementation remains the declared host VM service.
"""
import hashlib
import struct
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_X0, UC_ARM64_REG_X1,
    UC_ARM64_REG_W0, UC_ARM64_REG_W1, UC_ARM64_REG_W2, UC_ARM64_REG_W3,
    UC_ARM64_REG_X2, UC_ARM64_REG_X19, UC_ARM64_REG_X20,
    UC_ARM64_REG_X21, UC_ARM64_REG_X22, UC_ARM64_REG_X23, UC_ARM64_REG_X24,
    UC_ARM64_REG_X25, UC_ARM64_REG_X26,
)

ENTRY=0x134858
LOOKUP_CALL=0x134854
LOOKUP_ENTRY=0x133bd0
NATIVE_TREE_ROOT_CHECK=0x133c00
NATIVE_NONEMPTY_TREE_COMPARE=0x133c0c
MALLOC_SIZE=0x133d88
MALLOC_CALL=0x133d8c
MALLOC_IMPORT=0x3f19f4
MALLOC_RETURN=0x133d90
OVERLAP_CHECK_BL_LOW=0x133d68
OVERLAP_CHECK_BL_HIGH=0x133d84
OVERLAP_HELPER=0x134004
OVERLAP_HELPER_RET=0x134048
STOP=0x133ddc
CALLER_PCS=set(range(0x134840,0x13486c,4))
# The next parameter's existing-tree search may take either original
# pointer-order branch; no native helper or error/throw path is permitted.
OWNER_PCS=set(range(0x133bd0,0x133ca8,4)) | {
    0x133d58,0x133d5c,0x133d60,0x133d64,0x133d68,
    0x133d6c,0x133d70,0x133d74,0x133d78,0x133d7c,
    0x133d80,0x133d84,
    0x133d28,0x133d2c,0x133d30,0x133d34,0x133d38,
    0x133d3c,0x133d40,0x133d44,0x133d48,0x133d4c,
    0x133d50,0x133d54,
} | set(range(0x133d88,0x133de0,4))
OVERLAP_PCS=set(range(OVERLAP_HELPER,OVERLAP_HELPER_RET+4,4))
PINS={
    ENTRY:("add","x24, x24, #1"),
    0x134864:("str","x0, [x8, x26]"),
    0x134868:("b.ne","#0x134840"),
    LOOKUP_CALL:("bl","#0x133bd0"),
    LOOKUP_ENTRY:("sub","sp, sp, #0x60"),
    NATIVE_TREE_ROOT_CHECK:("cbz","x8, #0x133c70"),
    NATIVE_NONEMPTY_TREE_COMPARE:("ldr","x11, [x10, #0x20]"),
    MALLOC_SIZE:("mov","w0, #0x50"),
    MALLOC_CALL:("bl","#0x3f19f4"),
    0x133da0:("str","x20, [x0]"),
    0x133da4:("str","w21, [x0, #8]"),
    0x133dd0:("cbz","w9, #0x133ddc"),
    OVERLAP_CHECK_BL_LOW:("bl","#0x134004"),
    OVERLAP_CHECK_BL_HIGH:("bl","#0x134004"),
    OVERLAP_HELPER:("sub","sp, sp, #0x40"),
    0x134038:("b.eq","#0x13404c"),
    OVERLAP_HELPER_RET:("ret",""),
}

def source_original_second_parameter_owner_461(
        vm,solver_sp,*,pimpl_pointer,first_parameter_pointer,
        second_parameter_pointer,first_object_pointer,first_tree_node_pointer,
        first_parameter_vector_pointer,parameter_result_buffer,
        original_four_parameter_pointer_bytes,cost_owner,loss_owner,
        point_source,second_insert_462=False,third_463=False):
    assert not third_463 or second_insert_462, "463 requires native second parameter tree"
    uc=vm.uc
    sp=solver_sp-0xd0
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==sp
    assert uc.reg_read(UC_ARM64_REG_X24)==0
    assert uc.reg_read(UC_ARM64_REG_X25)==4
    assert uc.reg_read(UC_ARM64_REG_X26)==0
    assert uc.reg_read(UC_ARM64_REG_X0)==first_object_pointer
    assert first_parameter_pointer!=second_parameter_pointer
    assert all((p and p%8==0) for p in (first_parameter_pointer,second_parameter_pointer))
    first_in=struct.unpack("<4Q",original_four_parameter_pointer_bytes)
    assert first_in[0]==first_parameter_pointer
    assert first_in[1]==second_parameter_pointer
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert bytes(uc.mem_read(parameter_result_buffer,32))==bytes(32)
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    assert struct.unpack_from("<3Q",pimpl_before,0x30)==(
        first_tree_node_pointer,first_tree_node_pointer,1)
    first_tree_before=bytes(uc.mem_read(first_tree_node_pointer,48))
    assert struct.unpack_from("<Q",first_tree_before,32)[0]==first_parameter_pointer
    assert struct.unpack_from("<Q",first_tree_before,40)[0]==first_object_pointer
    first_object_before=bytes(uc.mem_read(first_object_pointer,80))
    assert struct.unpack_from("<Q",first_object_before,0)[0]==first_parameter_pointer
    aux_pointer=struct.unpack_from("<Q",pimpl_before,0x70)[0]
    assert aux_pointer
    aux_before=bytes(uc.mem_read(aux_pointer,56))
    assert struct.unpack_from("<3Q",aux_before,0)==(
        first_parameter_vector_pointer,first_parameter_vector_pointer+8,
        first_parameter_vector_pointer+8)
    first_vector_before=bytes(uc.mem_read(first_parameter_vector_pointer,8))
    assert struct.unpack("<Q",first_vector_before)[0]==first_object_pointer
    cost_before=bytes(uc.mem_read(cost_owner,56))
    loss_before=bytes(uc.mem_read(loss_owner,16))
    point_before=bytes(uc.mem_read(point_source,28))
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,pin in PINS.items():
        original=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(original)==1 and (original[0].mnemonic,original[0].op_str)==pin,(
            "original second Ceres parameter-owner opcode differs",hex(pc),
            pin,[(x.mnemonic,x.op_str) for x in original])
    pcs=[]
    original_source_caller=[]
    seen_nonempty=False
    visited_tree_compare=False
    seen_original_malloc=False
    overlap_checks=[]
    overlap_helper_rets=0
    second_object=None
    reached=False
    def on_code(u,pc,size,_):
        nonlocal seen_nonempty,visited_tree_compare,seen_original_malloc,second_object,reached,overlap_helper_rets
        pcs.append(pc)
        if len(pcs)>230 or pc not in CALLER_PCS|OWNER_PCS|OVERLAP_PCS|{MALLOC_IMPORT}:
            u.emu_stop()
            raise AssertionError(("unverified original second Ceres parameter branch",
                                   hex(pc),[hex(x) for x in pcs[-24:]]))
        if pc in CALLER_PCS:
            original_source_caller.append(pc)
        if pc==ENTRY:
            assert len(pcs)==1
        if pc==0x134864:
            assert u.reg_read(UC_ARM64_REG_X0)==first_object_pointer
            assert bytes(uc.mem_read(parameter_result_buffer,32))==bytes(32)
        if pc==LOOKUP_CALL:
            assert u.reg_read(UC_ARM64_REG_X0)==pimpl_pointer
            assert u.reg_read(UC_ARM64_REG_X1)==second_parameter_pointer
            assert u.reg_read(UC_ARM64_REG_W2)==4
            assert u.reg_read(UC_ARM64_REG_X24)==1
            assert struct.unpack("<Q",bytes(uc.mem_read(parameter_result_buffer,8)))[0]==first_object_pointer
        if pc==LOOKUP_ENTRY:
            assert u.reg_read(UC_ARM64_REG_X0)==pimpl_pointer
            assert u.reg_read(UC_ARM64_REG_X1)==second_parameter_pointer
        if pc==NATIVE_TREE_ROOT_CHECK:
            assert u.reg_read(UC_ARM64_REG_X19)==pimpl_pointer
            assert u.reg_read(UC_ARM64_REG_X20)==second_parameter_pointer
            assert struct.unpack_from("<3Q",bytes(uc.mem_read(pimpl_pointer+0x30,24)))==(
                first_tree_node_pointer,first_tree_node_pointer,1)
            seen_nonempty=True
        if pc==NATIVE_NONEMPTY_TREE_COMPARE:
            assert seen_nonempty
            visited_tree_compare=True
        if pc in (OVERLAP_CHECK_BL_LOW,OVERLAP_CHECK_BL_HIGH):
            assert seen_nonempty and visited_tree_compare
            assert u.reg_read(UC_ARM64_REG_X0)==first_parameter_pointer
            assert u.reg_read(UC_ARM64_REG_X2)==second_parameter_pointer
            assert u.reg_read(UC_ARM64_REG_W1)==4
            assert u.reg_read(UC_ARM64_REG_W3)==4
        if pc==OVERLAP_HELPER:
            assert u.reg_read(UC_ARM64_REG_X0)==first_parameter_pointer
            assert u.reg_read(UC_ARM64_REG_X2)==second_parameter_pointer
            assert u.reg_read(UC_ARM64_REG_W1)==4
            assert u.reg_read(UC_ARM64_REG_W3)==4
            assert (first_parameter_pointer+32<=second_parameter_pointer or
                    second_parameter_pointer+32<=first_parameter_pointer),(
                    "native Ceres parameter memory ranges overlap unexpectedly")
            overlap_checks.append(pc)
        if pc==OVERLAP_HELPER_RET:
            assert pcs[-18:]==list(range(OVERLAP_HELPER,OVERLAP_HELPER_RET+4,4)),(
                "native overlap check unexpectedly took original throw branch")
            overlap_helper_rets+=1
        if pc==MALLOC_CALL:
            assert seen_nonempty and visited_tree_compare
            assert len(overlap_checks)==overlap_helper_rets==1,(
                "original nonempty tree overlap checker not executed exactly once")
            assert u.reg_read(UC_ARM64_REG_W0)==80
            assert u.reg_read(UC_ARM64_REG_X20)==second_parameter_pointer
            assert u.reg_read(UC_ARM64_REG_X21)==4
        if pc==MALLOC_IMPORT:
            seen_original_malloc=True
        if pc==MALLOC_RETURN:
            assert seen_original_malloc
            second_object=u.reg_read(UC_ARM64_REG_X0)
            assert second_object and second_object%16==0
            assert second_object!=first_object_pointer
        if pc==STOP:
            reached=True
            u.emu_stop()
    hook=uc.hook_add(UC_HOOK_CODE,on_code)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=300)
    finally:
        uc.hook_del(hook)
    assert reached and uc.reg_read(UC_ARM64_REG_PC)==STOP
    assert pcs[0]==ENTRY and pcs[-1]==STOP
    assert pcs.count(LOOKUP_CALL)==1 and pcs.count(LOOKUP_ENTRY)==1
    assert seen_nonempty and visited_tree_compare and seen_original_malloc
    assert len(overlap_checks)==overlap_helper_rets==1
    assert second_object is not None
    assert uc.reg_read(UC_ARM64_REG_SP)==sp-0x60
    assert uc.reg_read(UC_ARM64_REG_X19)==pimpl_pointer
    assert uc.reg_read(UC_ARM64_REG_X20)==second_parameter_pointer
    assert uc.reg_read(UC_ARM64_REG_X21)==4
    assert uc.reg_read(UC_ARM64_REG_X22)==second_object
    second_bytes=bytes(uc.mem_read(second_object,80))
    assert struct.unpack_from("<Q",second_bytes,0)[0]==second_parameter_pointer
    assert struct.unpack_from("<I",second_bytes,8)[0]==4
    assert second_bytes[12]==0
    assert struct.unpack_from("<Q",second_bytes,16)[0]==0
    assert struct.unpack_from("<Q",second_bytes,24)[0]==second_parameter_pointer
    assert struct.unpack_from("<Q",second_bytes,32)[0]==0
    assert struct.unpack_from("<I",second_bytes,40)[0]==1
    assert second_bytes[44:52]==b"\xff"*8
    assert struct.unpack_from("<Q",second_bytes,56)[0]==0
    assert struct.unpack_from("<Q",second_bytes,64)[0]==0
    assert struct.unpack_from("<Q",second_bytes,72)[0]==0
    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    assert bytes(uc.mem_read(first_tree_node_pointer,48))==first_tree_before
    assert bytes(uc.mem_read(first_object_pointer,80))==first_object_before
    assert bytes(uc.mem_read(aux_pointer,56))==aux_before
    assert bytes(uc.mem_read(first_parameter_vector_pointer,8))==first_vector_before
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==(
        first_object_pointer,0,0,0)
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert bytes(uc.mem_read(cost_owner,56))==cost_before
    assert bytes(uc.mem_read(loss_owner,16))==loss_before
    assert bytes(uc.mem_read(point_source,28))==point_before
    second_insert_receipt_462=None
    if second_insert_462:
        assert uc.reg_read(UC_ARM64_REG_PC)==STOP
        native_462=(Path(__file__).resolve().parents[1]/
                    "checkpoint462/live_second_parameter_tree_insert.py")
        spec_462=spec_from_file_location("photosphere_original_second_tree_462",native_462)
        assert spec_462 and spec_462.loader
        module_462=module_from_spec(spec_462)
        spec_462.loader.exec_module(module_462)
        second_insert_receipt_462=module_462.source_original_second_parameter_tree_insert_462(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            first_parameter_pointer=first_parameter_pointer,
            second_parameter_pointer=second_parameter_pointer,
            first_object_pointer=first_object_pointer,
            second_object_pointer=second_object,
            first_tree_pointer=first_tree_node_pointer,
            first_vector_pointer=first_parameter_vector_pointer,
            parameter_result_buffer=parameter_result_buffer,
            original_four_parameter_pointer_bytes=original_four_parameter_pointer_bytes,
            cost_owner=cost_owner,loss_owner=loss_owner,point_source=point_source,
            third_463=third_463)
        assert second_insert_receipt_462["original_second_tree_source_original_lookup_native_return_executed"]
        assert second_insert_receipt_462["original_second_tree_node_count"]==2
    return {
        "checkpoint":461,
        "original_second_parameter_caller_loop_executed":True,
        "original_second_parameter_Ceres_lookup_BL_executed":True,
        "original_second_parameter_nonempty_tree_traversal_executed":True,
        "original_second_parameter_source_overlap_helper_executed":True,
        "original_second_parameter_source_nonoverlap_verified":True,
        "original_second_parameter_source_overlap_helper_return_verified":True,
        "original_second_parameter_80byte_malloc_BL_executed":True,
        "original_second_parameter_allocator_host_mapped":True,
        "original_second_parameter_dimension":4,
        "original_second_parameter_source_object_initialized":True,
        "original_second_parameter_80byte_object_pointer":hex(second_object),
        "original_second_parameter_80byte_object_sha256":hashlib.sha256(second_bytes).hexdigest(),
        "original_first_parameter_result_pointer_source_written":True,
        "original_first_parameter_tree_and_object_unchanged":True,
        "original_source_native_Ceres_PImpl_first_tree_unchanged":True,
        "original_second_parameter_native_tree_insert_stop_pc":hex(STOP),
        "original_second_parameter_tree_insertion_unexecuted":True,
        "original_second_parameter_native_lookup_return_unexecuted":True,
        "original_remaining_parameter_blocks_unexecuted":True,
        "original_residual_block_registration_unexecuted":True,
        "original_Ceres_optimizer_unexecuted":True,
        "original_second_parameter_native_PC_trace":[hex(p) for p in pcs],
        "original_second_parameter_native_caller_PC_trace":[hex(p) for p in original_source_caller],
        "original_source_462_second_tree_insert_probe":second_insert_receipt_462,
        "original_source_463_third_parameter_probe":(
            second_insert_receipt_462.get("original_source_463_third_parameter_probe")
            if second_insert_receipt_462 is not None else None),
    }
