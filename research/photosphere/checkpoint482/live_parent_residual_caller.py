"""Checkpoint482: bounded original ARM64 parent caller after Ceres AddResidualBlock.

Checkpoint481 executed original 0x134bc8 RET and reached parent 0x128e08,
before executing its first instruction (ldr x8, [x21]). Continue that
SAME native GCam VM only to its next unresolved call, branch to an unproved
source region, or backward loop edge. Do not execute a second
AddResidualBlock or solver operation under an assumed prior state.

Native source mutations are observed, never synthesized. The pre-existing
host-substituted free at 0x3f1a98 remains a distinct parity limitation.
"""
import hashlib
import re
import struct
import os
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC,UC_ARM64_REG_SP,
    UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
    UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_X5,
    UC_ARM64_REG_X6,UC_ARM64_REG_X7,UC_ARM64_REG_X8,
    UC_ARM64_REG_X19,UC_ARM64_REG_X20,UC_ARM64_REG_X21,
    UC_ARM64_REG_X22,UC_ARM64_REG_X30,
)

ENTRY=0x128e08
CALLER_LIMIT=0x128fc0
ALLOWED=set(range(ENTRY,CALLER_LIMIT,4))
ARG_REGS=(UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
          UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_X5,
          UC_ARM64_REG_X6,UC_ARM64_REG_X7)


