"""Checkpoint472: original source AddResidualBlock caller after one constructor.

From genuine source-native checkpoint471 return PC 0x1348e0, execute the
unmodified ARM64 Ceres AddResidualBlock caller only until its first
unverified BL/BLR, RET or out-of-scope source transfer. Capture exact
opcodes, source argument registers and native residual-vector insertion
if its original store opcodes were genuinely executed.

No Python replacement for registration, Ceres vector append, or allocator.
The predecessor's imported memmove remains a declared host substitute.
This milestone does not assert that a residual has been registered unless
the original source actually executes and proves the append.
"""
import hashlib
import struct
import os
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
 UC_ARM64_REG_PC,UC_ARM64_REG_SP,UC_ARM64_REG_X0,
 UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X3,
 UC_ARM64_REG_X4,UC_ARM64_REG_X5,UC_ARM64_REG_X6,
 UC_ARM64_REG_X7,UC_ARM64_REG_X8,UC_ARM64_REG_X9,
 UC_ARM64_REG_X23,UC_ARM64_REG_X24,UC_ARM64_REG_X25,
 UC_ARM64_REG_X30,
)

ENTRY=0x1348e0
CALLER_LIMIT=0x134d00
ALLOWED=set(range(ENTRY,CALLER_LIMIT,4))
APPEND_STORE=0x134940
APPEND_HEADER_UPDATE=0x134944
ARG_REGS=(UC_ARM64_REG_X0,UC_ARM64_REG_X1,
 UC_ARM64_REG_X2,UC_ARM64_REG_X3,UC_ARM64_REG_X4,
 UC_ARM64_REG_X5,UC_ARM64_REG_X6,UC_ARM64_REG_X7)

