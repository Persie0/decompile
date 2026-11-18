"""Checkpoint477: original source-native second Ceres ownership-node allocator.

At the verified checkpoint476 stop, original 0x134b2c BL 0x3f19f4
requests 48 bytes with X0=0x30. Continue through the VM's predeclared
malloc import, then execute only original ARM64 caller instructions
until the next native dependency; do not synthesize any tree/node writes.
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
    UC_ARM64_REG_X7, UC_ARM64_REG_X19, UC_ARM64_REG_X30,
)

ENTRY=0x134b2c
HOST_MALLOC=0x3f19f4
RETURN_FROM_MALLOC=0x134b30
CALLER_LIMIT=0x134d00
ALLOWED=set(range(ENTRY,CALLER_LIMIT,4)) | {HOST_MALLOC}
ARG_REGS=(UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
          UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_X5,
          UC_ARM64_REG_X6,UC_ARM64_REG_X7)


def source_original_second_ownership_node_477(
        vm, solver_sp, *, pimpl_pointer, first_node_pointer,
        cost_owner, loss_owner, protected_snapshots):
    uc=vm.uc
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0
    assert uc.reg_read(UC_ARM64_REG_X0)==48
    assert uc.reg_read(UC_ARM64_REG_X19)==pimpl_pointer
    assert first_node_pointer%16==0

    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    first_before=bytes(uc.mem_read(first_node_pointer,48))
    # The first, source-built cost-function ownership tree was counted
    # by checkpoint476. Its header/root/count and node metadata are
    # protected while this *distinct* tree receives its first node.
    assert struct.unpack_from("<3Q",pimpl_before,0x90)==(
        first_node_pointer,first_node_pointer,1)
    assert struct.unpack_from("<3Q",first_before)==(
        0,0,pimpl_pointer+0x98)
    assert first_before[0x18]==1
    assert struct.unpack_from("<QI",first_before,0x20)==(
        cost_owner,1)
    # The last native path followed the empty tree at PImpl+0xb0;
    # record, rather than invent, its candidate header/count.
    second_header_before=struct.unpack_from("<3Q",pimpl_before,0xa8)
    assert second_header_before[1]==0,(
        "checkpoint477 second native ownership root unexpectedly nonempty",
        tuple(hex(p) for p in second_header_before))
    for ptr,expected in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(expected)))==expected,(
            "checkpoint477 protected predecessor modified before malloc",
            hex(ptr))

    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    call_pin=list(cs.disasm(bytes(uc.mem_read(ENTRY,4)),ENTRY))
    assert len(call_pin)==1 and (
        call_pin[0].mnemonic,call_pin[0].op_str)==(
        "bl","#0x3f19f4")
    pcs=[]
    opcodes=[]
    native_writes=[]
    malloc_visits=0
    allocated=None
    allocated_before=None
    next_pc=None
    next_op=None
    next_args=None
    stop_reason=None
    def on_write(u,access,address,size,value,_):
        if (pimpl_pointer<=address<pimpl_pointer+192 or
                first_node_pointer<=address<first_node_pointer+48 or
                allocated is not None and
                allocated<=address<allocated+48):
            native_writes.append({
                "pc":hex(u.reg_read(UC_ARM64_REG_PC)),
                "address":hex(address),"size":size,"value":hex(value)})
    def on_code(u,pc,size,_):
        nonlocal malloc_visits,allocated,allocated_before
        nonlocal next_pc,next_op,next_args,stop_reason
        if pc not in ALLOWED or len(pcs)>=360:
            u.emu_stop()
            raise AssertionError((
                "checkpoint477 original caller left pinned ARM64 window",
                hex(pc),[hex(x) for x in pcs[-24:]]))
        pcs.append(pc)
        if pc==HOST_MALLOC:
            assert pcs[:2]==[ENTRY,HOST_MALLOC]
            malloc_visits+=1
            assert malloc_visits==1
            opcodes.append([hex(pc),"host-malloc-import",
                            "declared VM allocator substitute"])
            return
        inst=list(cs.disasm(bytes(u.mem_read(pc,4)),pc))
        assert len(inst)==1,("checkpoint477 native opcode decode",hex(pc))
        i=inst[0]
        opcodes.append([hex(pc),i.mnemonic,i.op_str])
        if pc==ENTRY:
            assert pcs==[ENTRY]
            assert (i.mnemonic,i.op_str)==("bl","#0x3f19f4")
            assert u.reg_read(UC_ARM64_REG_X0)==48
            return
        if pc==RETURN_FROM_MALLOC:
            assert malloc_visits==1
            allocated=u.reg_read(UC_ARM64_REG_X0)
            assert allocated and allocated%16==0
            assert allocated not in (pimpl_pointer,first_node_pointer,
                                      cost_owner,loss_owner)
            for ptr,expected in protected_snapshots:
                assert not (ptr<=allocated<ptr+len(expected)),(
                    "checkpoint477 new allocation aliases protected source",
                    hex(ptr),hex(allocated))
            allocated_before=bytes(u.mem_read(allocated,48))
            return
        assert allocated is not None
        reason=None
        if i.mnemonic in ("bl","blr","br","ret"):
            reason="next_source_call_or_return_unexecuted"
        elif i.mnemonic=="b" and i.op_str.startswith("#"):
            target=int(i.op_str[1:],16)
            if target not in ALLOWED:
                reason="next_source_external_branch_unexecuted"
        if reason:
            next_pc=pc
            next_op=(i.mnemonic,i.op_str)
            next_args=[u.reg_read(r) for r in ARG_REGS]
            stop_reason=reason
            u.emu_stop()

    wh=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    ch=uc.hook_add(UC_HOOK_CODE,on_code)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=375)
    finally:
        uc.hook_del(ch)
        uc.hook_del(wh)
    assert pcs[:3]==[ENTRY,HOST_MALLOC,RETURN_FROM_MALLOC]
    assert malloc_visits==1 and allocated is not None
    assert allocated_before is not None
    assert stop_reason is not None and next_pc==pcs[-1]
    assert uc.reg_read(UC_ARM64_REG_PC)==next_pc
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0
    for ptr,expected in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(expected)))==expected,(
            "checkpoint477 original ARM64 mutated protected predecessor",
            hex(ptr))
    pimpl_after=bytes(uc.mem_read(pimpl_pointer,192))
    first_after=bytes(uc.mem_read(first_node_pointer,48))
    allocated_after=bytes(uc.mem_read(allocated,48))
    assert first_after==first_before,(
        "checkpoint477 changed previously verified first cost owner node")
    assert pimpl_after[:0xa8]==pimpl_before[:0xa8],(
        "checkpoint477 changed first cost tree / parameter / auxiliary PImpl")
    pimpl_changed=[i for i,(a,b) in enumerate(zip(
        pimpl_before,pimpl_after)) if a!=b]
    assert all(0xa8<=i<0xc0 for i in pimpl_changed),pimpl_changed
    second_header_after=struct.unpack_from("<3Q",pimpl_after,0xa8)
    # These are observed source-data fields, not asserted names/ABI.
    payload_pointer=struct.unpack_from("<Q",allocated_after,0x20)[0]
    payload_matches_loss=payload_pointer==loss_owner
    loss_rebalance_478=None
    if os.environ.get("PHOTOSPHERE_FOURTH_CERES478")=="1":
        assert next_pc==0x134b78
        assert next_op==("bl","#0x110170")
        assert uc.reg_read(UC_ARM64_REG_X0)==allocated
        assert uc.reg_read(UC_ARM64_REG_X1)==allocated
        assert payload_matches_loss
        assert second_header_after==(allocated,allocated,0)
        path478=(Path(__file__).resolve().parents[1]/
                 "checkpoint478/live_huber_loss_tree_rebalance.py")
        spec478=spec_from_file_location(
            "photosphere_original_huber_loss_rebalance478",path478)
        assert spec478 and spec478.loader
        module478=module_from_spec(spec478)
        spec478.loader.exec_module(module478)
        loss_rebalance_478=module478.source_original_huber_loss_tree_rebalance_478(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            first_node_pointer=first_node_pointer,
            loss_node_pointer=allocated,
            cost_owner=cost_owner,loss_owner=loss_owner,
            protected_snapshots=protected_snapshots)
        assert loss_rebalance_478["original_source_loss_rebalance_caller_return_reached"]
        assert loss_rebalance_478["original_source_huber_loss_root_black"]
    return {
        "original_source_478_huber_loss_rebalance_probe":loss_rebalance_478,
        "checkpoint":477,
        "original_source_second_allocator_callsite":hex(ENTRY),
        "original_source_second_allocator_native_executed":True,
        "original_source_second_allocator_host_malloc_substituted":True,
        "original_source_second_allocator_return_observed":True,
        "original_source_second_node_pointer":hex(allocated),
        "original_source_second_node_sha256_before":
            hashlib.sha256(allocated_before).hexdigest(),
        "original_source_second_node_sha256_at_stop":
            hashlib.sha256(allocated_after).hexdigest(),
        "original_source_second_node_payload_native_written":
            allocated_after!=allocated_before,
        "original_source_second_node_payload_pointer":hex(payload_pointer),
        "original_source_second_node_payload_matches_loss_owner":
            payload_matches_loss,
        "original_source_second_tree_header_before":
            [hex(x) for x in second_header_before],
        "original_source_second_tree_header_at_stop":
            [hex(x) for x in second_header_after],
        "original_source_second_tree_root_points_to_new_node":
            second_header_after[1]==allocated,
        "original_source_second_tree_header_changed_offsets":
            pimpl_changed,
        "original_source_original_cost_tree_retained":True,
        "original_source_first_cost_node_and_count_unchanged":True,
        "original_source_four_parameter_and_residual_predecessors_unchanged":True,
        "original_source_second_node_native_pimpl_and_node_writes":
            native_writes,
        "original_source_second_node_native_opcode_trace":opcodes,
        "original_source_second_node_native_pc_trace":[hex(x) for x in pcs],
        "original_source_next_native_dependency_not_executed":True,
        "original_source_next_native_dependency_pc":hex(next_pc),
        "original_source_next_native_dependency_opcode":[*next_op],
        "original_source_next_native_dependency_reason":stop_reason,
        "original_source_next_native_dependency_args_x0_x7":
            [hex(x) for x in next_args],
        "original_ceres_all_residuals_registered_unverified":True,
        "original_ceres_optimizer_unexecuted":True,
    }
