"""Checkpoint479: native Ceres Huber-loss ownership caller after RB root recolor.

Checkpoint478 returned from source ARM64 helper 0x110170 at 0x134b7c
after writing red->black in the second, distinct owner tree.
This probe executes the untouched original caller to its *next*
unresolved BL/BLR/BR/RET or out-of-window branch and records the native
loss-ownership tree count/metadata mutations without synthesizing writes.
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

ENTRY=0x134b7c
CALLER_LIMIT=0x134d40
ALLOWED=set(range(ENTRY,CALLER_LIMIT,4))
ARG_REGS=(UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2,
          UC_ARM64_REG_X3, UC_ARM64_REG_X4, UC_ARM64_REG_X5,
          UC_ARM64_REG_X6, UC_ARM64_REG_X7)


def source_original_huber_ownership_caller_479(
        vm, solver_sp, *, pimpl_pointer, first_node_pointer,
        loss_node_pointer, cost_owner, loss_owner, protected_snapshots):
    uc=vm.uc
    caller_sp=solver_sp-0xd0
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp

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
    assert loss_node_before[0x18]==1
    assert struct.unpack_from("<QI",loss_node_before,0x20)==(loss_owner,0)
    for ptr,expected in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(expected)))==expected,(
            "checkpoint479 protected predecessor changed at entry",hex(ptr))

    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    visited=[]
    opcodes=[]
    native_writes=[]
    boundary_pc=None
    boundary_op=None
    boundary_reason=None
    boundary_args=None
    boundary_sp=None
    def on_write(u,access,address,size,value,_):
        if (pimpl_pointer<=address<pimpl_pointer+192 or
                first_node_pointer<=address<first_node_pointer+48 or
                loss_node_pointer<=address<loss_node_pointer+48):
            native_writes.append({
                "pc":hex(u.reg_read(UC_ARM64_REG_PC)),
                "address":hex(address),
                "size":size,"value":hex(value),
            })
    def on_code(u,pc,size,_):
        nonlocal boundary_pc,boundary_op,boundary_reason,boundary_args,boundary_sp
        if pc not in ALLOWED or len(visited)>=360:
            u.emu_stop()
            raise AssertionError((
                "checkpoint479 native loss ownership caller escaped verified window",
                hex(pc),[hex(x) for x in visited[-25:]]))
        visited.append(pc)
        ins=list(cs.disasm(bytes(u.mem_read(pc,4)),pc))
        assert len(ins)==1,("checkpoint479 source opcode undecodable",hex(pc))
        i=ins[0]
        opcodes.append([hex(pc),i.mnemonic,i.op_str])
        reason=None
        if i.mnemonic in ("bl","blr","ret","br"):
            reason="next_original_call_or_return_unexecuted"
        elif i.mnemonic=="b" and i.op_str.startswith("#"):
            target=int(i.op_str[1:],16)
            if target not in ALLOWED:
                reason="next_original_external_branch_unexecuted"
        if reason is not None:
            boundary_pc=pc
            boundary_op=[i.mnemonic,i.op_str]
            boundary_reason=reason
            boundary_args=[hex(u.reg_read(reg)) for reg in ARG_REGS]
            boundary_sp=u.reg_read(UC_ARM64_REG_SP)
            u.emu_stop()

    wh=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    ch=uc.hook_add(UC_HOOK_CODE,on_code)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=380)
    finally:
        uc.hook_del(ch)
        uc.hook_del(wh)

    assert len(visited)>=2 and visited[0]==ENTRY
    assert boundary_reason and boundary_pc==visited[-1]
    assert uc.reg_read(UC_ARM64_REG_PC)==boundary_pc
    # The caller may execute its stack epilogue before a native RET;
    # track its SP rather than assuming the stack frame stays active.
    assert boundary_sp is not None and boundary_sp%16==0
    assert caller_sp<=boundary_sp<=solver_sp+0x200,(
        "checkpoint479 unexpected source SP change",
        hex(caller_sp),hex(boundary_sp))
    for ptr,expected in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(expected)))==expected,(
            "checkpoint479 native caller changed protected predecessor",
            hex(ptr))
    pimpl_after=bytes(uc.mem_read(pimpl_pointer,192))
    first_node_after=bytes(uc.mem_read(first_node_pointer,48))
    loss_node_after=bytes(uc.mem_read(loss_node_pointer,48))
    assert first_node_after==first_node_before,(
        "checkpoint479 mutated source cost-function owner tree node")
    assert pimpl_after[:0xa8]==pimpl_before[:0xa8],(
        "checkpoint479 mutated first cost tree or parameter PImpl region")
    pimpl_changed=[i for i,(a,b) in enumerate(zip(pimpl_before,pimpl_after))
                   if a!=b]
    assert all(0xa8<=i<0xc0 for i in pimpl_changed),pimpl_changed
    assert struct.unpack_from("<2Q",pimpl_after,0xa8)==(
        loss_node_pointer,loss_node_pointer)
    assert struct.unpack_from("<3Q",loss_node_after)==(
        0,0,pimpl_pointer+0xb0)
    assert loss_node_after[0x18]==1
    assert struct.unpack_from("<Q",loss_node_after,0x20)[0]==loss_owner
    tree_count_before=struct.unpack_from("<Q",pimpl_before,0xb8)[0]
    tree_count_after=struct.unpack_from("<Q",pimpl_after,0xb8)[0]
    node_count_before=struct.unpack_from("<I",loss_node_before,0x28)[0]
    node_count_after=struct.unpack_from("<I",loss_node_after,0x28)[0]

    # The inherited checkpoint188 VM already hooks original destructor
    # 0x3f1a98. Continue only with this explicitly declared host substitute.
    destructor_480=None
    if os.environ.get("PHOTOSPHERE_FOURTH_CERES480")=="1":
        assert boundary_pc==0x134ba4
        assert boundary_op==["bl","#0x3f1a98"]
        assert tree_count_before==0 and tree_count_after==1
        assert node_count_before==0 and node_count_after==1
        source480=(Path(__file__).resolve().parents[1]/
                   "checkpoint480/live_source_destructor_caller.py")
        spec480=spec_from_file_location(
            "photosphere_original_dtor_caller480",source480)
        assert spec480 and spec480.loader
        module480=module_from_spec(spec480)
        spec480.loader.exec_module(module480)
        destructor_480=module480.source_original_post_huber_destructor_480(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            first_node_pointer=first_node_pointer,
            loss_node_pointer=loss_node_pointer,
            cost_owner=cost_owner,loss_owner=loss_owner,
            protected_snapshots=protected_snapshots)
        assert destructor_480["original_source_destructor_host_return_observed"]
        assert destructor_480["original_source_protected_parameter_and_residual_state_retained"]
    return {
        "original_source_480_destructor_caller_probe":destructor_480,
        "checkpoint":479,
        "original_source_loss_caller_entry":hex(ENTRY),
        "original_source_loss_caller_native_executed":True,
        "original_source_loss_caller_stop_before_boundary":True,
        "original_source_next_native_dependency_pc":hex(boundary_pc),
        "original_source_next_native_dependency_opcode":boundary_op,
        "original_source_next_native_dependency_reason":boundary_reason,
        "original_source_next_native_dependency_args_x0_x7":boundary_args,
        "original_source_sp_at_boundary":hex(boundary_sp),
        "original_source_loss_tree_count_before":tree_count_before,
        "original_source_loss_tree_count_at_stop":tree_count_after,
        "original_source_loss_node_metadata_before":node_count_before,
        "original_source_loss_node_metadata_at_stop":node_count_after,
        "original_source_first_cost_tree_retained":True,
        "original_source_second_loss_tree_root_black_retained":True,
        "original_source_loss_root_payload_matches_huber_owner":True,
        "original_source_four_parameter_and_residual_predecessors_retained":True,
        "original_source_pimpl_changed_offsets":pimpl_changed,
        "original_source_original_arm64_pimpl_and_node_writes":native_writes,
        "original_source_native_pc_trace":[hex(pc) for pc in visited],
        "original_source_native_opcode_trace":opcodes,
        "original_source_loss_node_sha256_before":
            hashlib.sha256(loss_node_before).hexdigest(),
        "original_source_loss_node_sha256_at_stop":
            hashlib.sha256(loss_node_after).hexdigest(),
        "original_source_pimpl_sha256_before":
            hashlib.sha256(pimpl_before).hexdigest(),
        "original_source_pimpl_sha256_at_stop":
            hashlib.sha256(pimpl_after).hexdigest(),
        "original_ceres_all_residuals_registered_unverified":True,
        "original_ceres_optimizer_unexecuted":True,
    }
