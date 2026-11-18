"""Checkpoint480: source-native caller after the known host-substituted destructor.

The original checkpoint479 caller stopped at 0x134ba4 BL #0x3f1a98.
Checkpoint188's pinned ELF VM already identifies 0x3f1a98 as its
DTOR hook and returns directly to LR without running native destructor
or Android deallocation. Explicitly verify that provenance, invoke the
original ARM64 BL using only the inherited hook, and execute original
caller instructions to the next independent native boundary.

Never claim Bionic heap, destructor effects or pixel-level GCam parity.
"""
import hashlib
import struct
import os
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC,UC_ARM64_REG_SP,UC_ARM64_REG_X0,
    UC_ARM64_REG_X1,UC_ARM64_REG_X2,UC_ARM64_REG_X3,
    UC_ARM64_REG_X4,UC_ARM64_REG_X5,UC_ARM64_REG_X6,
    UC_ARM64_REG_X7,UC_ARM64_REG_X30,
)

ENTRY=0x134ba4
HOST_DTOR=0x3f1a98
CALLER_RETURN=0x134ba8
CALLER_LIMIT=0x134d40
ALLOWED=set(range(ENTRY,CALLER_LIMIT,4))|{HOST_DTOR}
ARG_REGS=(UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
          UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_X5,
          UC_ARM64_REG_X6,UC_ARM64_REG_X7)


