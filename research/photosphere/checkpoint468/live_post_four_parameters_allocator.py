"""Checkpoint468: original ARM64 32-byte post-parameter allocator frontier.

Resume same live original GCam 8.8.225 Ceres VM after checkpoint467 at
0x1348b8 BL 0x3f19f4 (X0=32). Execute the source call through the
already-declared host malloc service, then original caller instructions
until the *next* source BL/BLR boundary. Stop before that dependency,
record its opcode/argument registers, and verify the earlier four
native parameter nodes/owners and source cost/camera data unchanged.

Neither original ELF instructions nor solver-owned memory are synthesized.
The malloc service remains host-substituted, not Android Bionic.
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
 UC_ARM64_REG_X7,UC_ARM64_REG_X19,UC_ARM64_REG_X24,
 UC_ARM64_REG_X25,
)

ENTRY=0x1348b8
IMPORT_MALLOC=0x3f19f4
RETURN_FROM_MALLOC=0x1348bc
ALLOWED=set(range(ENTRY,0x134d00,4))|{IMPORT_MALLOC}
PINS={
 ENTRY:("bl","#0x3f19f4"),
}

def source_original_post_four_parameters_allocator_468(
        vm,solver_sp,*,pimpl_pointer,original_four_parameter_pointer_bytes,
        first_object_pointer,second_object_pointer,third_object_pointer,
        fourth_object_pointer,
        first_tree_pointer,second_tree_pointer,third_tree_pointer,
        fourth_tree_pointer,three_owner_vector_pointer,
        parameter_result_buffer,cost_owner,loss_owner,point_source):
    uc=vm.uc
    source=struct.unpack("<4Q",original_four_parameter_pointer_bytes)
    owners=(first_object_pointer,second_object_pointer,
            third_object_pointer,fourth_object_pointer)
    trees=(first_tree_pointer,second_tree_pointer,
           third_tree_pointer,fourth_tree_pointer)
    caller_sp=solver_sp-0xd0
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    assert uc.reg_read(UC_ARM64_REG_X0)==32
    assert uc.reg_read(UC_ARM64_REG_X24)==4
    assert uc.reg_read(UC_ARM64_REG_X25)==4
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==owners
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert [struct.unpack_from("<QI",bytes(uc.mem_read(p,12))) for p in owners]==[
        (source[0],4),(source[1],4),(source[2],2),(source[3],1)]
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    assert struct.unpack_from("<3Q",pimpl_before,0x30)==(
        fourth_tree_pointer,first_tree_pointer,4)
    tree_bytes=[bytes(uc.mem_read(p,48)) for p in trees]
    owner_bytes=[bytes(uc.mem_read(p,80)) for p in owners]
    assert [struct.unpack_from("<2Q",b,32) for b in tree_bytes]==list(zip(source,owners))
    assert [b[24] for b in tree_bytes]==[1,1,1,0]
    vector_owner=struct.unpack_from("<Q",pimpl_before,0x70)[0]
    assert vector_owner
    vector_header=bytes(uc.mem_read(vector_owner,56))
    assert struct.unpack_from("<3Q",vector_header)==(
        three_owner_vector_pointer,three_owner_vector_pointer+32,
        three_owner_vector_pointer+32)
    vector_bytes=bytes(uc.mem_read(three_owner_vector_pointer,32))
    assert struct.unpack("<4Q",vector_bytes)==owners
    cost_bytes=bytes(uc.mem_read(cost_owner,56))
    loss_bytes=bytes(uc.mem_read(loss_owner,16))
    point_bytes=bytes(uc.mem_read(point_source,28))
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,pin in PINS.items():
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==pin,(
            "checkpoint468 original opcode mismatch",hex(pc),pin,
            [(i.mnemonic,i.op_str) for i in ins])
    pcs=[]
    opcode_trace=[]
    malloc_imports=0
    allocated=None
    reached_return=False
    next_callsite=None
    next_call_op=None
    next_args=None
    def observe(u,pc,size,_):
        nonlocal malloc_imports,allocated,reached_return
        nonlocal next_callsite,next_call_op,next_args
        if len(pcs)>=225 or pc not in ALLOWED:
            u.emu_stop()
            raise AssertionError(("checkpoint468 unverified original ARM64 PC",
                                  hex(pc),[hex(x) for x in pcs[-30:]]))
        pcs.append(pc)
        if pc==IMPORT_MALLOC:
            assert len(pcs)>=2 and pcs[0]==ENTRY
            # The source BL at ENTRY pins X0=32. The VM host allocator
            # thunk may normalize registers before this imported PC hook;
            # do not conflate its internal ABI with original ARM64 BL ABI.
            malloc_imports+=1
            assert malloc_imports==1
            opcode_trace.append((hex(pc),"host-malloc-import","declared VM substitute"))
            return
        ins=list(cs.disasm(bytes(u.mem_read(pc,4)),pc))
        assert len(ins)==1
        i=ins[0]
        opcode_trace.append((hex(pc),i.mnemonic,i.op_str))
        if pc==ENTRY:
            assert len(pcs)==1 and (i.mnemonic,i.op_str)==PINS[ENTRY]
            assert u.reg_read(UC_ARM64_REG_X0)==32
        elif pc==RETURN_FROM_MALLOC:
            assert malloc_imports==1
            allocated=u.reg_read(UC_ARM64_REG_X0)
            assert allocated and allocated%16==0
            assert allocated not in (*owners,*trees,parameter_result_buffer,
                pimpl_pointer,vector_owner,three_owner_vector_pointer,
                cost_owner,loss_owner,point_source)
            reached_return=True
        elif i.mnemonic in ("bl","blr"):
            assert reached_return
            next_callsite=pc
            next_call_op=(i.mnemonic,i.op_str)
            next_args=[u.reg_read(r) for r in (
                UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
                UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_X5,
                UC_ARM64_REG_X6,UC_ARM64_REG_X7)]
            u.emu_stop()
        elif i.mnemonic in ("ret","br"):
            u.emu_stop()
            raise AssertionError(("source returned before next residual dependency",
                                  hex(pc),i.mnemonic,i.op_str))
    hook=uc.hook_add(UC_HOOK_CODE,observe)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=240)
    finally:
        uc.hook_del(hook)
    assert malloc_imports==1 and reached_return
    assert pcs[:3]==[ENTRY,IMPORT_MALLOC,RETURN_FROM_MALLOC]
    assert next_callsite is not None and next_callsite>RETURN_FROM_MALLOC
    assert uc.reg_read(UC_ARM64_REG_PC)==next_callsite
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    assert uc.reg_read(UC_ARM64_REG_X24)==4
    assert uc.reg_read(UC_ARM64_REG_X25)==4
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==owners
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    for ptr,b in zip(trees,tree_bytes):
        assert bytes(uc.mem_read(ptr,48))==b
    for ptr,b in zip(owners,owner_bytes):
        assert bytes(uc.mem_read(ptr,80))==b
    assert bytes(uc.mem_read(vector_owner,56))==vector_header
    assert bytes(uc.mem_read(three_owner_vector_pointer,32))==vector_bytes
    assert bytes(uc.mem_read(cost_owner,56))==cost_bytes
    assert bytes(uc.mem_read(loss_owner,16))==loss_bytes
    assert bytes(uc.mem_read(point_source,28))==point_bytes

    # An independent opt-in continuation of the verified 468 stop, which
    # remains before original BL 0x1348dc in the historical 468 receipt.
    residual_469=None
    if (os.environ.get("PHOTOSPHERE_FOURTH_CERES469")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES470")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES471")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES472")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES473")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES474")=="1"):
        assert next_callsite==0x1348dc
        assert next_call_op==("bl","#0x14d238")
        source469=(Path(__file__).resolve().parents[1]/
                   "checkpoint469/live_residual_owner_constructor_frontier.py")
        spec469=spec_from_file_location("photosphere_residual_owner_ctor_469",source469)
        assert spec469 and spec469.loader
        module469=module_from_spec(spec469)
        spec469.loader.exec_module(module469)
        residual_469=module469.source_original_residual_owner_constructor_frontier_469(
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
            cost_owner=cost_owner,loss_owner=loss_owner,point_source=point_source,
            residual_owner_pointer=allocated)
        assert residual_469["original_residual_owner_source_ctor_BL_executed"]
        assert residual_469["original_residual_owner_native_entry_executed"]
    return {
        "checkpoint":468,
        "original_source_469_residual_owner_ctor_probe":residual_469,
        "original_post_four_parameter_32byte_source_malloc_BL_executed":True,
        "original_post_four_parameter_host_malloc_import_substituted":True,
        "original_post_four_parameter_32byte_allocated_pointer":hex(allocated),
        "original_post_four_parameter_32byte_allocated_payload_sha256":hashlib.sha256(
            bytes(uc.mem_read(allocated,32))).hexdigest(),
        "original_post_four_parameter_next_call_not_executed":True,
        "original_post_four_parameter_next_callsite":hex(next_callsite),
        "original_post_four_parameter_next_call_mnemonic":next_call_op[0],
        "original_post_four_parameter_next_call_operand":next_call_op[1],
        "original_post_four_parameter_next_call_x0_x7":[hex(x) for x in next_args],
        "original_post_four_parameter_caller_unchanged_sp":True,
        "original_post_four_parameter_all_four_registered_owner_nodes_unchanged":True,
        "original_post_four_parameter_all_four_owner_metadata_unchanged":True,
        "original_post_four_parameter_owner_vector_unchanged":True,
        "original_post_four_parameter_source_four_result_pointers_unchanged":True,
        "original_post_four_parameter_source_point_cost_loss_unchanged":True,
        "original_post_four_parameter_source_input_pointers_unchanged":True,
        "original_post_four_parameter_native_pc_trace":[hex(x) for x in pcs],
        "original_post_four_parameter_native_opcode_trace":opcode_trace,
        "original_ceres_residual_registration_not_verified":True,
        "original_ceres_optimizer_unexecuted":True,
    }