def source_original_residual_caller_frontier_472(
        vm,solver_sp,*,pimpl_pointer,original_four_parameter_pointer_bytes,
        first_object_pointer,second_object_pointer,third_object_pointer,
        fourth_object_pointer,first_tree_pointer,second_tree_pointer,
        third_tree_pointer,fourth_tree_pointer,three_owner_vector_pointer,
        parameter_result_buffer,cost_owner,loss_owner,point_source,
        residual_owner_pointer,parameter_array_pointer):
    uc=vm.uc
    caller_sp=solver_sp-0xd0
    source=struct.unpack("<4Q",original_four_parameter_pointer_bytes)
    owners=(first_object_pointer,second_object_pointer,
            third_object_pointer,fourth_object_pointer)
    trees=(first_tree_pointer,second_tree_pointer,
           third_tree_pointer,fourth_tree_pointer)
    source_result=struct.pack("<4Q",*owners)
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    assert uc.reg_read(UC_ARM64_REG_X0)==parameter_array_pointer
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==owners
    assert bytes(uc.mem_read(parameter_array_pointer,32))==source_result
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert residual_owner_pointer!=parameter_array_pointer
    residual_before=bytes(uc.mem_read(residual_owner_pointer,32))
    assert struct.unpack_from("<2Q",residual_before)==(cost_owner,loss_owner)
    assert struct.unpack_from("<Q",residual_before,0x10)[0]==parameter_array_pointer
    assert struct.unpack_from("<I",residual_before,0x18)[0]==0
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    assert struct.unpack_from("<3Q",pimpl_before,0x30)==(
        fourth_tree_pointer,first_tree_pointer,4)
    tree_before=[bytes(uc.mem_read(p,48)) for p in trees]
    owner_before=[bytes(uc.mem_read(p,80)) for p in owners]
    assert [struct.unpack_from("<2Q",n,32) for n in tree_before]==list(zip(source,owners))
    assert [struct.unpack_from("<QI",n) for n in owner_before]==[
        (source[0],4),(source[1],4),(source[2],2),(source[3],1)]
    assert [n[24] for n in tree_before]==[1,1,1,0]
    vector_owner=struct.unpack_from("<Q",pimpl_before,0x70)[0]
    assert vector_owner
    header_before=bytes(uc.mem_read(vector_owner,56))
    assert struct.unpack_from("<3Q",header_before)==(
        three_owner_vector_pointer,three_owner_vector_pointer+32,
        three_owner_vector_pointer+32)
    vector_before=bytes(uc.mem_read(three_owner_vector_pointer,32))
    assert vector_before==source_result
    cost_before=bytes(uc.mem_read(cost_owner,56))
    loss_before=bytes(uc.mem_read(loss_owner,16))
    point_before=bytes(uc.mem_read(point_source,28))
    caller_regs=[uc.reg_read(r) for r in ARG_REGS]
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pcs=[]
    trace=[]
    stop_reason=None
    next_call_pc=None
    next_call_op=None
    next_call_regs=None
    append_source=None
    append_destination=None
    append_container=None
    append_store_seen=False
    append_store_completed=False
    append_header_seen=False
    def observe(u,pc,size,_):
        nonlocal stop_reason,next_call_pc,next_call_op,next_call_regs
        nonlocal append_source,append_destination,append_container
        nonlocal append_store_seen,append_store_completed,append_header_seen
        if len(pcs)>=340 or pc not in ALLOWED:
            u.emu_stop()
            raise AssertionError(("checkpoint472 outside verified original Ceres caller",
                                  hex(pc),[hex(x) for x in pcs[-32:]]))
        pcs.append(pc)
        ins=list(cs.disasm(bytes(u.mem_read(pc,4)),pc))
        assert len(ins)==1,("checkpoint472 original source decode failed",hex(pc))
        i=ins[0]
        trace.append([hex(pc),i.mnemonic,i.op_str])
        if pc==ENTRY:
            assert pcs==[ENTRY]
            assert u.reg_read(UC_ARM64_REG_SP)==caller_sp
            assert u.reg_read(UC_ARM64_REG_X0)==parameter_array_pointer
        if pc==APPEND_STORE:
            assert (i.mnemonic,i.op_str)==("str","x9, [x8], #8"),(
                "original Ceres vector append opcode changed",i.mnemonic,i.op_str)
            assert not append_store_seen
            append_source=u.reg_read(UC_ARM64_REG_X9)
            append_destination=u.reg_read(UC_ARM64_REG_X8)
            assert append_source==residual_owner_pointer,(
                "source original append operand is not constructed residual owner",
                hex(append_source),hex(residual_owner_pointer))
            assert append_destination and append_destination%8==0
            append_store_seen=True
        elif pc==APPEND_HEADER_UPDATE:
            assert (i.mnemonic,i.op_str)==("str","x8, [x25, #0x20]"),(
                "original residual vector header opcode changed",i.mnemonic,i.op_str)
            assert append_store_seen
            assert u.reg_read(UC_ARM64_REG_X8)==append_destination+8
            assert struct.unpack("<Q",bytes(u.mem_read(append_destination,8)))[0]==residual_owner_pointer
            append_container=u.reg_read(UC_ARM64_REG_X25)
            append_store_completed=True
            append_header_seen=True
        if i.mnemonic in ("bl","blr"):
            next_call_pc=pc
            next_call_op=(i.mnemonic,i.op_str)
            next_call_regs=[u.reg_read(r) for r in ARG_REGS]
            stop_reason="next_call_not_executed"
            u.emu_stop()
        elif i.mnemonic in ("ret","br"):
            next_call_pc=pc
            next_call_op=(i.mnemonic,i.op_str)
            next_call_regs=[u.reg_read(r) for r in ARG_REGS]
            stop_reason="next_return_or_indirect_not_executed"
            u.emu_stop()
    hook=uc.hook_add(UC_HOOK_CODE,observe)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=350)
    finally:
        uc.hook_del(hook)
    assert pcs and pcs[0]==ENTRY
    assert stop_reason in ("next_call_not_executed",
                           "next_return_or_indirect_not_executed")
    assert next_call_pc is not None
    assert uc.reg_read(UC_ARM64_REG_PC)==next_call_pc
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    if append_header_seen:
        assert struct.unpack("<Q",bytes(uc.mem_read(append_container+0x20,8)))[0] in (
            append_destination,append_destination+8)
        # Whether source 0x134944 itself executed is distinguished by
        # the observed caller PC trace, not inferred from the entry hook.
    assert bytes(uc.mem_read(pimpl_pointer+0x30,0x40))==pimpl_before[0x30:0x70]
    assert bytes(uc.mem_read(pimpl_pointer+0x70,192-0x70))==pimpl_before[0x70:]
    for ptr,before in zip(trees,tree_before):
        assert bytes(uc.mem_read(ptr,48))==before
    for ptr,before in zip(owners,owner_before):
        assert bytes(uc.mem_read(ptr,80))==before
    assert bytes(uc.mem_read(vector_owner,56))==header_before
    assert bytes(uc.mem_read(three_owner_vector_pointer,32))==vector_before
    assert bytes(uc.mem_read(parameter_result_buffer,32))==source_result
    assert bytes(uc.mem_read(parameter_array_pointer,32))==source_result
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert bytes(uc.mem_read(residual_owner_pointer,32))==residual_before
    assert bytes(uc.mem_read(cost_owner,56))==cost_before
    assert bytes(uc.mem_read(loss_owner,16))==loss_before
    assert bytes(uc.mem_read(point_source,28))==point_before
    pimpl_after=bytes(uc.mem_read(pimpl_pointer,192))
    pimpl_changed=[i for i,(a,b) in enumerate(zip(pimpl_before,pimpl_after)) if a!=b]
    assert all(0x00<=i<0x30 for i in pimpl_changed),(
        "unexpected source original PImpl mutation",pimpl_changed)
    # Keep checkpoint472's verified original no-capacity/malloc callsite
    # independent. Opt-in checkpoint473 runs only after its source tests.
    storage_473=None
    if (os.environ.get("PHOTOSPHERE_FOURTH_CERES473")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES474")=="1"):
        assert stop_reason=="next_call_not_executed"
        assert next_call_pc==0x134994
        assert next_call_op==("bl","#0x3f19f4")
        assert next_call_regs[0]==8
        assert not append_store_seen and not append_store_completed
        source473=(Path(__file__).resolve().parents[1]/
                   "checkpoint473/live_first_residual_vector_allocation.py")
        spec473=spec_from_file_location("photosphere_first_residual_storage473",source473)
        assert spec473 and spec473.loader
        module473=module_from_spec(spec473)
        spec473.loader.exec_module(module473)
        storage_473=module473.source_original_first_residual_vector_allocation_473(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            original_four_parameter_pointer_bytes=original_four_parameter_pointer_bytes,
            first_object_pointer=first_object_pointer,
            second_object_pointer=second_object_pointer,
            third_object_pointer=third_object_pointer,
            fourth_object_pointer=fourth_object_pointer,
            first_tree_pointer=first_tree_pointer,
            second_tree_pointer=second_tree_pointer,
            third_tree_pointer=third_tree_pointer,
            fourth_tree_pointer=fourth_tree_pointer,
            three_owner_vector_pointer=three_owner_vector_pointer,
            parameter_result_buffer=parameter_result_buffer,
            cost_owner=cost_owner,loss_owner=loss_owner,
            point_source=point_source,
            residual_owner_pointer=residual_owner_pointer,
            parameter_array_pointer=parameter_array_pointer)
        assert storage_473["original_residual_source_8byte_allocation_BL_executed"]
        assert storage_473["original_residual_source_8byte_allocator_returned"]
    return {
        "checkpoint":472,
        "original_source_473_residual_8byte_vector_allocation_probe":storage_473,
        "original_residual_first_caller_return_source_executed":True,
        "original_residual_source_caller_entry_pc":hex(ENTRY),
        "original_residual_source_caller_next_dependency_not_executed":True,
        "original_residual_source_caller_stop_reason":stop_reason,
        "original_residual_source_caller_stop_pc":hex(next_call_pc),
        "original_residual_source_caller_stop_mnemonic":next_call_op[0],
        "original_residual_source_caller_stop_operands":next_call_op[1],
        "original_residual_source_caller_next_args_x0_x7":[hex(x) for x in next_call_regs],
        "original_residual_source_caller_entry_args_x0_x7":[hex(x) for x in caller_regs],
        "original_residual_source_append_store_entered":append_store_seen,
        "original_residual_source_append_store_executed":append_store_completed,
        "original_residual_source_append_container":
            hex(append_container) if append_container is not None else None,
        "original_residual_source_append_destination":
            hex(append_destination) if append_destination is not None else None,
        "original_residual_source_pimpl_changed_offsets":pimpl_changed,
        "original_residual_source_pimpl_sha256_before":hashlib.sha256(pimpl_before).hexdigest(),
        "original_residual_source_pimpl_sha256_at_stop":hashlib.sha256(pimpl_after).hexdigest(),
        "original_residual_source_four_parameter_tree_owners_unchanged":True,
        "original_residual_source_four_parameter_vectors_unchanged":True,
        "original_residual_source_registered_owner_metadata_unchanged":True,
        "original_residual_source_point_cost_loss_inputs_unchanged":True,
        "original_residual_source_constructor_32byte_object_unchanged":True,
        "original_residual_source_constructor_owner_copy_unchanged":True,
        "original_residual_source_caller_native_pc_trace":[hex(p) for p in pcs],
        "original_residual_source_caller_native_opcode_trace":trace,
        "original_ceres_full_residual_registration_not_verified":True,
        "original_ceres_optimizer_unexecuted":True,
    }
