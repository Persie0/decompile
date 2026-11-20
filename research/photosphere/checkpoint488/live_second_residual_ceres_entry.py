"""Checkpoint488: source-native second AddResidualBlock call and PImpl entry.

Continue the SAME original ARM64 Ceres VM at 0x128e04 after checkpoint487
source-built the second point wrapper and four source parameter pointers.
Execute original BL, original 0x133ba0/0x133ba4 forwarding thunk and
actual 0x134720..0x134788 Ceres entry. STOP BEFORE 0x13478c BL to
the original 32-byte scratch allocator. This is not second residual
registration or Bionic allocator parity.
"""
import hashlib
import struct
import os
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC, UC_ARM64_REG_SP,
    UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
    UC_ARM64_REG_X3,UC_ARM64_REG_X4,
    UC_ARM64_REG_X19,UC_ARM64_REG_X20,UC_ARM64_REG_X21,
    UC_ARM64_REG_X22,UC_ARM64_REG_X23,UC_ARM64_REG_X24,
    UC_ARM64_REG_X26,UC_ARM64_REG_X27,UC_ARM64_REG_X30,
    UC_ARM64_REG_W0, UC_ARM64_REG_W4,
)

CALL=0x128e04
THUNK=0x133ba0
TAIL=0x133ba4
ENTRY=0x134720
NEXT_ALLOC=0x13478c
EXPECTED_PCS=[CALL,THUNK,TAIL,*range(ENTRY,NEXT_ALLOC+4,4)]
PINS={
    CALL:("bl","#0x133ba0"),
    THUNK:("ldr","x0, [x0]"),
    TAIL:("b","#0x134720"),
    0x13473c:("cbz","x1, #0x134c50"),
    0x134740:("ldp","x9, x8, [x1, #8]"),
    0x134758:("asr","x24, x27, #2"),
    0x134760:("b.ne","#0x134c70"),
    0x13476c:("ldrb","w8, [x19, #0xd]"),
    0x134770:("cbnz","w8, #0x134804"),
    0x13477c:("cbz","w22, #0x1347f4"),
    0x134780:("tbnz","w22, #0x1f, #0x134cac"),
    NEXT_ALLOC:("bl","#0x3f19f4"),
}
PARAM_SIZES=(4,4,2,1)
SIZES=struct.pack("<4I",*PARAM_SIZES)


