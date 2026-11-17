"""Checkpoint475: original ARM64 Ceres cost-ownership root rebalance.

Continue the source-created 48-byte ownership node from checkpoint474.
Execute the original 0x134aa8 BL 0x110170 and its callee, stopping at
0x134aac *before* the next caller instruction. Only native ARM64 writes
may change node/tree state; preserve the verified residual vector, parameter
owners, cost/loss/point input and camera predecessor state.

This is a bounded source-native tree-helper receipt, not proof of complete
residual registration, Ceres optimization, or Bionic parity.
"""
import hashlib
import struct
import os
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_X0,
    UC_ARM64_REG_X1, UC_ARM64_REG_X30,
)

CALLSITE=0x134aa8
BALANCE_ENTRY=0x110170
BALANCE_LIMIT=0x1103b0
CALLER_RETURN=0x134aac
ALLOWED={CALLSITE,CALLER_RETURN}|set(range(BALANCE_ENTRY,BALANCE_LIMIT,4))


def source_original_residual_ownership_rebalance_475(
        vm, solver_sp, *, pimpl_pointer, new_node_pointer, cost_owner,
        loss_owner, protected_snapshots):
    uc=vm.uc
    caller_sp=solver_sp-0xd0
    assert uc.reg_read(UC_ARM64_REG_PC)==CALLSITE
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    assert uc.reg_read(UC_ARM64_REG_X0)==new_node_pointer
    assert uc.reg_read(UC_ARM64_REG_X1)==new_node_pointer
    assert new_node_pointer and new_node_pointer%16==0

    # Do not confuse the auxiliary residual vector's successful append with
    # this distinct map, whose +0x20 payload is the cost-function owner.
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    node_before=bytes(uc.mem_read(new_node_pointer,48))
    assert struct.unpack_from("<Q",pimpl_before,0x90)[0]==new_node_pointer
    assert struct.unpack_from("<Q",pimpl_before,0x98)[0]==new_node_pointer
    assert struct.unpack_from("<3Q",node_before)==(0,0,pimpl_pointer+0x98)
    assert struct.unpack_from("<Q",node_before,0x20)[0]==cost_owner
    assert struct.unpack_from("<I",node_before,0x28)[0]==0
    for ptr,expected in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(expected)))==expected,(
            "checkpoint475 changed protected predecessor before helper",hex(ptr))

    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    def decode(pc):
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1,("checkpoint475 source instruction undecodable",hex(pc))
        return ins[0]
    assert (decode(CALLSITE).mnemonic,decode(CALLSITE).op_str)==(
        "bl","#0x110170")
    assert (decode(BALANCE_ENTRY).mnemonic,decode(BALANCE_ENTRY).op_str)==(
        "cmp","x1, x0")

    visited=[]
    helper_pcs=[]
    write_events=[]
    reached_return=False
    def watch_write(u,access,address,size,value,_):
        if (pimpl_pointer<=address<pimpl_pointer+192 or
                new_node_pointer<=address<new_node_pointer+48):
            write_events.append({
                "pc":hex(u.reg_read(UC_ARM64_REG_PC)),
                "address":hex(address),"size":size,"value":hex(value),
            })
    def watch_code(u,pc,size,_):
        nonlocal reached_return
        if pc not in ALLOWED or len(visited)>480:
            u.emu_stop()
            raise AssertionError((
                "checkpoint475 native rebalance escaped verified range",
                hex(pc),[hex(v) for v in visited[-24:]]))
        visited.append(pc)
        if pc==CALLER_RETURN:
            assert helper_pcs and helper_pcs[0]==BALANCE_ENTRY
            reached_return=True
            u.emu_stop()
            return
        ins=decode(pc)
        if pc==CALLSITE:
            assert len(visited)==1
            assert (ins.mnemonic,ins.op_str)==("bl","#0x110170")
            assert u.reg_read(UC_ARM64_REG_X0)==new_node_pointer
            assert u.reg_read(UC_ARM64_REG_X1)==new_node_pointer
        else:
            helper_pcs.append(pc)
            if pc==BALANCE_ENTRY:
                assert u.reg_read(UC_ARM64_REG_X30)==CALLER_RETURN
                assert u.reg_read(UC_ARM64_REG_X0)==new_node_pointer
                assert u.reg_read(UC_ARM64_REG_X1)==new_node_pointer
            # Nested helper call or imported execution must be researched
            # independently; neither is silently substituted or skipped.
            if ins.mnemonic in ("bl","blr","br"):
                u.emu_stop()
                raise AssertionError((
                    "checkpoint475 unexpected nested native dependency",
                    hex(pc),ins.mnemonic,ins.op_str))
    write_hook=uc.hook_add(UC_HOOK_MEM_WRITE,watch_write)
    code_hook=uc.hook_add(UC_HOOK_CODE,watch_code)
    try:
        uc.emu_start(CALLSITE,vm.ns["RET"],timeout=5_000_000,count=500)
    finally:
        uc.hook_del(code_hook)
        uc.hook_del(write_hook)

    assert reached_return and visited[0]==CALLSITE
    assert visited[1]==BALANCE_ENTRY and visited[-1]==CALLER_RETURN
    assert uc.reg_read(UC_ARM64_REG_PC)==CALLER_RETURN
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    for ptr,expected in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(expected)))==expected,(
            "checkpoint475 native helper mutated protected predecessor",hex(ptr))
    pimpl_after=bytes(uc.mem_read(pimpl_pointer,192))
    node_after=bytes(uc.mem_read(new_node_pointer,48))
    modified_offsets=[i for i,(a,b) in enumerate(zip(
        pimpl_before,pimpl_after)) if a!=b]
    assert all(0x90<=i<0xc0 for i in modified_offsets),(
        "checkpoint475 unexpected parameter/auxiliary PImpl mutation",
        modified_offsets)
    assert struct.unpack_from("<2Q",pimpl_after,0x90)==(
        new_node_pointer,new_node_pointer)
    assert struct.unpack_from("<3Q",node_after)==(0,0,pimpl_pointer+0x98)
    assert struct.unpack_from("<Q",node_after,0x20)[0]==cost_owner
    assert struct.unpack_from("<I",node_after,0x28)[0]==0
    assert node_after[24]==1,(
        "checkpoint475 original cost-ownership root not black",
        node_before[24],node_after[24])
    # Source checkpoint475 is complete at the pre-caller return boundary.
    # Optional checkpoint476 now continues the same live original VM,
    # without modifying this probe's historical standalone stop or receipt.
    caller_476=None
    if os.environ.get("PHOTOSPHERE_FOURTH_CERES476")=="1":
        source476=(Path(__file__).resolve().parents[1]/
                   "checkpoint476/live_cost_ownership_caller.py")
        spec476=spec_from_file_location(
            "photosphere_original_cost_ownership_caller476",source476)
        assert spec476 and spec476.loader
        module476=module_from_spec(spec476)
        spec476.loader.exec_module(module476)
        caller_476=module476.source_original_cost_ownership_caller_476(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            new_node_pointer=new_node_pointer,cost_owner=cost_owner,
            loss_owner=loss_owner,protected_snapshots=protected_snapshots)
        assert caller_476["original_source_next_dependency_not_executed"]
        assert caller_476["original_source_protected_residual_parameter_state_retained"]
    return {
        "original_source_476_cost_ownership_caller_probe":caller_476,
        "checkpoint":475,
        "original_source_rebalance_callsite":hex(CALLSITE),
        "original_source_rebalance_native_entry":hex(BALANCE_ENTRY),
        "original_source_rebalance_caller_return":hex(CALLER_RETURN),
        "original_source_rebalance_helper_native_executed":True,
        "original_source_rebalance_return_reached":True,
        "original_source_cost_ownership_root_is_new_node":True,
        "original_source_cost_ownership_root_black":True,
        "original_source_cost_ownership_root_color_before":node_before[24],
        "original_source_cost_ownership_root_color_after":node_after[24],
        "original_source_cost_ownership_node_sha256_before":
            hashlib.sha256(node_before).hexdigest(),
        "original_source_cost_ownership_node_sha256_after":
            hashlib.sha256(node_after).hexdigest(),
        "original_source_pimpl_changed_offsets":modified_offsets,
        "original_source_native_pimpl_node_writes":write_events,
        "original_source_native_helper_trace":[
            [hex(pc),decode(pc).mnemonic,decode(pc).op_str]
            for pc in helper_pcs],
        "original_source_native_pc_trace":[hex(pc) for pc in visited],
        "original_source_protected_predecessors_unchanged":True,
        "original_source_caller_continuation_not_executed":True,
        "original_ceres_full_residual_registration_unverified":True,
        "original_ceres_optimizer_unexecuted":True,
    }
