"""Checkpoint470: native residual constructor parameter-pointer allocation.

Resume the exactly verified checkpoint469 stop at 0x14d268, execute the
source BL to 0x3f1a90 with X0=32 through the explicitly declared VM
host allocator, then source-native constructor instructions. Stop before
the next BL/BLR, or on genuine return to original Ceres caller 0x1348e0.
Do not synthesize native residual fields or copy pointer words in Python.
"""
import hashlib
import struct
import os
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC,UC_ARM64_REG_SP,UC_ARM64_REG_X0,
    UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X3,
    UC_ARM64_REG_X4,UC_ARM64_REG_X5,UC_ARM64_REG_X6,
    UC_ARM64_REG_X7,UC_ARM64_REG_X19,UC_ARM64_REG_X20,
    UC_ARM64_REG_X21,UC_ARM64_REG_X23,UC_ARM64_REG_X24,
    UC_ARM64_REG_X25,UC_ARM64_REG_X30,
)

ENTRY=0x14d268
ALLOC_IMPORT=0x3f1a90
ALLOC_HOST_SERVICE=0x3f19f4
MEMMOVE_IMPORT=0x3fbca0
EXPECTED_MEMMOVE_BRANCH=0x14d288
RETURN_FROM_ALLOC=0x14d26c
CTOR_START=0x14d238
CTOR_LIMIT=0x14d3d8
CALLER_RETURN=0x1348e0
ALLOWED=set(range(ENTRY,CTOR_LIMIT,4))|{ALLOC_IMPORT,ALLOC_HOST_SERVICE,CALLER_RETURN}
PINS={
    ENTRY:("bl","#0x3f1a90"),
}
ARG_REGS=(UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
          UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_X5,
          UC_ARM64_REG_X6,UC_ARM64_REG_X7)

