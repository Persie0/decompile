"""Checkpoint469: execute source-original Ceres residual owner constructor entry.

Resume original source AddResidualBlock at 0x1348dc with the verified
32-byte native allocation from checkpoint468. Execute its actual
BL 0x14d238 and source original ctor instructions in the verified
0x14d238..0x14d3d8 static function window. Stop BEFORE its first native
nested BL/BLR, or if no nested calls, stop immediately after its genuine
RET at the original caller 0x1348e0.

Do not substitute or skip any source ARM64 instruction. Imported malloc
in checkpoint468 remains the explicitly declared VM host service (not
Android Bionic parity). This probe is a bounded frontier, not a claim
that a residual block has been registered or evaluated.
"""
import hashlib
import struct
import os
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
 UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_X0,
 UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3,
 UC_ARM64_REG_X4, UC_ARM64_REG_X5, UC_ARM64_REG_X6,
 UC_ARM64_REG_X7, UC_ARM64_REG_X19, UC_ARM64_REG_X20,
 UC_ARM64_REG_X21, UC_ARM64_REG_X22, UC_ARM64_REG_X23,
 UC_ARM64_REG_X24, UC_ARM64_REG_X25, UC_ARM64_REG_X30,
)

ENTRY=0x1348dc
CTOR_ENTRY=0x14d238
CTOR_LIMIT=0x14d3d8
CALLER_RETURN=0x1348e0
ALLOWED=(set(range(CTOR_ENTRY,CTOR_LIMIT,4))
         | {ENTRY,CALLER_RETURN})
PINS={
    ENTRY:("bl","#0x14d238"),
}

