"""Checkpoint478: original ARM64 Huber-loss ownership tree root rebalance.

Checkpoint477 executed the genuine second (loss-owner) 48-byte node
allocation and insertion, stopping at original 0x134b78 BL #0x110170.
Execute that real ARM64 tree helper through its original caller return
0x134b7c, preserving the separate cost tree, residual and parameters.
No artificial node recoloring, count increment, or optimizer execution.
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

CALLSITE=0x134b78
BALANCE_ENTRY=0x110170
BALANCE_LIMIT=0x1103b0
RETURN_PC=0x134b7c
ALLOWED={CALLSITE,RETURN_PC}|set(range(BALANCE_ENTRY,BALANCE_LIMIT,4))


def source_original_huber_loss_tree_rebalance_478(
        vm, solver_sp, *, pimpl_pointer, first_node_pointer,
        loss_node_pointer, cost_owner, loss_owner, protected_snapshots):
    uc=vm.uc
    assert uc.reg_read(UC_ARM64_REG_PC)==CALLSITE
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0
    assert uc.reg_read(UC_ARM64_REG_X0)==loss_node_pointer
    assert uc.reg_read(UC_ARM64_REG_X1)==loss_node_pointer
    assert loss_node_pointer%16==0

    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    first_node_before=bytes(uc.mem_read(first_node_pointer,48))
    loss_node_before=bytes(uc.mem_read(loss_node_pointer,48))
    assert struct.unpack_from("<3Q",pimpl_before,0x90)==(
        first_node_pointer,first_node_pointer,1)
    assert struct.unpack_from("<3Q",first_node_before)==(
        0,0,pimpl_pointer+0x98)
    assert first_node_before[0x18]==1
    assert struct.unpack_from("<QI",first_node_before,0x20)==(cost_owner,1)
    assert struct.unpack_from("<3Q",pimpl_before,0xa8)==(
        loss_node_pointer,loss_node_pointer,0)
    assert struct.unpack_from("<3Q",loss_node_before)==(
        0,0,pimpl_pointer+0xb0)
    assert loss_node_before[0x18]==0
    assert struct.unpack_from("<QI",loss_node_before,0x20)==(loss_owner,0)
    for ptr,expected in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(expected)))==expected,(
            "checkpoint478 protected predecessor mutated at entry",hex(ptr))

    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    def decode(pc):
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1,("checkpoint478 bad original ARM64 instruction",hex(pc))
        return ins[0]
    assert (decode(CALLSITE).mnemonic,decode(CALLSITE).op_str)==(
        "bl","#0x110170")
    assert (decode(BALANCE_ENTRY).mnemonic,decode(BALANCE_ENTRY).op_str)==(
        "cmp","x1, x0")
    visited=[]
    helper_trace=[]
    writes=[]
    reached_return=False
    def on_write(u,access,address,size,value,_):
        if (pimpl_pointer<=address<pimpl_pointer+192 or
                first_node_pointer<=address<first_node_pointer+48 or
                loss_node_pointer<=address<loss_node_pointer+48):
            writes.append({
                "pc":hex(u.reg_read(UC_ARM64_REG_PC)),
                "address":hex(address),"size":size,"value":hex(value),
            })
    def on_code(u,pc,size,_):
        nonlocal reached_return
        if pc not in ALLOWED or len(visited)>480:
            u.emu_stop()
            raise AssertionError((
                "checkpoint478 original Huber-loss rebalance escaped native range",
                hex(pc),[hex(x) for x in visited[-24:]]))
        visited.append(pc)
        if pc==RETURN_PC:
            assert len(visited)>2 and visited[1]==BALANCE_ENTRY
            reached_return=True
            u.emu_stop()
            return
        inst=decode(pc)
        if pc==CALLSITE:
            assert visited==[CALLSITE]
            assert (inst.mnemonic,inst.op_str)==("bl","#0x110170")
            assert u.reg_read(UC_ARM64_REG_X0)==loss_node_pointer
            assert u.reg_read(UC_ARM64_REG_X1)==loss_node_pointer
        else:
            helper_trace.append([hex(pc),inst.mnemonic,inst.op_str])
            if pc==BALANCE_ENTRY:
                assert u.reg_read(UC_ARM64_REG_X30)==RETURN_PC
                assert u.reg_read(UC_ARM64_REG_X0)==loss_node_pointer
                assert u.reg_read(UC_ARM64_REG_X1)==loss_node_pointer
            if inst.mnemonic in ("bl","blr","br"):
                u.emu_stop()
                raise AssertionError((
                    "checkpoint478 unexpected unverified nested native call",
                    hex(pc),inst.mnemonic,inst.op_str))
    wh=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    ch=uc.hook_add(UC_HOOK_CODE,on_code)
    try:
        uc.emu_start(CALLSITE,vm.ns["RET"],timeout=5_000_000,count=500)
    finally:
        uc.hook_del(ch)
        uc.hook_del(wh)

    assert reached_return
    assert visited[0:2]==[CALLSITE,BALANCE_ENTRY]
    assert visited[-1]==RETURN_PC
    assert uc.reg_read(UC_ARM64_REG_PC)==RETURN_PC
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0
    for ptr,expected in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(expected)))==expected,(
            "checkpoint478 ARM64 helper changed protected predecessor",
            hex(ptr))
    pimpl_after=bytes(uc.mem_read(pimpl_pointer,192))
    first_node_after=bytes(uc.mem_read(first_node_pointer,48))
    loss_node_after=bytes(uc.mem_read(loss_node_pointer,48))
    assert first_node_after==first_node_before,(
        "checkpoint478 changed original cost-owner node")
    assert pimpl_after[:0xa8]==pimpl_before[:0xa8],(
        "checkpoint478 mutated original cost/parameter tree PImpl prefix")
    changed=[i for i,(a,b) in enumerate(zip(pimpl_before,pimpl_after))
             if a!=b]
    assert all(0xa8<=i<0xc0 for i in changed),(
        "checkpoint478 unexpected Huber loss PImpl write",changed)
    assert struct.unpack_from("<3Q",pimpl_after,0xa8)==(
        loss_node_pointer,loss_node_pointer,0)
    assert struct.unpack_from("<3Q",loss_node_after)==(
        0,0,pimpl_pointer+0xb0)
    assert struct.unpack_from("<QI",loss_node_after,0x20)==(loss_owner,0)
    assert loss_node_after[0x18]==1,(
        "checkpoint478 native Huber-loss root not recolored black",
        loss_node_before[0x18],loss_node_after[0x18])
    # Checkpoint478 ends at its original return-PC boundary.
    # Checkpoint479 is an explicit opt-in continuation of the same live VM.
    caller_479=None
    if os.environ.get("PHOTOSPHERE_FOURTH_CERES479")=="1":
        source479=(Path(__file__).resolve().parents[1]/
                   "checkpoint479/live_huber_loss_ownership_caller.py")
        spec479=spec_from_file_location(
            "photosphere_original_huber_ownership_caller479",source479)
        assert spec479 and spec479.loader
        module479=module_from_spec(spec479)
        spec479.loader.exec_module(module479)
        caller_479=module479.source_original_huber_ownership_caller_479(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            first_node_pointer=first_node_pointer,
            loss_node_pointer=loss_node_pointer,
            cost_owner=cost_owner,loss_owner=loss_owner,
            protected_snapshots=protected_snapshots)
        assert caller_479["original_source_loss_caller_stop_before_boundary"]
        assert caller_479["original_source_four_parameter_and_residual_predecessors_retained"]
    return {
        "original_source_479_huber_loss_caller_probe":caller_479,
        "checkpoint":478,
        "original_source_loss_rebalance_callsite":hex(CALLSITE),
        "original_source_loss_rebalance_native_entry":hex(BALANCE_ENTRY),
        "original_source_loss_rebalance_caller_return":hex(RETURN_PC),
        "original_source_loss_rebalance_native_executed":True,
        "original_source_loss_rebalance_caller_return_reached":True,
        "original_source_huber_loss_root_is_second_node":True,
        "original_source_huber_loss_root_black":True,
        "original_source_loss_root_color_before":loss_node_before[0x18],
        "original_source_loss_root_color_after":loss_node_after[0x18],
        "original_source_loss_root_payload_matches_original_huber_owner":
            struct.unpack_from("<Q",loss_node_after,0x20)[0]==loss_owner,
        "original_source_loss_tree_count_at_return":
            struct.unpack_from("<Q",pimpl_after,0xb8)[0],
        "original_source_pimpl_changed_offsets":changed,
        "original_source_first_cost_tree_and_node_retained":True,
        "original_source_four_parameter_and_residual_predecessors_retained":True,
        "original_source_native_pimpl_and_node_writes":writes,
        "original_source_native_helper_trace":helper_trace,
        "original_source_native_pc_trace":[hex(x) for x in visited],
        "original_source_loss_node_sha256_before":
            hashlib.sha256(loss_node_before).hexdigest(),
        "original_source_loss_node_sha256_after":
            hashlib.sha256(loss_node_after).hexdigest(),
        "original_source_pimpl_sha256_before":
            hashlib.sha256(pimpl_before).hexdigest(),
        "original_source_pimpl_sha256_after":
            hashlib.sha256(pimpl_after).hexdigest(),
        "original_source_caller_after_rebalance_not_executed":True,
        "original_ceres_all_residuals_registered_unverified":True,
        "original_ceres_optimizer_unexecuted":True,
    }
