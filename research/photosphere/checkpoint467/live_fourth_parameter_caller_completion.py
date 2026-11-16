"""Checkpoint467: source-original fourth Ceres caller completion / next-call boundary.

Resume the exact checkpoint466 original ARM64 owner return (0x134858), store
the fourth owner in the original 32-byte result array, execute the original
four-parameter loop completion, and stop before the first following native
BL/BLR from Ceres AddResidualBlock (0x134720 body). The next original call
is inspected, NEVER simulated or followed by this bounded probe.

No imported libc/allocator or arbitrary native callee may run after 466.
No instructions, PImpl, owners, sources or result array are Python-patched.
"""
import hashlib
import struct
import os
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC,UC_ARM64_REG_SP,
    UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
    UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_X5,
    UC_ARM64_REG_X6,UC_ARM64_REG_X7,UC_ARM64_REG_X19,
    UC_ARM64_REG_X24,UC_ARM64_REG_X25,UC_ARM64_REG_X26,
)

ENTRY=0x134858
FOURTH_RESULT_STORE=0x134864
LOOP_EXIT_BRANCH=0x134868
POST_LOOP=0x13486c
# Original 0x134720 Ceres AddResidualBlock body; no other function, thunk
# or imported service is admitted. The next call is stopped BEFORE entry.
CALLER_PCS=set(range(ENTRY,0x134d00,4))
PREFIX=(ENTRY,0x13485c,0x134860,FOURTH_RESULT_STORE,LOOP_EXIT_BRANCH)
PINS={
 ENTRY:("add","x24, x24, #1"),
 FOURTH_RESULT_STORE:("str","x0, [x8, x26]"),
 LOOP_EXIT_BRANCH:("b.ne","#0x134840"),
}

