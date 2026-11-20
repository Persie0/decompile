"""Checkpoint487: genuine second residual wrapper, via the original CBZ branch.

Resume the same original GCam ARM64 Ceres VM at 0x128eb8 after
checkpoint486 built second cost-owner vtable and [4,4,2,1] sizes.
Execute original CBZ X0 -> 0x128db4 (X0 is naturally null), and the
source-native point wrapper/call-argument instructions up to 0x128e04.
Stop BEFORE the second Ceres AddResidualBlock BL at 0x128e04.
Never synthesize pointer arrays, wrapper fields, or residual entries.
The prior original Android malloc/free remain inherited host substitutes.
"""
import hashlib
import struct
import os
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC,UC_ARM64_REG_SP,UC_ARM64_REG_X0,
    UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X3,
    UC_ARM64_REG_X4,UC_ARM64_REG_X22,UC_ARM64_REG_X23,
    UC_ARM64_REG_X24,UC_ARM64_REG_X26,UC_ARM64_REG_X27,
    UC_ARM64_REG_X28,UC_ARM64_REG_X29,
)
BRANCH=0x128eb8
TARGET=0x128db4
CALL=0x128e04
ADD_RESIDUAL=0x133ba0
WRAPPER_VPTR=0x3fe060
SIZES=struct.pack("<4I",4,4,2,1)
EXPECTED_PCS=[BRANCH,*range(TARGET,CALL+4,4)]
ALLOWED=set(EXPECTED_PCS)
EXPECTED_WRITES={
    0x128dcc:(0x10,16),
    0x128ddc:(0x00,16),
    0x128de4:(0x30,4),
    0x128dec:(0x28,8),
}
STACK_WRITES={
    0x128df0:(0x2b0,8),
    0x128df4:(0x2c0,8),
    0x128dfc:(0x2b8,8),
    0x128e00:(0x2c8,8),
}