def source_original_parent_residual_caller_482(
        vm,solver_sp,*,pimpl_pointer,first_node_pointer,
        loss_node_pointer,cost_owner,loss_owner,protected_snapshots):
    uc=vm.uc
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp
    x21_at_entry=uc.reg_read(UC_ARM64_REG_X21)
    assert x21_at_entry and x21_at_entry%8==0
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    def decode(pc):
        inst=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(inst)==1,("checkpoint482 undecodable source ARM64",hex(pc))
        return inst[0]
    first=decode(ENTRY)
    assert (first.mnemonic,first.op_str)==("ldr","x8, [x21]")
    x21_first_word=bytes(uc.mem_read(x21_at_entry,8))

    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    cost_node_before=bytes(uc.mem_read(first_node_pointer,48))
    loss_node_before=bytes(uc.mem_read(loss_node_pointer,48))
    assert struct.unpack_from("<3Q",pimpl_before,0x90)==(
        first_node_pointer,first_node_pointer,1)
    assert struct.unpack_from("<3Q",pimpl_before,0xa8)==(
        loss_node_pointer,loss_node_pointer,1)
    assert struct.unpack_from("<QI",cost_node_before,0x20)==(cost_owner,1)
    assert struct.unpack_from("<QI",loss_node_before,0x20)==(loss_owner,1)
    assert cost_node_before[24]==loss_node_before[24]==1
    assert struct.unpack_from("<3Q",cost_node_before)==(
        0,0,pimpl_pointer+0x98)
    assert struct.unpack_from("<3Q",loss_node_before)==(
        0,0,pimpl_pointer+0xb0)
    for ptr,expected in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(expected)))==expected,(
            "checkpoint482 predecessor changed at parent entry",hex(ptr))

    native_pcs=[]
    native_opcodes=[]
    source_writes=[]
    protected_writes=[]
    boundary=None
    # Record all native writes, but constrain the count to this short,
    # bounded parent segment. Attribute protected-state writes explicitly.
    watched=[(pimpl_pointer,192,"problem_pimpl"),
             (first_node_pointer,48,"first_cost_owner_tree_node"),
             (loss_node_pointer,48,"huber_owner_tree_node")]
    watched += [(ptr,len(data),f"protected_predecessor_{idx}")
                for idx,(ptr,data) in enumerate(protected_snapshots)]
    def on_write(u,access,address,size,value,_):
        entry={"pc":hex(u.reg_read(UC_ARM64_REG_PC)),
               "address":hex(address),"size":size,"value":hex(value)}
        source_writes.append(entry)
        assert len(source_writes)<=160,(
            "checkpoint482 too many source writes before next native boundary")
        matching=[name for ptr,length,name in watched
                  if address<ptr+length and address+size>ptr]
        if matching:
            protected_writes.append({**entry,"regions":matching})
    def on_code(u,pc,size,_):
        nonlocal boundary
        if pc not in ALLOWED or len(native_pcs)>=240:
            u.emu_stop()
            raise AssertionError((
                "checkpoint482 original parent left bounded source region",
                hex(pc),[hex(x) for x in native_pcs[-24:]]))
        native_pcs.append(pc)
        inst=decode(pc)
        native_opcodes.append([hex(pc),inst.mnemonic,inst.op_str])
        reason=None
        target=None
        if inst.mnemonic in ("bl","blr","ret","br","svc","brk","hlt"):
            reason="next_original_call_return_or_trap_unexecuted"
        elif (inst.mnemonic=="b" or inst.mnemonic.startswith("b.") or
              inst.mnemonic in ("cbz","cbnz","tbz","tbnz")):
            m=re.search(r"#(0x[0-9a-fA-F]+|[0-9]+)",inst.op_str)
            if m:
                target=int(m.group(1),0)
                if target<ENTRY:
                    reason="next_original_backward_loop_or_branch_unexecuted"
                elif target not in ALLOWED:
                    reason="next_original_external_branch_unexecuted"
            elif inst.mnemonic=="b":
                reason="next_original_unresolved_branch_unexecuted"
        if reason:
            boundary={
                "pc":hex(pc),
                "opcode":[inst.mnemonic,inst.op_str],
                "reason":reason,
                "direct_branch_target":hex(target) if target is not None else None,
                "args_x0_x7":[hex(u.reg_read(x)) for x in ARG_REGS],
                "sp":hex(u.reg_read(UC_ARM64_REG_SP)),
                "x19_x22":[hex(u.reg_read(x)) for x in
                            (UC_ARM64_REG_X19,UC_ARM64_REG_X20,
                             UC_ARM64_REG_X21,UC_ARM64_REG_X22)],
                "x8":hex(u.reg_read(UC_ARM64_REG_X8)),
                "lr":hex(u.reg_read(UC_ARM64_REG_X30)),
            }
            u.emu_stop()

    wh=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    ch=uc.hook_add(UC_HOOK_CODE,on_code)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=260)
    finally:
        uc.hook_del(ch)
        uc.hook_del(wh)

    assert len(native_pcs)>=2 and native_pcs[0]==ENTRY
    assert boundary and boundary["pc"]==hex(native_pcs[-1])
    assert uc.reg_read(UC_ARM64_REG_PC)==native_pcs[-1]
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp
    pimpl_after=bytes(uc.mem_read(pimpl_pointer,192))
    cost_node_after=bytes(uc.mem_read(first_node_pointer,48))
    loss_node_after=bytes(uc.mem_read(loss_node_pointer,48))
    pimpl_changed=[i for i,(a,b) in enumerate(zip(pimpl_before,pimpl_after))
                   if a!=b]
    cost_node_changed=[i for i,(a,b) in enumerate(zip(
        cost_node_before,cost_node_after)) if a!=b]
    loss_node_changed=[i for i,(a,b) in enumerate(zip(
        loss_node_before,loss_node_after)) if a!=b]
    prior_changes=[
        {"index":idx,"ptr":hex(ptr),
         "changed_byte_offsets":[i for i,(a,b) in enumerate(zip(
             expected,bytes(uc.mem_read(ptr,len(expected))))) if a!=b]}
        for idx,(ptr,expected) in enumerate(protected_snapshots)
        if bytes(uc.mem_read(ptr,len(expected)))!=expected]
    assert struct.unpack_from("<2Q",pimpl_after,0x90)==(
        first_node_pointer,first_node_pointer)
    assert struct.unpack_from("<2Q",pimpl_after,0xa8)==(
        loss_node_pointer,loss_node_pointer)
    assert cost_node_after[24]==loss_node_after[24]==1
    assert struct.unpack_from("<Q",cost_node_after,0x20)[0]==cost_owner
    assert struct.unpack_from("<Q",loss_node_after,0x20)[0]==loss_owner
    cost_count=struct.unpack_from("<Q",pimpl_after,0xa0)[0]
    loss_count=struct.unpack_from("<Q",pimpl_after,0xb8)[0]
    assert cost_count>=1 and loss_count>=1
    native_factory_483=None
    if os.environ.get("PHOTOSPHERE_FOURTH_CERES483")=="1":
        assert boundary["pc"]=="0x128e40"
        assert boundary["opcode"]==["bl","#0x129e80"]
        assert boundary["args_x0_x7"][0]=="0x1"
        assert source_writes==[]
        assert protected_writes==[]
        assert prior_changes==[]
        assert not pimpl_changed and not cost_node_changed and not loss_node_changed
        assert cost_count==loss_count==1
        source483=(Path(__file__).resolve().parents[1]/
                   "checkpoint483/live_huber_factory_after_first_residual.py")
        spec483=spec_from_file_location(
            "photosphere_original_post_residual_huber_factory483",source483)
        assert spec483 and spec483.loader
        module483=module_from_spec(spec483)
        spec483.loader.exec_module(module483)
        native_factory_483=module483.source_original_post_first_residual_huber_factory_483(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            first_node_pointer=first_node_pointer,
            loss_node_pointer=loss_node_pointer,
            cost_owner=cost_owner,loss_owner=loss_owner,
            protected_snapshots=protected_snapshots)
        assert native_factory_483["original_source_factory_huber_loss35_verified"]
        assert native_factory_483["original_source_factory_registered_parameter_and_residual_unchanged"]
    return {
        "original_source_483_post_residual_huber_factory_probe":native_factory_483,
        "checkpoint":482,
        "source_original_parent_caller_entry":hex(ENTRY),
        "source_original_parent_first_instruction":[
            hex(ENTRY),first.mnemonic,first.op_str],
        "source_original_parent_native_executed":True,
        "source_original_parent_next_boundary_not_executed":True,
        "source_original_parent_next_boundary":boundary,
        "source_original_parent_entry_x21":hex(x21_at_entry),
        "source_original_parent_entry_x21_first_word":
            x21_first_word.hex(),
        "source_original_parent_source_opcode_trace":native_opcodes,
        "source_original_parent_source_pc_trace":[hex(x) for x in native_pcs],
        "source_original_parent_original_arm64_writes":source_writes,
        "source_original_parent_protected_state_writes":protected_writes,
        "source_original_parent_predecessor_changed_regions":prior_changes,
        "source_original_parent_pimpl_changed_offsets":pimpl_changed,
        "source_original_parent_cost_node_changed_offsets":cost_node_changed,
        "source_original_parent_loss_node_changed_offsets":loss_node_changed,
        "source_original_parent_cost_tree_root_retained":True,
        "source_original_parent_huber_tree_root_retained":True,
        "source_original_parent_cost_tree_count_at_stop":cost_count,
        "source_original_parent_huber_tree_count_at_stop":loss_count,
        "source_original_parent_cost_tree_sha256":
            hashlib.sha256(cost_node_after).hexdigest(),
        "source_original_parent_huber_tree_sha256":
            hashlib.sha256(loss_node_after).hexdigest(),
        "source_original_parent_pimpl_sha256_before":
            hashlib.sha256(pimpl_before).hexdigest(),
        "source_original_parent_pimpl_sha256_at_stop":
            hashlib.sha256(pimpl_after).hexdigest(),
        "source_original_parent_original_free_host_substituted":True,
        "source_original_parent_all_residuals_registered_unverified":True,
        "source_original_parent_optimizer_unexecuted":True,
    }