def source_original_fourth_parameter_caller_completion_467(
        vm,solver_sp,*,pimpl_pointer,
        original_four_parameter_pointer_bytes,
        first_object_pointer,second_object_pointer,
        third_object_pointer,fourth_object_pointer,
        first_tree_pointer,second_tree_pointer,third_tree_pointer,
        fourth_tree_pointer,three_owner_vector_pointer,
        parameter_result_buffer,cost_owner,loss_owner,point_source):
    uc=vm.uc
    caller_sp=solver_sp-0xd0
    source=struct.unpack("<4Q",original_four_parameter_pointer_bytes)
    a,b,c,d=source
    owners=(first_object_pointer,second_object_pointer,
            third_object_pointer,fourth_object_pointer)
    assert d+8==c and c+16<=a<b
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    assert uc.reg_read(UC_ARM64_REG_X0)==fourth_object_pointer
    assert uc.reg_read(UC_ARM64_REG_X24)==3
    assert uc.reg_read(UC_ARM64_REG_X25)==4
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==(
        first_object_pointer,second_object_pointer,third_object_pointer,0)
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes

    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    assert struct.unpack_from("<3Q",pimpl_before,0x30)==(
        fourth_tree_pointer,first_tree_pointer,4)
    tree_before=[bytes(uc.mem_read(p,48)) for p in (
        first_tree_pointer,second_tree_pointer,third_tree_pointer,fourth_tree_pointer)]
    assert [struct.unpack_from("<2Q",n,32) for n in tree_before]==[
        (a,first_object_pointer),(b,second_object_pointer),
        (c,third_object_pointer),(d,fourth_object_pointer)]
    assert [n[24] for n in tree_before]==[1,1,1,0]
    owner_before=[bytes(uc.mem_read(p,80)) for p in owners]
    assert [struct.unpack_from("<QI",x,0) for x in owner_before]==[
        (a,4),(b,4),(c,2),(d,1)]
    owner_vector_header=struct.unpack_from("<Q",pimpl_before,0x70)[0]
    assert owner_vector_header
    header_before=bytes(uc.mem_read(owner_vector_header,56))
    assert struct.unpack_from("<3Q",header_before,0)==(
        three_owner_vector_pointer,three_owner_vector_pointer+32,
        three_owner_vector_pointer+32)
    vector_before=bytes(uc.mem_read(three_owner_vector_pointer,32))
    assert struct.unpack("<4Q",vector_before)==owners
    cost_before=bytes(uc.mem_read(cost_owner,56))
    loss_before=bytes(uc.mem_read(loss_owner,16))
    point_before=bytes(uc.mem_read(point_source,28))

    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,pin in PINS.items():
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==pin,(
            "checkpoint467 original ARM64 caller opcode changed",hex(pc),pin,
            [(i.mnemonic,i.op_str) for i in ins])

    pcs=[]
    original_opcodes=[]
    callsite=None
    call_insn=None
    call_registers=None
    saw_store=False
    saw_exit=False
    visited_postloop=False
    def observe(u,pc,size,_):
        nonlocal callsite,call_insn,call_registers
        nonlocal saw_store,saw_exit,visited_postloop
        if len(pcs)>=96 or pc not in CALLER_PCS:
            u.emu_stop()
            raise AssertionError(("checkpoint467 unexpected original caller PC",
                                   hex(pc),[hex(x) for x in pcs[-25:]]))
        ins=list(cs.disasm(bytes(u.mem_read(pc,4)),pc))
        assert len(ins)==1,("checkpoint467 undecodable source opcode",hex(pc))
        i=ins[0]
        if len(pcs)<len(PREFIX):
            assert pc==PREFIX[len(pcs)],(
                "checkpoint467 four-input caller prefix diverged",
                hex(pc),hex(PREFIX[len(pcs)]))
        pcs.append(pc)
        original_opcodes.append((hex(pc),i.mnemonic,i.op_str))
        if pc==FOURTH_RESULT_STORE:
            assert u.reg_read(UC_ARM64_REG_X0)==fourth_object_pointer
            assert u.reg_read(UC_ARM64_REG_X24)==4
            assert u.reg_read(UC_ARM64_REG_X25)==4
            assert struct.unpack("<4Q",bytes(u.mem_read(parameter_result_buffer,32)))==(
                first_object_pointer,second_object_pointer,third_object_pointer,0)
            saw_store=True
        if pc==LOOP_EXIT_BRANCH:
            assert saw_store
            assert struct.unpack("<4Q",bytes(u.mem_read(parameter_result_buffer,32)))==owners
            saw_exit=True
        if pc==POST_LOOP:
            assert saw_exit
            visited_postloop=True
        if i.mnemonic in ("bl","blr"):
            assert saw_store and saw_exit and visited_postloop
            callsite=pc
            call_insn=(i.mnemonic,i.op_str)
            regs=(UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
                  UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_X5,
                  UC_ARM64_REG_X6,UC_ARM64_REG_X7)
            call_registers=[u.reg_read(r) for r in regs]
            u.emu_stop()
        elif i.mnemonic in ("ret","br"):
            u.emu_stop()
            raise AssertionError(("checkpoint467 native function exited before identifying "
                                  "next call boundary",hex(pc),i.mnemonic,i.op_str))
    hook=uc.hook_add(UC_HOOK_CODE,observe)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=120)
    finally:
        uc.hook_del(hook)
    assert callsite and uc.reg_read(UC_ARM64_REG_PC)==callsite
    assert pcs[:len(PREFIX)]==list(PREFIX)
    assert saw_store and saw_exit and visited_postloop
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp,(
        "source Ceres caller SP changed before next call",hex(uc.reg_read(UC_ARM64_REG_SP)))
    assert uc.reg_read(UC_ARM64_REG_X24)==4
    assert uc.reg_read(UC_ARM64_REG_X25)==4
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==owners

    # Only the source caller may fill its final temporary result entry.
    # Native registered trees and owner vector must stay exactly as produced
    # by checkpoint466; no Python repair of any source-owned data.
    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    for p,expected in zip(
            (first_tree_pointer,second_tree_pointer,
             third_tree_pointer,fourth_tree_pointer),tree_before):
        assert bytes(uc.mem_read(p,48))==expected
    for p,expected in zip(owners,owner_before):
        assert bytes(uc.mem_read(p,80))==expected
    assert bytes(uc.mem_read(owner_vector_header,56))==header_before
    assert bytes(uc.mem_read(three_owner_vector_pointer,32))==vector_before
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert bytes(uc.mem_read(cost_owner,56))==cost_before
    assert bytes(uc.mem_read(loss_owner,16))==loss_before
    assert bytes(uc.mem_read(point_source,28))==point_before
    # Independent opt-in original allocator continuation. All checkpoint467
    # source-native return-array and PImpl invariants above remain checked
    # before checkpoint468 executes the original BL 0x1348b8.
    allocator_468=None
    if (os.environ.get("PHOTOSPHERE_FOURTH_CERES468")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES469")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES470")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES471")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES472")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES473")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES474")=="1"):
        source468=(Path(__file__).resolve().parents[1]/
                   "checkpoint468/live_post_four_parameters_allocator.py")
        spec468=spec_from_file_location("photosphere_post_four_alloc_468",source468)
        assert spec468 and spec468.loader
        module468=module_from_spec(spec468)
        spec468.loader.exec_module(module468)
        allocator_468=module468.source_original_post_four_parameters_allocator_468(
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
            cost_owner=cost_owner,loss_owner=loss_owner,point_source=point_source)
        assert allocator_468["original_post_four_parameter_32byte_source_malloc_BL_executed"]
        assert allocator_468["original_post_four_parameter_next_call_not_executed"]
    return {
        "checkpoint":467,
        "original_source_468_post_four_allocator_probe":allocator_468,
        "original_fourth_parameter_final_result_store_source_executed":True,
        "original_four_parameter_native_loop_exited":True,
        "original_four_parameter_result_array_all_four_owners":True,
        "original_fourth_parameter_native_tree_count_four_unchanged":True,
        "original_fourth_parameter_native_tree_colors_unchanged":True,
        "original_fourth_parameter_four_80byte_owners_unchanged":True,
        "original_fourth_parameter_source_owner_vector_unchanged":True,
        "original_fourth_parameter_point_cost_loss_unchanged":True,
        "original_fourth_parameter_original_input_pointers_unchanged":True,
        "original_next_native_call_not_executed":True,
        "original_next_native_callsite":hex(callsite),
        "original_next_native_call_mnemonic":call_insn[0],
        "original_next_native_call_operand":call_insn[1],
        "original_next_native_call_argument_registers":[hex(x) for x in call_registers],
        "original_caller_source_native_pc_trace":[hex(x) for x in pcs],
        "original_caller_source_native_opcode_trace":original_opcodes,
        "original_four_parameter_result_array_sha256":hashlib.sha256(
            bytes(uc.mem_read(parameter_result_buffer,32))).hexdigest(),
        "original_ceres_residual_registration_not_verified":True,
        "original_ceres_optimizer_unexecuted":True,
    }