def source_original_residual_parameter_array_allocator_470(
        vm,solver_sp,*,pimpl_pointer,original_four_parameter_pointer_bytes,
        first_object_pointer,second_object_pointer,
        third_object_pointer,fourth_object_pointer,
        first_tree_pointer,second_tree_pointer,
        third_tree_pointer,fourth_tree_pointer,
        three_owner_vector_pointer,parameter_result_buffer,
        cost_owner,loss_owner,point_source,residual_owner_pointer):
    uc=vm.uc
    caller_sp=solver_sp-0xd0
    source=struct.unpack("<4Q",original_four_parameter_pointer_bytes)
    owners=(first_object_pointer,second_object_pointer,
            third_object_pointer,fourth_object_pointer)
    trees=(first_tree_pointer,second_tree_pointer,
           third_tree_pointer,fourth_tree_pointer)
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp-0x20
    assert uc.reg_read(UC_ARM64_REG_X0)==32
    assert uc.reg_read(UC_ARM64_REG_X21)==residual_owner_pointer
    assert uc.reg_read(UC_ARM64_REG_X20)==caller_sp+0x48
    assert uc.reg_read(UC_ARM64_REG_X30)==CALLER_RETURN
    assert struct.unpack("<2Q",bytes(uc.mem_read(residual_owner_pointer,16)))==(
        cost_owner,loss_owner)
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==owners

    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    assert struct.unpack_from("<3Q",pimpl_before,0x30)==(
        fourth_tree_pointer,first_tree_pointer,4)
    tree_before=[bytes(uc.mem_read(p,48)) for p in trees]
    owner_before=[bytes(uc.mem_read(p,80)) for p in owners]
    assert [struct.unpack_from("<2Q",n,32) for n in tree_before]==list(zip(source,owners))
    assert [n[24] for n in tree_before]==[1,1,1,0]
    assert [struct.unpack_from("<QI",n,0) for n in owner_before]==[
        (source[0],4),(source[1],4),(source[2],2),(source[3],1)]
    vector_owner=struct.unpack_from("<Q",pimpl_before,0x70)[0]
    assert vector_owner
    vector_header=bytes(uc.mem_read(vector_owner,56))
    assert struct.unpack_from("<3Q",vector_header)==(
        three_owner_vector_pointer,three_owner_vector_pointer+32,
        three_owner_vector_pointer+32)
    vector_before=bytes(uc.mem_read(three_owner_vector_pointer,32))
    assert struct.unpack("<4Q",vector_before)==owners
    residual_before=bytes(uc.mem_read(residual_owner_pointer,32))
    cost_before=bytes(uc.mem_read(cost_owner,56))
    loss_before=bytes(uc.mem_read(loss_owner,16))
    point_before=bytes(uc.mem_read(point_source,28))
    input_before=bytes(uc.mem_read(solver_sp+0x2b0,32))
    assert input_before==original_four_parameter_pointer_bytes
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,pin in PINS.items():
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==pin,(
            "checkpoint470 original source opcode differs",hex(pc),pin,
            [(i.mnemonic,i.op_str) for i in ins])

    pcs=[]
    trace=[]
    alloc_count=0
    array_pointer=None
    alloc_returned=False
    stop_reason=None
    next_call=None
    next_op=None
    next_args=None
    native_return_seen=False
    def observe(u,pc,size,_):
        nonlocal alloc_count,array_pointer,alloc_returned
        nonlocal stop_reason,next_call,next_op,next_args,native_return_seen
        if len(pcs)>=320 or pc not in ALLOWED:
            u.emu_stop()
            raise AssertionError(("checkpoint470 original ctor PC outside bounded region",
                                  hex(pc),[hex(x) for x in pcs[-32:]]))
        pcs.append(pc)
        if pc==ALLOC_IMPORT:
            assert pcs[:2]==[ENTRY,ALLOC_IMPORT]
            alloc_count+=1
            assert alloc_count==1
            trace.append([hex(pc),"host-allocator-import","source BL thunk"])
            return
        if pc==ALLOC_HOST_SERVICE:
            assert pcs[:3]==[ENTRY,ALLOC_IMPORT,ALLOC_HOST_SERVICE]
            assert alloc_count==1
            trace.append([hex(pc),"host-allocator-service","declared VM substitute"])
            return
        # Stop at the ORIGINAL source transfer instruction, not at
        # the imported address: VM host callbacks at 0x3fbca0 can mutate
        # PC even when our own hook calls emu_stop at that address.
        # This also guarantees that no host memmove executes here.
        if pc==EXPECTED_MEMMOVE_BRANCH:
            branch=list(cs.disasm(bytes(u.mem_read(pc,4)),pc))
            assert len(branch)==1 and (
                branch[0].mnemonic,branch[0].op_str)==(
                    "b","#0x3fbca0"),(
                    "checkpoint470 unexpected original imported memmove branch",
                    [(i.mnemonic,i.op_str) for i in branch])
            assert alloc_returned
            next_call=pc
            next_op=(branch[0].mnemonic,branch[0].op_str)
            next_args=[u.reg_read(r) for r in ARG_REGS]
            stop_reason="imported_memmove_boundary"
            trace.append([hex(pc),branch[0].mnemonic,branch[0].op_str])
            u.emu_stop()
            return
        ins=list(cs.disasm(bytes(u.mem_read(pc,4)),pc))
        assert len(ins)==1
        i=ins[0]
        trace.append([hex(pc),i.mnemonic,i.op_str])
        if pc==ENTRY:
            assert len(pcs)==1 and (i.mnemonic,i.op_str)==PINS[ENTRY]
            assert u.reg_read(UC_ARM64_REG_X0)==32
        elif pc==RETURN_FROM_ALLOC:
            assert alloc_count==1
            array_pointer=u.reg_read(UC_ARM64_REG_X0)
            assert array_pointer and array_pointer%16==0
            assert array_pointer not in (
                *owners,*trees,residual_owner_pointer,pimpl_pointer,
                three_owner_vector_pointer,parameter_result_buffer,
                vector_owner,cost_owner,loss_owner,point_source)
            alloc_returned=True
        elif pc==CALLER_RETURN:
            assert native_return_seen and alloc_returned
            assert u.reg_read(UC_ARM64_REG_SP)==caller_sp
            stop_reason="constructor_return"
            u.emu_stop()
        elif i.mnemonic in ("bl","blr"):
            assert alloc_returned
            next_call=pc
            next_op=(i.mnemonic,i.op_str)
            next_args=[u.reg_read(r) for r in ARG_REGS]
            stop_reason="next_call"
            u.emu_stop()
        elif i.mnemonic=="ret":
            assert alloc_returned
            assert u.reg_read(UC_ARM64_REG_X30)==CALLER_RETURN
            native_return_seen=True
        elif i.mnemonic=="br":
            u.emu_stop()
            raise AssertionError(("checkpoint470 unexpected indirect branch",
                                  hex(pc),i.op_str))
    hook=uc.hook_add(UC_HOOK_CODE,observe)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=340)
    finally:
        uc.hook_del(hook)
    assert pcs[:4]==[ENTRY,ALLOC_IMPORT,ALLOC_HOST_SERVICE,RETURN_FROM_ALLOC]
    assert alloc_count==1 and alloc_returned and array_pointer
    assert stop_reason in ("next_call","constructor_return","imported_memmove_boundary")
    assert uc.reg_read(UC_ARM64_REG_PC)==(
        next_call if stop_reason=="next_call" else
        EXPECTED_MEMMOVE_BRANCH if stop_reason=="imported_memmove_boundary" else
        CALLER_RETURN)
    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    for ptr,before in zip(trees,tree_before):
        assert bytes(uc.mem_read(ptr,48))==before
    for ptr,before in zip(owners,owner_before):
        assert bytes(uc.mem_read(ptr,80))==before
    assert bytes(uc.mem_read(vector_owner,56))==vector_header
    assert bytes(uc.mem_read(three_owner_vector_pointer,32))==vector_before
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==owners
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==input_before
    assert bytes(uc.mem_read(cost_owner,56))==cost_before
    assert bytes(uc.mem_read(loss_owner,16))==loss_before
    assert bytes(uc.mem_read(point_source,28))==point_before
    residual_after=bytes(uc.mem_read(residual_owner_pointer,32))
    array_after=bytes(uc.mem_read(array_pointer,32))
    # Checkpoint471 executes only after every checkpoint470 postcondition above
    # has passed, retaining the historical stop before 0x14d288.
    copied_return_471=None
    if (os.environ.get("PHOTOSPHERE_FOURTH_CERES471")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES472")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES473")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES474")=="1"):
        assert stop_reason=="imported_memmove_boundary"
        assert next_call==EXPECTED_MEMMOVE_BRANCH
        assert next_op==("b","#0x3fbca0")
        assert next_args[:3]==[
            array_pointer,parameter_result_buffer,32]
        path471=(Path(__file__).resolve().parents[1]/
                 "checkpoint471/live_residual_parameter_array_memmove_return.py")
        spec471=spec_from_file_location("photosphere_residual_memmove_return471",path471)
        assert spec471 and spec471.loader
        module471=module_from_spec(spec471)
        spec471.loader.exec_module(module471)
        copied_return_471=module471.source_original_residual_parameter_array_memmove_return_471(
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
            point_source=point_source,residual_owner_pointer=residual_owner_pointer,
            parameter_array_pointer=array_pointer)
        assert copied_return_471["original_residual_parameter_array_all_four_source_owner_pointers_verified"]
        assert copied_return_471["original_residual_native_constructor_return_reached"]
    return {
        "checkpoint":470,
        "original_source_471_residual_memmove_return_probe":copied_return_471,
        "original_residual_parameter_array_source_32byte_allocator_BL_executed":True,
        "original_residual_parameter_array_host_allocator_substituted":True,
        "original_residual_parameter_array_native_return_observed":True,
        "original_residual_parameter_array_new_pointer":hex(array_pointer),
        "original_residual_parameter_array_payload_sha256":hashlib.sha256(
            array_after).hexdigest(),
        "original_residual_owner_cost_loss_first_two_words_preserved":
            struct.unpack("<2Q",residual_after[:16])==(cost_owner,loss_owner),
        "original_residual_owner_32byte_before_sha256":
            hashlib.sha256(residual_before).hexdigest(),
        "original_residual_owner_32byte_at_stop_sha256":
            hashlib.sha256(residual_after).hexdigest(),
        "original_residual_owner_ctor_stop_reason":stop_reason,
        "original_residual_owner_ctor_completed":stop_reason=="constructor_return",
        "original_residual_owner_next_call_not_executed":stop_reason=="next_call",
        "original_residual_owner_next_dependency_not_executed":
            stop_reason in ("next_call","imported_memmove_boundary"),
        "original_residual_owner_next_import_target":
            hex(MEMMOVE_IMPORT) if stop_reason=="imported_memmove_boundary" else None,
        "original_residual_owner_next_import_service":
            "memmove" if stop_reason=="imported_memmove_boundary" else None,
        "original_residual_owner_next_callsite":
            hex(next_call) if next_call is not None else None,
        "original_residual_owner_next_call_mnemonic":
            next_op[0] if next_op else None,
        "original_residual_owner_next_call_operand":
            next_op[1] if next_op else None,
        "original_residual_owner_next_call_x0_x7":
            [hex(x) for x in next_args] if next_args else None,
        "original_residual_parameter_owners_and_tree_unchanged":True,
        "original_residual_owner_vector_and_result_unchanged":True,
        "original_residual_cost_loss_point_and_sources_unchanged":True,
        "original_residual_parameter_array_native_pc_trace":[hex(x) for x in pcs],
        "original_residual_parameter_array_native_opcode_trace":trace,
        "original_ceres_residual_registration_not_verified":True,
        "original_ceres_optimizer_unexecuted":True,
    }