def source_original_post_huber_destructor_480(
        vm,solver_sp,*,pimpl_pointer,first_node_pointer,
        loss_node_pointer,cost_owner,loss_owner,protected_snapshots):
    uc=vm.uc
    caller_sp=solver_sp-0xd0
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp

    # Original host substitution provenance, not a guessed symbol.
    legacy=(Path(__file__).resolve().parents[1]/
            "checkpoint188/native_builder_probe.py").read_text()
    assert "DTOR=0x3f1a98" in legacy
    assert "if addr==DTOR:" in legacy
    assert ("emu.reg_write(UC_ARM64_REG_PC,emu.reg_read("
            "UC_ARM64_REG_X30)); return") in legacy
    assert vm.ns["ELF_PATH"].name=="liblightcycle.so"
    assert vm.ns["SHA"]=="878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1" if "SHA" in vm.ns else True

    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    def decode(pc):
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1,("checkpoint480 invalid original source instruction",hex(pc))
        return ins[0]
    assert (decode(ENTRY).mnemonic,decode(ENTRY).op_str)==(
        "bl","#0x3f1a98")
    host_original_bytes=bytes(uc.mem_read(HOST_DTOR,16))
    host_original_disassembly=[
        [hex(i.address),i.mnemonic,i.op_str]
        for i in cs.disasm(host_original_bytes,HOST_DTOR)
    ]
    assert len(host_original_disassembly)>=1
    deletion_target=uc.reg_read(UC_ARM64_REG_X0)
    assert deletion_target and deletion_target%16==0
    assert deletion_target not in (pimpl_pointer,first_node_pointer,
                                   loss_node_pointer,cost_owner,loss_owner)
    # Original Ceres's later allocator may extend beyond checkpoint188's
    # early two-megabyte fixture. Verify the actual mapped source pointer
    # by reading its bytes; do not impose that outdated address window.
    temp_before=bytes(uc.mem_read(deletion_target,32))
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    first_before=bytes(uc.mem_read(first_node_pointer,48))
    loss_before=bytes(uc.mem_read(loss_node_pointer,48))
    assert struct.unpack_from("<3Q",pimpl_before,0x90)==(
        first_node_pointer,first_node_pointer,1)
    assert struct.unpack_from("<3Q",pimpl_before,0xa8)==(
        loss_node_pointer,loss_node_pointer,1)
    assert struct.unpack_from("<3Q",first_before)==(
        0,0,pimpl_pointer+0x98)
    assert first_before[0x18]==1
    assert struct.unpack_from("<QI",first_before,0x20)==(cost_owner,1)
    assert struct.unpack_from("<3Q",loss_before)==(
        0,0,pimpl_pointer+0xb0)
    assert loss_before[0x18]==1
    assert struct.unpack_from("<QI",loss_before,0x20)==(loss_owner,1)
    for ptr,data in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(data)))==data,(
            "checkpoint480 predecessor already mutated",hex(ptr))

    pcs=[]
    instructions=[]
    writes=[]
    host_dtor_visits=0
    return_observed=False
    next_pc=None
    next_opcode=None
    next_reason=None
    next_args=None
    next_sp=None
    def on_write(u,access,address,size,value,_):
        if (pimpl_pointer<=address<pimpl_pointer+192 or
                first_node_pointer<=address<first_node_pointer+48 or
                loss_node_pointer<=address<loss_node_pointer+48 or
                deletion_target<=address<deletion_target+32):
            writes.append({
                "pc":hex(u.reg_read(UC_ARM64_REG_PC)),
                "address":hex(address),"size":size,"value":hex(value)})
    def on_code(u,pc,size,_):
        nonlocal host_dtor_visits,return_observed
        nonlocal next_pc,next_opcode,next_reason,next_args,next_sp
        if pc not in ALLOWED or len(pcs)>=400:
            u.emu_stop()
            raise AssertionError((
                "checkpoint480 native caller escaped bounded range",
                hex(pc),[hex(v) for v in pcs[-24:]]))
        pcs.append(pc)
        if pc==HOST_DTOR:
            assert pcs[:2]==[ENTRY,HOST_DTOR]
            host_dtor_visits+=1
            assert host_dtor_visits==1
            assert u.reg_read(UC_ARM64_REG_X30)==CALLER_RETURN
            assert u.reg_read(UC_ARM64_REG_X0)==deletion_target
            instructions.append([
                hex(pc),"host-substituted-destructor",
                "checkpoint188 declared DTOR hook; native body not executed"])
            return
        ins=decode(pc)
        instructions.append([hex(pc),ins.mnemonic,ins.op_str])
        if pc==ENTRY:
            assert pcs==[ENTRY]
            assert (ins.mnemonic,ins.op_str)==("bl","#0x3f1a98")
            return
        if pc==CALLER_RETURN:
            assert host_dtor_visits==1
            return_observed=True
        assert host_dtor_visits==1 and return_observed
        reason=None
        if ins.mnemonic in ("bl","blr","br","ret"):
            reason="next_source_call_or_return_unexecuted"
        elif ins.mnemonic=="b" and ins.op_str.startswith("#"):
            target=int(ins.op_str[1:],16)
            if target not in ALLOWED:
                reason="next_source_external_branch_unexecuted"
        if reason:
            next_pc=pc
            next_opcode=[ins.mnemonic,ins.op_str]
            next_reason=reason
            next_args=[hex(u.reg_read(r)) for r in ARG_REGS]
            next_sp=u.reg_read(UC_ARM64_REG_SP)
            u.emu_stop()
    wh=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    ch=uc.hook_add(UC_HOOK_CODE,on_code)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=440)
    finally:
        uc.hook_del(ch)
        uc.hook_del(wh)

    assert host_dtor_visits==1 and return_observed
    assert pcs[:3]==[ENTRY,HOST_DTOR,CALLER_RETURN]
    assert len(pcs)>=4
    assert next_reason and next_pc==pcs[-1]
    assert uc.reg_read(UC_ARM64_REG_PC)==next_pc
    assert caller_sp<=next_sp<=solver_sp+0x200
    assert next_sp%16==0
    for ptr,data in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(data)))==data,(
            "checkpoint480 original caller mutated protected predecessor",
            hex(ptr))
    pimpl_after=bytes(uc.mem_read(pimpl_pointer,192))
    first_after=bytes(uc.mem_read(first_node_pointer,48))
    loss_after=bytes(uc.mem_read(loss_node_pointer,48))
    temp_after=bytes(uc.mem_read(deletion_target,32))
    assert first_after==first_before
    assert loss_after==loss_before
    assert pimpl_after[0x90:0xc0]==pimpl_before[0x90:0xc0]
    pimpl_changed=[i for i,(a,b) in enumerate(zip(pimpl_before,pimpl_after))
                   if a!=b]
    # Preserve checkpoint480's old pre-RET stop without this opt-in.
    # Checkpoint481 resolves exact ELF relocation and source-executes RET.
    parent_481=None
    if os.environ.get("PHOTOSPHERE_FOURTH_CERES481")=="1":
        assert next_pc==0x134bc8
        assert next_opcode==["ret",""]
        assert next_sp==solver_sp
        source481=(Path(__file__).resolve().parents[1]/
                   "checkpoint481/live_destructor_plt_and_parent_return.py")
        spec481=spec_from_file_location(
            "photosphere_original_destructor_plt_parent481",source481)
        assert spec481 and spec481.loader
        module481=module_from_spec(spec481)
        spec481.loader.exec_module(module481)
        parent_481=module481.source_original_destructor_plt_and_return_481(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            first_node_pointer=first_node_pointer,
            loss_node_pointer=loss_node_pointer,
            cost_owner=cost_owner,loss_owner=loss_owner,
            protected_snapshots=protected_snapshots)
        assert parent_481["source_original_parent_return_reached"]
        assert parent_481["source_original_parameter_and_residual_predecessors_retained"]
    return {
        "original_source_481_destructor_plt_parent_return_probe":parent_481,
        "checkpoint":480,
        "original_source_destructor_callsite":hex(ENTRY),
        "original_source_destructor_target":hex(HOST_DTOR),
        "original_source_host_destructor_provenance":"checkpoint188 native_builder_probe.DTOR",
        "original_source_destructor_native_body_unexecuted":True,
        "original_source_destructor_host_return_substituted":True,
        "original_source_destructor_host_return_observed":True,
        "original_source_destructor_argument_x0":hex(deletion_target),
        "original_source_destructor_original_arm64_bytes_sha256":
            hashlib.sha256(host_original_bytes).hexdigest(),
        "original_source_destructor_original_arm64_disassembly":
            host_original_disassembly,
        "original_source_destructor_argument_bytes_unchanged":
            temp_before==temp_after,
        "original_source_destructor_argument_sha256_before":
            hashlib.sha256(temp_before).hexdigest(),
        "original_source_destructor_argument_sha256_at_stop":
            hashlib.sha256(temp_after).hexdigest(),
        "original_source_native_pc_trace":[hex(x) for x in pcs],
        "original_source_native_opcode_trace":instructions,
        "original_source_caller_resume_at":hex(CALLER_RETURN),
        "original_source_next_native_dependency_not_executed":True,
        "original_source_next_native_dependency_pc":hex(next_pc),
        "original_source_next_native_dependency_opcode":next_opcode,
        "original_source_next_native_dependency_reason":next_reason,
        "original_source_next_native_dependency_args_x0_x7":next_args,
        "original_source_sp_at_boundary":hex(next_sp),
        "original_source_native_pimpl_node_argument_writes":writes,
        "original_source_pimpl_changed_offsets":pimpl_changed,
        "original_source_pimpl_sha256_before":
            hashlib.sha256(pimpl_before).hexdigest(),
        "original_source_pimpl_sha256_at_stop":
            hashlib.sha256(pimpl_after).hexdigest(),
        "original_source_cost_ownership_tree_and_count_retained":True,
        "original_source_huber_ownership_tree_and_count_retained":True,
        "original_source_cost_and_huber_nodes_unchanged":True,
        "original_source_protected_parameter_and_residual_state_retained":True,
        "original_source_bionic_destructor_parity_unverified":True,
        "original_ceres_all_residuals_registered_unverified":True,
        "original_ceres_optimizer_unexecuted":True,
    }