def source_original_second_residual_wrapper_branch_487(
        vm,solver_sp,*,pimpl_pointer,first_node_pointer,
        loss_node_pointer,cost_owner,loss_owner,
        second_owner_pointer,second_param_sizes_pointer,
        second_huber_pointer,second_cost_data_pointer,
        original_row_pointer,protected_snapshots):
    uc=vm.uc
    assert uc.reg_read(UC_ARM64_REG_PC)==BRANCH
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp
    assert uc.reg_read(UC_ARM64_REG_X0)==0,(
        "checkpoint487 original CBZ requires source-native null X0")
    assert uc.reg_read(UC_ARM64_REG_X28)==second_owner_pointer
    assert uc.reg_read(UC_ARM64_REG_X29)==second_param_sizes_pointer
    assert uc.reg_read(UC_ARM64_REG_X26)==second_huber_pointer
    assert uc.reg_read(UC_ARM64_REG_X27)==second_cost_data_pointer
    assert uc.reg_read(UC_ARM64_REG_X22)!=0
    assert uc.reg_read(UC_ARM64_REG_X23)!=0
    assert uc.reg_read(UC_ARM64_REG_X22)%8==0
    assert uc.reg_read(UC_ARM64_REG_X23)%8==0
    assert bytes(uc.mem_read(second_param_sizes_pointer,16))==SIZES
    cost_owner_before=bytes(uc.mem_read(second_owner_pointer,56))
    assert struct.unpack_from("<Q",cost_owner_before,0)[0]==0x3fe0b8
    assert struct.unpack_from("<I",cost_owner_before,0x20)[0]==2
    assert struct.unpack_from("<3Q",cost_owner_before,8)==(0,0,0)
    assert cost_owner_before[0x28:0x38]==bytes(16)
    second_huber_before=bytes(uc.mem_read(second_huber_pointer,24))
    second_cost_data_before=bytes(uc.mem_read(second_cost_data_pointer,40))
    second_row_before=bytes(uc.mem_read(original_row_pointer,28))
    assert second_huber_before==struct.pack("<Qdd",0x3fe228,35.,1225.)
    assert second_cost_data_before[:36]==(
        struct.pack("<4d",*struct.unpack_from("<4f",second_row_before))
        +second_row_before[24:28])
    problem_wrapper=solver_sp+0x4a0
    source_problem_owner=struct.unpack("<Q",bytes(
        uc.mem_read(problem_wrapper,8)))[0]
    assert source_problem_owner==pimpl_pointer,(
        "checkpoint487 original stack Ceres wrapper is not first residual PImpl",
        hex(source_problem_owner),hex(pimpl_pointer))
    source_camera0=uc.reg_read(UC_ARM64_REG_X23)
    source_camera1=uc.reg_read(UC_ARM64_REG_X22)
    index_before=uc.reg_read(UC_ARM64_REG_X24)
    parameter_stack_before=bytes(uc.mem_read(solver_sp+0x2b0,32))
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    first_node_before=bytes(uc.mem_read(first_node_pointer,48))
    loss_node_before=bytes(uc.mem_read(loss_node_pointer,48))
    assert struct.unpack_from("<3Q",pimpl_before,0x90)==(
        first_node_pointer,first_node_pointer,1)
    assert struct.unpack_from("<3Q",pimpl_before,0xa8)==(
        loss_node_pointer,loss_node_pointer,1)
    assert struct.unpack_from("<QI",first_node_before,0x20)==(cost_owner,1)
    assert struct.unpack_from("<QI",loss_node_before,0x20)==(loss_owner,1)
    for ptr,data in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(data)))==data,(
            "checkpoint487 source predecessor altered before branch",hex(ptr))

    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    def decode(pc):
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1,("checkpoint487 undecodable original native opcode",hex(pc))
        return ins[0]
    pins={
        BRANCH:("cbz","x0, #0x128db4"),
        0x128db4:("add","x8, x29, #0x10"),
        0x128dbc:("add","x9, x9, #0x60"),
        0x128dc0:("add","x0, sp, #0x4a0"),
        0x128dc4:("add","x3, sp, #0x2b0"),
        0x128dc8:("mov","x1, x28"),
        0x128dcc:("stp","x8, x8, [x28, #0x10]"),
        0x128dd0:("mov","w8, #1"),
        0x128dd4:("mov","x2, x26"),
        0x128dd8:("mov","w4, #4"),
        0x128ddc:("stp","x9, x29, [x28]"),
        0x128de0:("add","x24, x24, #1"),
        0x128de4:("str","w8, [x28, #0x30]"),
        0x128de8:("add","x8, sp, #0x4b0"),
        0x128dec:("str","x27, [x28, #0x28]"),
        0x128df0:("str","x23, [sp, #0x2b0]"),
        0x128df4:("str","x8, [sp, #0x2c0]"),
        0x128df8:("add","x8, sp, #0x4a8"),
        0x128dfc:("str","x22, [sp, #0x2b8]"),
        0x128e00:("str","x8, [sp, #0x2c8]"),
        CALL:("bl","#0x133ba0"),
    }
    for pc,(mnemonic,op_str) in pins.items():
        ins=decode(pc)
        assert (ins.mnemonic,ins.op_str)==(mnemonic,op_str),(
            "checkpoint487 source opcode mismatch",hex(pc),
            ins.mnemonic,ins.op_str)
    trace=[]
    opcodes=[]
    writes=[]
    reached_call=False
    def on_write(u,access,address,size,value,_):
        pc=u.reg_read(UC_ARM64_REG_PC)
        w={"pc":hex(pc),"address":hex(address),
           "size":size,"value":hex(value)}
        writes.append(w)
        assert len(writes)<=20,("checkpoint487 unexpected source writes",writes)
        expected=EXPECTED_WRITES.get(pc)
        base=second_owner_pointer
        if expected is None:
            expected=STACK_WRITES.get(pc)
            base=solver_sp
        assert expected is not None,(
            "checkpoint487 source native write outside verified instructions",w)
        offset,length=expected
        # A paired 128-bit store yields two 8-byte write callbacks.
        assert size==8 and address in (base+offset,base+offset+8) if length==16 else (
            size==length and address==base+offset),(
            "checkpoint487 source write address/size not verified",w,expected)
    def on_code(u,pc,size,_):
        nonlocal reached_call
        if pc not in ALLOWED or len(trace)>=32:
            u.emu_stop()
            raise AssertionError((
                "checkpoint487 original native branch escaped bounded row path",
                hex(pc),[hex(x) for x in trace[-12:]]))
        trace.append(pc)
        if pc==CALL:
            assert trace==EXPECTED_PCS,(
                "checkpoint487 source conditional path differs",
                [hex(x) for x in trace])
            reached_call=True
            u.emu_stop()
            return
        ins=decode(pc)
        opcodes.append([hex(pc),ins.mnemonic,ins.op_str])
        if pc==BRANCH:
            assert u.reg_read(UC_ARM64_REG_X0)==0
    wh=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    ch=uc.hook_add(UC_HOOK_CODE,on_code)
    try:
        uc.emu_start(BRANCH,vm.ns["RET"],timeout=5_000_000,count=35)
    finally:
        uc.hook_del(ch)
        uc.hook_del(wh)
    assert reached_call and trace==EXPECTED_PCS
    assert uc.reg_read(UC_ARM64_REG_PC)==CALL
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp
    assert uc.reg_read(UC_ARM64_REG_X24)==index_before+1
    assert uc.reg_read(UC_ARM64_REG_X0)==problem_wrapper
    assert uc.reg_read(UC_ARM64_REG_X1)==second_owner_pointer
    assert uc.reg_read(UC_ARM64_REG_X2)==second_huber_pointer
    assert uc.reg_read(UC_ARM64_REG_X3)==solver_sp+0x2b0
    assert uc.reg_read(UC_ARM64_REG_X4)==4
    assert uc.reg_read(UC_ARM64_REG_X29)==second_param_sizes_pointer
    assert bytes(uc.mem_read(second_param_sizes_pointer,16))==SIZES
    wrapper_after=bytes(uc.mem_read(second_owner_pointer,56))
    assert struct.unpack_from("<4Q",wrapper_after)==(
        WRAPPER_VPTR,second_param_sizes_pointer,
        second_param_sizes_pointer+16,second_param_sizes_pointer+16)
    assert struct.unpack_from("<I",wrapper_after,0x20)[0]==2
    assert struct.unpack_from("<Q",wrapper_after,0x28)[0]==second_cost_data_pointer
    assert struct.unpack_from("<I",wrapper_after,0x30)[0]==1
    assert bytes(uc.mem_read(second_huber_pointer,24))==second_huber_before
    assert bytes(uc.mem_read(second_cost_data_pointer,40))==second_cost_data_before
    assert bytes(uc.mem_read(original_row_pointer,28))==second_row_before
    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    assert bytes(uc.mem_read(first_node_pointer,48))==first_node_before
    assert bytes(uc.mem_read(loss_node_pointer,48))==loss_node_before
    ptrs=struct.unpack("<4Q",bytes(uc.mem_read(solver_sp+0x2b0,32)))
    assert ptrs==(
        source_camera0,source_camera1,
        solver_sp+0x4b0,solver_sp+0x4a8),(
        "checkpoint487 original parameter pointer ABI",ptrs)
    for ptr,data in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(data)))==data,(
            "checkpoint487 native row wrapper changed previous Ceres state",
            hex(ptr))
    owner_writes=[w for w in writes
                  if second_owner_pointer<=int(w["address"],16)<second_owner_pointer+56]
    stack_writes=[w for w in writes
                  if solver_sp+0x2b0<=int(w["address"],16)<solver_sp+0x2d0]
    assert len(owner_writes)==6 and len(stack_writes)==4,(
        "checkpoint487 unexpected owner or ABI pointer writes",
        owner_writes,stack_writes)
    assert len(writes)==10
    assert all(0x128db4<=int(w["pc"],16)<=0x128e00 for w in writes)
    # Preserve exact checkpoint487 call-boundary register evidence before
    # opt-in checkpoint488 source execution repurposes X24 and X0-X4.
    index_at_registration_call=uc.reg_read(UC_ARM64_REG_X24)
    registration_call_args=[hex(uc.reg_read(r)) for r in (
        UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
        UC_ARM64_REG_X3,UC_ARM64_REG_X4)]
    assert index_at_registration_call==index_before+1
    second_registration_entry_488=None
    if os.environ.get("PHOTOSPHERE_FOURTH_CERES488")=="1":
        assert uc.reg_read(UC_ARM64_REG_PC)==CALL
        source488=(Path(__file__).resolve().parents[1]/
                   "checkpoint488/live_second_residual_ceres_entry.py")
        spec488=spec_from_file_location(
            "photosphere_original_second_residual_entry488",source488)
        assert spec488 and spec488.loader
        module488=module_from_spec(spec488)
        spec488.loader.exec_module(module488)
        second_registration_entry_488=module488.source_original_second_residual_ceres_entry_488(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            first_node_pointer=first_node_pointer,
            loss_node_pointer=loss_node_pointer,
            cost_owner=cost_owner,loss_owner=loss_owner,
            second_owner_pointer=second_owner_pointer,
            second_param_sizes_pointer=second_param_sizes_pointer,
            second_huber_pointer=second_huber_pointer,
            second_cost_data_pointer=second_cost_data_pointer,
            original_row_pointer=original_row_pointer,
            protected_snapshots=protected_snapshots)
        assert second_registration_entry_488["source_original_second_native_entry_executed"]
        assert second_registration_entry_488["source_original_second_native_scratch_allocator_unexecuted"]
        assert second_registration_entry_488["source_original_second_existing_first_residual_retained"]
    return {
        "original_source_488_second_residual_ceres_entry_probe":second_registration_entry_488,
        "checkpoint":487,
        "source_original_branch_entry":hex(BRANCH),
        "source_original_branch_source_x0_null":True,
        "source_original_branch_taken_target":hex(TARGET),
        "source_original_branch_native_executed":True,
        "source_original_nonnull_free_path_unexecuted":True,
        "source_original_second_registration_call_pc":hex(CALL),
        "source_original_second_registration_call_target":hex(ADD_RESIDUAL),
        "source_original_second_registration_call_not_executed":True,
        "source_original_second_owner_pointer":hex(second_owner_pointer),
        "source_original_second_owner_wrapped_vtable":hex(WRAPPER_VPTR),
        "source_original_second_owner_native_56bytes":wrapper_after.hex(),
        "source_original_second_owner_parameter_sizes_pointer":
            hex(second_param_sizes_pointer),
        "source_original_second_owner_parameter_size_16bytes":SIZES.hex(),
        "source_original_second_owner_huber_pointer":hex(second_huber_pointer),
        "source_original_second_owner_cost_data_pointer":
            hex(second_cost_data_pointer),
        "source_original_problem_wrapper_sp":hex(problem_wrapper),
        "source_original_problem_wrapper_pimpl_pointer":hex(source_problem_owner),
        "source_original_second_point_index_before":index_before,
        "source_original_second_point_index_at_call":
            index_at_registration_call,
        "source_original_parameter_pointer_array_before":
            parameter_stack_before.hex(),
        "source_original_parameter_pointer_array_after":
            struct.pack("<4Q",*ptrs).hex(),
        "source_original_parameter_pointer_array_native_rebuilt":True,
        "source_original_call_args_x0_x4":registration_call_args,
        "source_original_native_pc_trace":[hex(v) for v in trace],
        "source_original_native_opcode_trace":opcodes,
        "source_original_native_write_trace":writes,
        "source_original_native_owner_write_count":len(owner_writes),
        "source_original_native_abi_write_count":len(stack_writes),
        "source_original_predecessor_bytes_retained":True,
        "source_original_first_cost_tree_count_one_retained":True,
        "source_original_first_loss_tree_count_one_retained":True,
        "source_original_second_huber_and_cost_data_retained":True,
        "source_original_four_parameter_owners_first_residual_retained":True,
        "source_original_android_malloc_free_host_substituted":True,
        "source_original_second_residual_registration_unexecuted":True,
        "source_original_ceres_optimizer_unexecuted":True,
        "source_original_pixel_parity_unverified":True,
    }