def source_original_second_residual_ceres_entry_488(
        vm,solver_sp,*,pimpl_pointer,first_node_pointer,
        loss_node_pointer,cost_owner,loss_owner,
        second_owner_pointer,second_param_sizes_pointer,
        second_huber_pointer,second_cost_data_pointer,
        original_row_pointer,protected_snapshots):
    uc=vm.uc
    assert uc.reg_read(UC_ARM64_REG_PC)==CALL
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp
    wrapper=solver_sp+0x4a0
    parameter_array=solver_sp+0x2b0
    original_args=[uc.reg_read(r) for r in
        (UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
         UC_ARM64_REG_X3,UC_ARM64_REG_X4)]
    assert original_args==[
        wrapper,second_owner_pointer,second_huber_pointer,parameter_array,4],(
        "checkpoint488 original second Ceres dispatch ABI",original_args)
    assert uc.reg_read(UC_ARM64_REG_W4)==4
    assert struct.unpack("<Q",bytes(uc.mem_read(wrapper,8)))[0]==pimpl_pointer
    original_pointers=bytes(uc.mem_read(parameter_array,32))
    original_pointer_list=struct.unpack("<4Q",original_pointers)
    assert all(original_pointer_list) and len(set(original_pointer_list))==4
    assert original_pointer_list[2:]==(
        solver_sp+0x4b0,solver_sp+0x4a8)
    assert uc.reg_read(UC_ARM64_REG_X24)==2,(
        "checkpoint488 original second point index was not 2",
        uc.reg_read(UC_ARM64_REG_X24))

    second_cost=bytes(uc.mem_read(second_owner_pointer,56))
    assert struct.unpack_from("<4Q",second_cost)==(
        0x3fe060,second_param_sizes_pointer,
        second_param_sizes_pointer+16,second_param_sizes_pointer+16)
    assert struct.unpack_from("<I",second_cost,0x20)[0]==2
    assert struct.unpack_from("<Q",second_cost,0x28)[0]==second_cost_data_pointer
    assert struct.unpack_from("<I",second_cost,0x30)[0]==1
    assert bytes(uc.mem_read(second_param_sizes_pointer,16))==SIZES
    second_huber=bytes(uc.mem_read(second_huber_pointer,24))
    point=bytes(uc.mem_read(original_row_pointer,28))
    point_data=bytes(uc.mem_read(second_cost_data_pointer,40))
    assert second_huber==struct.pack("<Qdd",0x3fe228,35.,1225.)
    assert point_data[:36]==(
        struct.pack("<4d",*struct.unpack_from("<4f",point))+point[24:28])
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    cost_node_before=bytes(uc.mem_read(first_node_pointer,48))
    loss_node_before=bytes(uc.mem_read(loss_node_pointer,48))
    assert struct.unpack_from("<3Q",pimpl_before,0x90)==(
        first_node_pointer,first_node_pointer,1)
    assert struct.unpack_from("<3Q",pimpl_before,0xa8)==(
        loss_node_pointer,loss_node_pointer,1)
    assert struct.unpack_from("<QI",cost_node_before,0x20)==(cost_owner,1)
    assert struct.unpack_from("<QI",loss_node_before,0x20)==(loss_owner,1)
    assert cost_node_before[0x18]==loss_node_before[0x18]==1
    # First residual registration must leave the native source flag zero.
    assert pimpl_before[0xd]==0,(
        "checkpoint488 PImpl source flag differs from original first path")
    for ptr,data in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(data)))==data,(
            "checkpoint488 first residual predecessor altered before second call",
            hex(ptr))

    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    def decode(pc):
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1,("checkpoint488 unrecognized original opcode",hex(pc))
        return ins[0]
    for pc,pin in PINS.items():
        ins=decode(pc)
        assert (ins.mnemonic,ins.op_str)==pin,(
            "checkpoint488 source original opcode mismatch",
            hex(pc),(ins.mnemonic,ins.op_str),pin)
    visited=[]
    opcodes=[]
    writes=[]
    protected_writes=[]
    reached_stop=False
    watched=[(pimpl_pointer,192,"original_ceres_pimpl"),
             (first_node_pointer,48,"original_cost_tree_root"),
             (loss_node_pointer,48,"original_loss_tree_root"),
             (second_owner_pointer,56,"second_cost_wrapper"),
             (second_param_sizes_pointer,16,"second_size_array"),
             (second_huber_pointer,24,"second_huber_loss"),
             (second_cost_data_pointer,40,"second_cost_data"),
             (original_row_pointer,28,"second_native_matcher_row"),
             (wrapper,8,"original_problem_wrapper"),
             (parameter_array,32,"original_source_argument_pointers")]
    watched.extend((ptr,len(data),f"first_residual_predecessor_{idx}")
                   for idx,(ptr,data) in enumerate(protected_snapshots))
    def on_write(u,access,address,size,value,_):
        w={"pc":hex(u.reg_read(UC_ARM64_REG_PC)),
           "address":hex(address),"size":size,"value":hex(value)}
        writes.append(w)
        assert len(writes)<=48,(
            "checkpoint488 unexpected original preamble writes",len(writes))
        overlapping=[label for ptr,n,label in watched
                     if address<ptr+n and address+size>ptr]
        if overlapping:
            protected_writes.append({**w,"regions":overlapping})
    def on_code(u,pc,size,_):
        nonlocal reached_stop
        if len(visited)>=len(EXPECTED_PCS) or pc!=EXPECTED_PCS[len(visited)]:
            u.emu_stop()
            raise AssertionError((
                "checkpoint488 original second Ceres entry unexpected PC",
                hex(pc),[hex(x) for x in visited[-14:]]))
        visited.append(pc)
        if pc==NEXT_ALLOC:
            reached_stop=True
            u.emu_stop()
            return
        ins=decode(pc)
        opcodes.append([hex(pc),ins.mnemonic,ins.op_str])
        if pc==THUNK:
            assert u.reg_read(UC_ARM64_REG_X0)==wrapper
            assert u.reg_read(UC_ARM64_REG_X30)==CALL+4
        if pc==TAIL:
            assert u.reg_read(UC_ARM64_REG_X0)==pimpl_pointer
            assert u.reg_read(UC_ARM64_REG_X30)==CALL+4
        if pc==ENTRY:
            assert u.reg_read(UC_ARM64_REG_X0)==pimpl_pointer
            assert u.reg_read(UC_ARM64_REG_X1)==second_owner_pointer
            assert u.reg_read(UC_ARM64_REG_X2)==second_huber_pointer
    wh=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    ch=uc.hook_add(UC_HOOK_CODE,on_code)
    try:
        uc.emu_start(CALL,vm.ns["RET"],timeout=5_000_000,count=70)
    finally:
        uc.hook_del(ch)
        uc.hook_del(wh)
    assert reached_stop and visited==EXPECTED_PCS
    assert uc.reg_read(UC_ARM64_REG_PC)==NEXT_ALLOC
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0
    assert uc.reg_read(UC_ARM64_REG_X19)==pimpl_pointer
    assert uc.reg_read(UC_ARM64_REG_X21)==second_owner_pointer
    assert uc.reg_read(UC_ARM64_REG_X20)==second_huber_pointer
    assert uc.reg_read(UC_ARM64_REG_X23)==parameter_array
    assert uc.reg_read(UC_ARM64_REG_X22)==4
    assert uc.reg_read(UC_ARM64_REG_X24)==4
    assert uc.reg_read(UC_ARM64_REG_X27)==16
    assert uc.reg_read(UC_ARM64_REG_X26)==32
    assert uc.reg_read(UC_ARM64_REG_W0)==32
    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    assert bytes(uc.mem_read(first_node_pointer,48))==cost_node_before
    assert bytes(uc.mem_read(loss_node_pointer,48))==loss_node_before
    assert bytes(uc.mem_read(wrapper,8))==struct.pack("<Q",pimpl_pointer)
    assert bytes(uc.mem_read(parameter_array,32))==original_pointers
    assert bytes(uc.mem_read(second_owner_pointer,56))==second_cost
    assert bytes(uc.mem_read(second_param_sizes_pointer,16))==SIZES
    assert bytes(uc.mem_read(second_huber_pointer,24))==second_huber
    assert bytes(uc.mem_read(second_cost_data_pointer,40))==point_data
    assert bytes(uc.mem_read(original_row_pointer,28))==point
    for ptr,data in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(data)))==data,(
            "checkpoint488 second Ceres preamble modified first residual",
            hex(ptr))
    assert not protected_writes,(
        "checkpoint488 native preamble wrote protected Ceres state",
        protected_writes)
    assert all(solver_sp-0xd0<=int(w["address"],16)<solver_sp
               for w in writes),("checkpoint488 source wrote outside call frame",writes)
    source_scratch_489=None
    if os.environ.get("PHOTOSPHERE_FOURTH_CERES489")=="1":
        assert uc.reg_read(UC_ARM64_REG_PC)==NEXT_ALLOC
        source489=(Path(__file__).resolve().parents[1]/
                   "checkpoint489/live_second_residual_scratch_copy.py")
        spec489=spec_from_file_location(
            "photosphere_original_second_ceres_scratch489",source489)
        assert spec489 and spec489.loader
        module489=module_from_spec(spec489)
        spec489.loader.exec_module(module489)
        source_scratch_489=module489.source_original_second_residual_scratch_copy_489(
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
        assert source_scratch_489["source_original_second_source_copy_byte_exact"]
        assert source_scratch_489["source_original_second_existing_first_residual_retained"]
        assert source_scratch_489["source_original_second_sort_not_executed"]
    return {
        "original_source_489_second_scratch_copy_probe":source_scratch_489,
        "checkpoint":488,
        "source_original_second_callsite":hex(CALL),
        "source_original_second_thunk_entry":hex(THUNK),
        "source_original_second_thunk_tail":hex(TAIL),
        "source_original_second_ceres_entry":hex(ENTRY),
        "source_original_second_ceres_scratch_allocator_stop":hex(NEXT_ALLOC),
        "source_original_second_native_entry_executed":True,
        "source_original_second_native_scratch_allocator_unexecuted":True,
        "source_original_second_source_call_args_x0_x4":[hex(x) for x in original_args],
        "source_original_second_problem_wrapper":hex(wrapper),
        "source_original_second_problem_pimpl":hex(pimpl_pointer),
        "source_original_second_parameter_pointers":[
            hex(x) for x in original_pointer_list],
        "source_original_second_parameter_sizes":list(PARAM_SIZES),
        "source_original_second_scratch_allocation_request":32,
        "source_original_second_first_parameter_tree_count":4,
        "source_original_second_cost_tree_count":1,
        "source_original_second_loss_tree_count":1,
        "source_original_second_native_pc_trace":[hex(x) for x in visited],
        "source_original_second_native_opcode_trace":opcodes,
        "source_original_second_native_stack_writes":writes,
        "source_original_second_native_protected_writes":protected_writes,
        "source_original_second_source_pimpl_unchanged":True,
        "source_original_second_source_cost_owner_unchanged":True,
        "source_original_second_source_huber_unchanged":True,
        "source_original_second_existing_four_parameter_owners_retained":True,
        "source_original_second_existing_first_residual_retained":True,
        "source_original_second_original_bionic_allocation_unexecuted":True,
        "source_original_second_original_bionic_free_unexecuted":True,
        "source_original_second_residual_not_yet_registered":True,
        "source_original_ceres_optimizer_unexecuted":True,
        "source_original_panorama_pixel_parity_unverified":True,
    }
