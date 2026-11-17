"""Checkpoint476: bounded original ARM64 cost-ownership caller after rebalance.

The original 0x110170 RB-tree helper returned to 0x134aac in checkpoint475.
Execute only original caller instructions until the next unresolved call,
indirect branch, return, or branch leaving the bounded original function.
No host-synthesized Ceres writes and no claim of completed optimization.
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
    UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3,
    UC_ARM64_REG_X4, UC_ARM64_REG_X5, UC_ARM64_REG_X6,
    UC_ARM64_REG_X7,
)

ENTRY=0x134aac
CALLER_LIMIT=0x134d00
ALLOWED=set(range(ENTRY,CALLER_LIMIT,4))
ARG_REGS=(UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2,
          UC_ARM64_REG_X3, UC_ARM64_REG_X4, UC_ARM64_REG_X5,
          UC_ARM64_REG_X6, UC_ARM64_REG_X7)


def source_original_cost_ownership_caller_476(
        vm, solver_sp, *, pimpl_pointer, new_node_pointer, cost_owner,
        loss_owner, protected_snapshots):
    uc=vm.uc
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0
    assert new_node_pointer%16==0
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    node_before=bytes(uc.mem_read(new_node_pointer,48))
    assert struct.unpack_from("<2Q",pimpl_before,0x90)==(
        new_node_pointer,new_node_pointer)
    assert struct.unpack_from("<3Q",node_before)==(
        0,0,pimpl_pointer+0x98)
    assert node_before[0x18]==1
    assert struct.unpack_from("<Q",node_before,0x20)[0]==cost_owner
    for ptr,expected in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(expected)))==expected,(
            "checkpoint476 protected predecessor changed at entry",hex(ptr))

    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    trace=[]
    writes=[]
    visited=[]
    next_pc=None
    next_opcode=None
    next_args=None
    stop_reason=None
    def on_write(u, access, address, size, value, _):
        if (pimpl_pointer<=address<pimpl_pointer+192 or
                new_node_pointer<=address<new_node_pointer+48):
            writes.append({
                "pc":hex(u.reg_read(UC_ARM64_REG_PC)),
                "address":hex(address),"size":size,"value":hex(value),
            })
    def on_code(u, pc, size, _):
        nonlocal next_pc,next_opcode,next_args,stop_reason
        if pc not in ALLOWED or len(visited)>=300:
            u.emu_stop()
            raise AssertionError((
                "checkpoint476 original Ceres caller escaped bounded PC window",
                hex(pc),[hex(v) for v in visited[-25:]]))
        visited.append(pc)
        inst=list(cs.disasm(bytes(u.mem_read(pc,4)),pc))
        assert len(inst)==1,("checkpoint476 undecodable opcode",hex(pc))
        i=inst[0]
        trace.append([hex(pc),i.mnemonic,i.op_str])
        reason=None
        if i.mnemonic in ("bl","blr","ret","br"):
            reason="next_native_call_return_or_indirect_unexecuted"
        elif i.mnemonic=="b" and i.op_str.startswith("#"):
            target=int(i.op_str[1:],16)
            if target not in ALLOWED:
                reason="next_native_external_branch_unexecuted"
        if reason is not None:
            next_pc=pc
            next_opcode=(i.mnemonic,i.op_str)
            next_args=[u.reg_read(r) for r in ARG_REGS]
            stop_reason=reason
            u.emu_stop()
    wh=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    ch=uc.hook_add(UC_HOOK_CODE,on_code)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=320)
    finally:
        uc.hook_del(ch)
        uc.hook_del(wh)

    assert len(visited)>=1 and visited[0]==ENTRY
    assert stop_reason and next_pc==visited[-1]
    assert uc.reg_read(UC_ARM64_REG_PC)==next_pc
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0
    for ptr,expected in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(expected)))==expected,(
            "checkpoint476 original caller changed protected predecessor",hex(ptr))
    pimpl_after=bytes(uc.mem_read(pimpl_pointer,192))
    node_after=bytes(uc.mem_read(new_node_pointer,48))
    changed=[i for i,(a,b) in enumerate(zip(pimpl_before,pimpl_after))
             if a!=b]
    assert all(0x90<=i<0xc0 for i in changed),(
        "checkpoint476 source wrote outside Ceres ownership PImpl window",
        changed)
    assert struct.unpack_from("<2Q",pimpl_after,0x90)==(
        new_node_pointer,new_node_pointer)
    assert struct.unpack_from("<3Q",node_after)==(
        0,0,pimpl_pointer+0x98)
    assert node_after[0x18]==1
    assert struct.unpack_from("<Q",node_after,0x20)[0]==cost_owner

    # +0x90/+0x98 form the observed native ownership-tree header/root.
    # +0xa0 is a candidate count field, analogous to the verified
    # parameter tree +0x40, but its meaning is not assumed until traced.
    count_before=struct.unpack_from("<Q",pimpl_before,0xa0)[0]
    count_after=struct.unpack_from("<Q",pimpl_after,0xa0)[0]
    second_node_477=None
    if os.environ.get("PHOTOSPHERE_FOURTH_CERES477")=="1":
        assert next_pc==0x134b2c
        assert next_opcode==("bl","#0x3f19f4")
        assert uc.reg_read(UC_ARM64_REG_X0)==48
        assert count_before==0 and count_after==1
        source477=(Path(__file__).resolve().parents[1]/
                   "checkpoint477/live_second_ownership_node_allocator.py")
        spec477=spec_from_file_location(
            "photosphere_original_second_ownership_node477",source477)
        assert spec477 and spec477.loader
        module477=module_from_spec(spec477)
        spec477.loader.exec_module(module477)
        second_node_477=module477.source_original_second_ownership_node_477(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            first_node_pointer=new_node_pointer,
            cost_owner=cost_owner,
            loss_owner=loss_owner,
            protected_snapshots=protected_snapshots)
        assert second_node_477["original_source_second_allocator_return_observed"]
        assert second_node_477["original_source_original_cost_tree_retained"]
    return {
        "original_source_477_second_ownership_node_probe":second_node_477,
        "checkpoint":476,
        "original_source_caller_entry":hex(ENTRY),
        "original_source_caller_continuation_executed":len(visited)>1,
        "original_source_next_dependency_not_executed":True,
        "original_source_next_dependency_reason":stop_reason,
        "original_source_next_dependency_pc":hex(next_pc),
        "original_source_next_dependency_opcode":[*next_opcode],
        "original_source_next_dependency_args_x0_x7":[hex(x) for x in next_args],
        "original_source_native_pc_trace":[hex(x) for x in visited],
        "original_source_native_opcode_trace":trace,
        "original_source_native_pimpl_and_node_writes":writes,
        "original_source_pimpl_changed_offsets":changed,
        "original_source_pimpl_ownership_candidate_count_before":count_before,
        "original_source_pimpl_ownership_candidate_count_at_stop":count_after,
        "original_source_pimpl_sha256_before":
            hashlib.sha256(pimpl_before).hexdigest(),
        "original_source_pimpl_sha256_at_stop":
            hashlib.sha256(pimpl_after).hexdigest(),
        "original_source_48byte_node_sha256_before":
            hashlib.sha256(node_before).hexdigest(),
        "original_source_48byte_node_sha256_at_stop":
            hashlib.sha256(node_after).hexdigest(),
        "original_source_first_cost_ownership_node_retained":True,
        "original_source_protected_residual_parameter_state_retained":True,
        "original_ceres_all_residuals_registered_unverified":True,
        "original_ceres_optimizer_unexecuted":True,
    }