def source_original_residual_owner_constructor_frontier_469(
        vm,solver_sp,*,pimpl_pointer,original_four_parameter_pointer_bytes,
        first_object_pointer,second_object_pointer,third_object_pointer,
        fourth_object_pointer,first_tree_pointer,second_tree_pointer,
        third_tree_pointer,fourth_tree_pointer,three_owner_vector_pointer,
        parameter_result_buffer,cost_owner,loss_owner,point_source,
        residual_owner_pointer):
    uc=vm.uc
    caller_sp=solver_sp-0xd0
    source=struct.unpack("<4Q",original_four_parameter_pointer_bytes)
    owners=(first_object_pointer,second_object_pointer,
            third_object_pointer,fourth_object_pointer)
    trees=(first_tree_pointer,second_tree_pointer,
           third_tree_pointer,fourth_tree_pointer)
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    assert uc.reg_read(UC_ARM64_REG_X0)==residual_owner_pointer
    assert residual_owner_pointer%16==0
    assert uc.reg_read(UC_ARM64_REG_X1)==cost_owner
    assert uc.reg_read(UC_ARM64_REG_X2)==loss_owner
    assert uc.reg_read(UC_ARM64_REG_X3)==caller_sp+0x48
    assert uc.reg_read(UC_ARM64_REG_X23)==residual_owner_pointer
    assert uc.reg_read(UC_ARM64_REG_X24)==4
    assert uc.reg_read(UC_ARM64_REG_X25)==4
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==owners
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes

    residual_before=bytes(uc.mem_read(residual_owner_pointer,32))
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    assert struct.unpack_from("<3Q",pimpl_before,0x30)==(
        fourth_tree_pointer,first_tree_pointer,4)
    tree_before=[bytes(uc.mem_read(p,48)) for p in trees]
    owner_before=[bytes(uc.mem_read(p,80)) for p in owners]
    assert [struct.unpack_from("<2Q",n,32) for n in tree_before]==list(zip(source,owners))
    assert [struct.unpack_from("<QI",n,0) for n in owner_before]==[
        (source[0],4),(source[1],4),(source[2],2),(source[3],1)]
    assert [n[24] for n in tree_before]==[1,1,1,0]
    vector_owner=struct.unpack_from("<Q",pimpl_before,0x70)[0]
    assert vector_owner
    header_before=bytes(uc.mem_read(vector_owner,56))
    assert struct.unpack_from("<3Q",header_before,0)==(
        three_owner_vector_pointer,three_owner_vector_pointer+32,
        three_owner_vector_pointer+32)
    vector_before=bytes(uc.mem_read(three_owner_vector_pointer,32))
    assert struct.unpack("<4Q",vector_before)==owners
    cost_before=bytes(uc.mem_read(cost_owner,56))
    loss_before=bytes(uc.mem_read(loss_owner,16))
    point_before=bytes(uc.mem_read(point_source,28))
    # Record bounded original source object/ABI before allowing any ctor write.
    caller_arg_regs=[uc.reg_read(r) for r in (
        UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
        UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_X5,
        UC_ARM64_REG_X6,UC_ARM64_REG_X7)]

    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,pin in PINS.items():
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==pin,(
            "checkpoint469 original source opcode differs",hex(pc),pin,
            [(i.mnemonic,i.op_str) for i in ins])

    pcs=[]
    trace=[]
    ctor_entry_seen=False
    stop_reason=None
    dependency_pc=None
    dependency_mnemonic=None
    dependency_operands=None
    dependency_regs=None
    ctor_return_seen=False
    def observe(u,pc,size,_):
        nonlocal ctor_entry_seen,stop_reason,dependency_pc
        nonlocal dependency_mnemonic,dependency_operands,dependency_regs
        nonlocal ctor_return_seen
        if len(pcs)>=280 or pc not in ALLOWED:
            u.emu_stop()
            raise AssertionError(("checkpoint469 source ctor left verified window",
                hex(pc),[hex(x) for x in pcs[-35:]]))
        pcs.append(pc)
        ins=list(cs.disasm(bytes(u.mem_read(pc,4)),pc))
        assert len(ins)==1,("checkpoint469 source undecodable",hex(pc))
        i=ins[0]
        trace.append([hex(pc),i.mnemonic,i.op_str])
        if pc==ENTRY:
            assert len(pcs)==1 and (i.mnemonic,i.op_str)==PINS[ENTRY]
            assert u.reg_read(UC_ARM64_REG_X0)==residual_owner_pointer
            assert u.reg_read(UC_ARM64_REG_X1)==cost_owner
            assert u.reg_read(UC_ARM64_REG_X2)==loss_owner
        elif pc==CTOR_ENTRY:
            assert len(pcs)==2
            assert u.reg_read(UC_ARM64_REG_X30)==CALLER_RETURN
            assert u.reg_read(UC_ARM64_REG_X0)==residual_owner_pointer
            assert u.reg_read(UC_ARM64_REG_X1)==cost_owner
            assert u.reg_read(UC_ARM64_REG_X2)==loss_owner
            ctor_entry_seen=True
        elif pc==CALLER_RETURN:
            assert ctor_entry_seen and ctor_return_seen
            assert u.reg_read(UC_ARM64_REG_SP)==caller_sp
            stop_reason="constructor_return"
            u.emu_stop()
        elif i.mnemonic in ("bl","blr"):
            assert ctor_entry_seen
            stop_reason="nested_call_boundary"
            dependency_pc=pc
            dependency_mnemonic=i.mnemonic
            dependency_operands=i.op_str
            dependency_regs=[u.reg_read(r) for r in (
                UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
                UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_X5,
                UC_ARM64_REG_X6,UC_ARM64_REG_X7)]
            u.emu_stop()
        elif i.mnemonic=="ret":
            assert ctor_entry_seen
            assert u.reg_read(UC_ARM64_REG_X30)==CALLER_RETURN,(
                "unexpected source residual ctor return target",
                hex(u.reg_read(UC_ARM64_REG_X30)))
            ctor_return_seen=True
        elif i.mnemonic=="br":
            u.emu_stop()
            raise AssertionError(("checkpoint469 indirect jump in unverified residual ctor",
                                  hex(pc),i.op_str))
    hook=uc.hook_add(UC_HOOK_CODE,observe)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=300)
    finally:
        uc.hook_del(hook)
    assert pcs[:2]==[ENTRY,CTOR_ENTRY]
    assert ctor_entry_seen and stop_reason in (
        "nested_call_boundary","constructor_return")
    assert uc.reg_read(UC_ARM64_REG_PC)==(
        dependency_pc if stop_reason=="nested_call_boundary" else CALLER_RETURN)
    assert caller_arg_regs[0:4]==[
        residual_owner_pointer,cost_owner,loss_owner,caller_sp+0x48]
    if stop_reason=="constructor_return":
        assert ctor_return_seen and uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    # No source-owned parameter map, observation or input is allowed to
    # mutate merely from constructing one residual owner.
    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    for p,b in zip(trees,tree_before):
        assert bytes(uc.mem_read(p,48))==b
    for p,b in zip(owners,owner_before):
        assert bytes(uc.mem_read(p,80))==b
    assert bytes(uc.mem_read(vector_owner,56))==header_before
    assert bytes(uc.mem_read(three_owner_vector_pointer,32))==vector_before
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==owners
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert bytes(uc.mem_read(cost_owner,56))==cost_before
    assert bytes(uc.mem_read(loss_owner,16))==loss_before
    assert bytes(uc.mem_read(point_source,28))==point_before
    residual_after=bytes(uc.mem_read(residual_owner_pointer,32))
    # Keep the verified 469 before-nested-BL stop and its original-state
    # assertions independent from the opt-in 470 execution.
    parameter_array_470=None
    if (os.environ.get("PHOTOSPHERE_FOURTH_CERES470")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES471")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES472")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES473")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES474")=="1"):
        assert stop_reason=="nested_call_boundary"
        assert dependency_pc==0x14d268
        assert (dependency_mnemonic,dependency_operands)==("bl","#0x3f1a90")
        assert dependency_regs[0]==32
        path470=(Path(__file__).resolve().parents[1]/
                 "checkpoint470/live_residual_parameter_array_allocator.py")
        spec470=spec_from_file_location("photosphere_residual_array_alloc_470",path470)
        assert spec470 and spec470.loader
        module470=module_from_spec(spec470)
        spec470.loader.exec_module(module470)
        parameter_array_470=module470.source_original_residual_parameter_array_allocator_470(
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
            point_source=point_source,residual_owner_pointer=residual_owner_pointer)
        assert parameter_array_470["original_residual_parameter_array_source_32byte_allocator_BL_executed"]
        assert parameter_array_470["original_residual_parameter_array_native_return_observed"]
    return {
        "checkpoint":469,
        "original_source_470_residual_parameter_array_probe":parameter_array_470,
        "original_residual_owner_source_ctor_BL_executed":True,
        "original_residual_owner_native_entry_executed":True,
        "original_residual_owner_original_32byte_allocation_reused":True,
        "original_residual_owner_source_cost_and_huber_loss_passed":True,
        "original_residual_owner_stop_reason":stop_reason,
        "original_residual_owner_native_constructor_returned":
            stop_reason=="constructor_return",
        "original_residual_owner_original_next_dependency_unexecuted":
            stop_reason=="nested_call_boundary",
        "original_residual_owner_next_dependency_callsite":
            hex(dependency_pc) if dependency_pc is not None else None,
        "original_residual_owner_next_dependency_mnemonic":dependency_mnemonic,
        "original_residual_owner_next_dependency_operands":dependency_operands,
        "original_residual_owner_next_dependency_args_x0_x7":
            [hex(x) for x in dependency_regs] if dependency_regs is not None else None,
        "original_residual_owner_native_entry_args_x0_x7":[hex(x) for x in caller_arg_regs],
        "original_residual_owner_all_four_ceres_map_nodes_unchanged":True,
        "original_residual_owner_all_four_80byte_parameter_owners_unchanged":True,
        "original_residual_owner_parameter_vector_unchanged":True,
        "original_residual_owner_original_result_array_unchanged":True,
        "original_residual_owner_input_point_cost_loss_unchanged":True,
        "original_residual_owner_32byte_pointer":hex(residual_owner_pointer),
        "original_residual_owner_32byte_sha256_before":hashlib.sha256(
            residual_before).hexdigest(),
        "original_residual_owner_32byte_sha256_at_stop":hashlib.sha256(
            residual_after).hexdigest(),
        "original_residual_owner_32byte_payload_changed":
            residual_after!=residual_before,
        "original_residual_owner_native_pc_trace":[hex(x) for x in pcs],
        "original_residual_owner_native_opcode_trace":trace,
        "original_ceres_residual_registration_not_verified":True,
        "original_ceres_optimizer_unexecuted":True,
    }
