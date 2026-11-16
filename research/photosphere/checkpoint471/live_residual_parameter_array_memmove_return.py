"""Checkpoint471: original ARM64 residual parameter array copy and ctor return.

Resume the exact checkpoint470 source-original Ceres constructor tail branch
at 0x14d288 -> imported memmove 0x3fbca0. Permit ONLY the VM's existing
explicit host memmove substitute, instrumenting and delegating to its
pre-existing override (never writing the copy in this probe). Observe the
original LR return to the Ceres AddResidualBlock caller 0x1348e0 and STOP
before executing caller instructions / residual registration.

Original ELF is never patched. The VM's imported libc memmove remains a
declared host substitute, not proven Android Bionic parity.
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
    UC_ARM64_REG_X20,UC_ARM64_REG_X21,UC_ARM64_REG_X23,
    UC_ARM64_REG_X24,UC_ARM64_REG_X25,UC_ARM64_REG_X30,
)

ENTRY=0x14d288
MEMMOVE_IMPORT=0x3fbca0
CALLER_RETURN=0x1348e0
PINS={ENTRY:("b","#0x3fbca0")}

def source_original_residual_parameter_array_memmove_return_471(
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
    tree_pointers=(first_tree_pointer,second_tree_pointer,
                   third_tree_pointer,fourth_tree_pointer)
    source_result=struct.pack("<4Q",*owners)
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    assert uc.reg_read(UC_ARM64_REG_X30)==CALLER_RETURN
    assert uc.reg_read(UC_ARM64_REG_X0)==parameter_array_pointer
    assert uc.reg_read(UC_ARM64_REG_X1)==parameter_result_buffer
    assert uc.reg_read(UC_ARM64_REG_X2)==32
    assert uc.reg_read(UC_ARM64_REG_X24)==4
    assert uc.reg_read(UC_ARM64_REG_X25)==4
    assert residual_owner_pointer and parameter_array_pointer
    assert residual_owner_pointer!=parameter_array_pointer
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==owners
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes

    residual_before=bytes(uc.mem_read(residual_owner_pointer,32))
    assert struct.unpack_from("<2Q",residual_before)==(cost_owner,loss_owner)
    assert struct.unpack_from("<Q",residual_before,0x10)[0]==parameter_array_pointer
    # 469 source MOV W19,W4 and 470 source STR W19 preserve the actual
    # constructor W4 argument, which the original 468 ABI records as ZERO.
    # Do not confuse this metadata with the separate 4-entry source vector.
    assert struct.unpack_from("<I",residual_before,0x18)[0]==0
    array_before=bytes(uc.mem_read(parameter_array_pointer,32))
    assert array_before!=source_result,(
        "copy destination was already filled before source memmove",array_before.hex())
    source_before=bytes(uc.mem_read(parameter_result_buffer,32))
    assert source_before==source_result
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    assert struct.unpack_from("<3Q",pimpl_before,0x30)==(
        fourth_tree_pointer,first_tree_pointer,4)
    tree_before=[bytes(uc.mem_read(p,48)) for p in tree_pointers]
    owner_before=[bytes(uc.mem_read(p,80)) for p in owners]
    assert [struct.unpack_from("<2Q",n,32) for n in tree_before]==list(zip(source,owners))
    assert [n[24] for n in tree_before]==[1,1,1,0]
    assert [struct.unpack_from("<QI",n) for n in owner_before]==[
        (source[0],4),(source[1],4),(source[2],2),(source[3],1)]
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

    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pin=list(cs.disasm(bytes(uc.mem_read(ENTRY,4)),ENTRY))
    assert len(pin)==1 and (pin[0].mnemonic,pin[0].op_str)==PINS[ENTRY]
    assert MEMMOVE_IMPORT in vm.overrides,(
        "checkpoint471 cannot execute without existing declared host memmove override")
    original_import=vm.overrides[MEMMOVE_IMPORT]
    assert callable(original_import)

    pc_trace=[]
    observed_copy=[]
    return_seen=False
    def verified_memmove(v):
        assert not observed_copy,"checkpoint471 imported memmove called more than once"
        assert v.uc.reg_read(UC_ARM64_REG_X30)==CALLER_RETURN
        dst=v.uc.reg_read(UC_ARM64_REG_X0)
        src=v.uc.reg_read(UC_ARM64_REG_X1)
        n=v.uc.reg_read(UC_ARM64_REG_X2)
        assert (dst,src,n)==(parameter_array_pointer,parameter_result_buffer,32),(
            "source constructor copy ABI",tuple(map(hex,(dst,src,n))))
        assert v.uc.reg_read(UC_ARM64_REG_SP)==caller_sp
        assert bytes(v.uc.mem_read(src,n))==source_result
        assert bytes(v.uc.mem_read(dst,n))==array_before
        observed_copy.append({"source_import_pc":hex(MEMMOVE_IMPORT),
                              "destination":hex(dst),"source":hex(src),
                              "byte_count":n,"original_delegate_used":True})
        # The existing VM imported Bionic/memmove substitute owns the memory
        # operation and native return. No Python mem_write or PC patch here.
        original_import(v)
        assert bytes(v.uc.mem_read(dst,n))==source_result
        assert v.uc.reg_read(UC_ARM64_REG_X0)==dst
        assert v.uc.reg_read(UC_ARM64_REG_PC)==CALLER_RETURN

    def observe(u,pc,size,_):
        nonlocal return_seen
        if pc not in (ENTRY,MEMMOVE_IMPORT,CALLER_RETURN) or len(pc_trace)>8:
            u.emu_stop()
            raise AssertionError(("checkpoint471 unexpected PC following original tail branch",
                                  hex(pc),[hex(x) for x in pc_trace]))
        pc_trace.append(hex(pc))
        if pc==ENTRY:
            assert pc_trace[0]==hex(ENTRY)
            assert (u.reg_read(UC_ARM64_REG_X0),
                    u.reg_read(UC_ARM64_REG_X1),
                    u.reg_read(UC_ARM64_REG_X2))==(
                    parameter_array_pointer,parameter_result_buffer,32)
        elif pc==CALLER_RETURN:
            assert len(observed_copy)==1
            assert bytes(u.mem_read(parameter_array_pointer,32))==source_result
            assert u.reg_read(UC_ARM64_REG_SP)==caller_sp
            return_seen=True
            u.emu_stop()

    vm.overrides[MEMMOVE_IMPORT]=verified_memmove
    hook=uc.hook_add(UC_HOOK_CODE,observe)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=50)
    finally:
        uc.hook_del(hook)
        vm.overrides[MEMMOVE_IMPORT]=original_import
    assert len(observed_copy)==1
    assert return_seen
    assert uc.reg_read(UC_ARM64_REG_PC)==CALLER_RETURN
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    assert bytes(uc.mem_read(parameter_array_pointer,32))==source_result
    assert bytes(uc.mem_read(parameter_result_buffer,32))==source_before
    assert bytes(uc.mem_read(residual_owner_pointer,32))==residual_before
    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    for ptr,before in zip(tree_pointers,tree_before):
        assert bytes(uc.mem_read(ptr,48))==before
    for ptr,before in zip(owners,owner_before):
        assert bytes(uc.mem_read(ptr,80))==before
    assert bytes(uc.mem_read(vector_owner,56))==header_before
    assert bytes(uc.mem_read(three_owner_vector_pointer,32))==vector_before
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert bytes(uc.mem_read(cost_owner,56))==cost_before
    assert bytes(uc.mem_read(loss_owner,16))==loss_before
    assert bytes(uc.mem_read(point_source,28))==point_before

    # Historical checkpoint471 stops at original source Ceres caller return.
    # Only optional 472 executes the original AddResidualBlock continuation.
    caller_472=None
    if (os.environ.get("PHOTOSPHERE_FOURTH_CERES472")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES473")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES474")=="1"):
        path472=(Path(__file__).resolve().parents[1]/
                 "checkpoint472/live_residual_registration_caller_frontier.py")
        spec472=spec_from_file_location("photosphere_ceres_caller_472",path472)
        assert spec472 and spec472.loader
        module472=module_from_spec(spec472)
        spec472.loader.exec_module(module472)
        caller_472=module472.source_original_residual_caller_frontier_472(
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
            residual_owner_pointer=residual_owner_pointer,
            parameter_array_pointer=parameter_array_pointer)
        assert caller_472["original_residual_first_caller_return_source_executed"]
        assert caller_472["original_residual_source_caller_next_dependency_not_executed"]
    return {
        "checkpoint":471,
        "original_source_472_residual_caller_frontier_probe":caller_472,
        "original_residual_native_tail_branch_executed":True,
        "original_residual_host_memmove_existing_override_executed_once":True,
        "original_residual_host_memmove_byte_count":32,
        "original_residual_native_constructor_return_reached":True,
        "original_residual_constructor_caller_return_pc":hex(CALLER_RETURN),
        "original_residual_parameter_array_all_four_source_owner_pointers_verified":True,
        "original_residual_parameter_array_pointer":hex(parameter_array_pointer),
        "original_residual_parameter_array_sha256_before_copy":hashlib.sha256(
            array_before).hexdigest(),
        "original_residual_parameter_array_sha256_after_copy":hashlib.sha256(
            source_result).hexdigest(),
        "original_residual_object_cost_loss_and_array_metadata_unchanged":True,
        "original_residual_192byte_pimpl_four_nodes_owners_unchanged":True,
        "original_residual_56byte_owner_vector_unchanged":True,
        "original_residual_input_point_cost_loss_unchanged":True,
        "original_residual_source_result_array_unchanged":True,
        "original_residual_original_caller_not_executed":True,
        "original_residual_imported_bionic_unverified":True,
        "original_residual_registration_unexecuted":True,
        "original_ceres_optimizer_unexecuted":True,
        "original_residual_copy_source_native_pc_trace":pc_trace,
        "original_residual_copy_host_receipt":observed_copy[0],
    }
