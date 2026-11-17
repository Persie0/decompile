"""Checkpoint474: original source Ceres 48-byte residual-node allocator frontier.

Resume original native AddResidualBlock caller at checkpoint473's verified
0x134a5c BL 0x3f19f4, where original source X0=0x30. Execute the actual
ARM64 call through the existing declared VM host malloc substitute, then
original AddResidualBlock instructions until the next native BL/BLR/RET
or branch out of the bounded original caller.

Only original ARM64 source instructions may mutate Ceres state. Collect
node/PImpl writes and distinguish allocation from verified node insertion.
This is not a claim of Android Bionic or full Ceres registration parity.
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
 UC_ARM64_REG_X7,UC_ARM64_REG_X19,UC_ARM64_REG_X22,
 UC_ARM64_REG_X23,UC_ARM64_REG_X24,UC_ARM64_REG_X25,
 UC_ARM64_REG_X30,
)

ENTRY=0x134a5c
HOST_ALLOC=0x3f19f4
RETURN_FROM_ALLOC=0x134a60
CALLER_LIMIT=0x134d00
ALLOWED=set(range(ENTRY,CALLER_LIMIT,4))|{HOST_ALLOC}
CALL_PIN=("bl","#0x3f19f4")
ARG_REGS=(UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
          UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_X5,
          UC_ARM64_REG_X6,UC_ARM64_REG_X7)

def source_original_residual_node_allocator_474(
        vm,solver_sp,*,pimpl_pointer,original_four_parameter_pointer_bytes,
        first_object_pointer,second_object_pointer,third_object_pointer,
        fourth_object_pointer,first_tree_pointer,second_tree_pointer,
        third_tree_pointer,fourth_tree_pointer,three_owner_vector_pointer,
        parameter_result_buffer,cost_owner,loss_owner,point_source,
        residual_owner_pointer,parameter_array_pointer,
        first_residual_vector_storage_pointer):
    uc=vm.uc
    caller_sp=solver_sp-0xd0
    source=struct.unpack("<4Q",original_four_parameter_pointer_bytes)
    owners=(first_object_pointer,second_object_pointer,
            third_object_pointer,fourth_object_pointer)
    trees=(first_tree_pointer,second_tree_pointer,
           third_tree_pointer,fourth_tree_pointer)
    result=struct.pack("<4Q",*owners)
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    assert uc.reg_read(UC_ARM64_REG_X0)==0x30
    assert uc.reg_read(UC_ARM64_REG_X19)==pimpl_pointer
    assert first_residual_vector_storage_pointer%16==0
    assert uc.reg_read(UC_ARM64_REG_X25)!=0
    assert bytes(uc.mem_read(parameter_result_buffer,32))==result
    assert bytes(uc.mem_read(parameter_array_pointer,32))==result
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert struct.unpack("<Q",bytes(uc.mem_read(
        first_residual_vector_storage_pointer,8)))[0]==residual_owner_pointer

    residual_before=bytes(uc.mem_read(residual_owner_pointer,32))
    assert struct.unpack_from("<2Q",residual_before)==(cost_owner,loss_owner)
    assert struct.unpack_from("<Q",residual_before,0x10)[0]==parameter_array_pointer
    assert struct.unpack_from("<I",residual_before,0x18)[0]==0
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    assert struct.unpack_from("<3Q",pimpl_before,0x30)==(
        fourth_tree_pointer,first_tree_pointer,4)
    tree_before=[bytes(uc.mem_read(p,48)) for p in trees]
    owner_before=[bytes(uc.mem_read(p,80)) for p in owners]
    assert [struct.unpack_from("<2Q",n,32) for n in tree_before]==list(zip(source,owners))
    assert [n[24] for n in tree_before]==[1,1,1,0]
    assert [struct.unpack_from("<QI",n) for n in owner_before]==[
        (source[0],4),(source[1],4),(source[2],2),(source[3],1)]
    aux_owner=struct.unpack_from("<Q",pimpl_before,0x70)[0]
    assert aux_owner==uc.reg_read(UC_ARM64_REG_X25)
    aux_before=bytes(uc.mem_read(aux_owner,56))
    assert struct.unpack_from("<3Q",aux_before,0)==(
        three_owner_vector_pointer,three_owner_vector_pointer+32,
        three_owner_vector_pointer+32)
    assert struct.unpack_from("<3Q",aux_before,0x18)==(
        first_residual_vector_storage_pointer,
        first_residual_vector_storage_pointer+8,
        first_residual_vector_storage_pointer+8)
    original_aux_four_before=bytes(uc.mem_read(three_owner_vector_pointer,32))
    assert original_aux_four_before==result
    residual_vector_before=bytes(uc.mem_read(first_residual_vector_storage_pointer,8))
    cost_before=bytes(uc.mem_read(cost_owner,56))
    loss_before=bytes(uc.mem_read(loss_owner,16))
    point_before=bytes(uc.mem_read(point_source,28))
    original_node_root=struct.unpack_from("<Q",pimpl_before,0x98)[0]
    assert original_node_root==0,(
        "checkpoint474 original empty residual node-map path changed",
        hex(original_node_root))
    assert uc.reg_read(UC_ARM64_REG_X23)==pimpl_pointer+0x98
    assert uc.reg_read(UC_ARM64_REG_X22)==0
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pin=list(cs.disasm(bytes(uc.mem_read(ENTRY,4)),ENTRY))
    assert len(pin)==1 and (pin[0].mnemonic,pin[0].op_str)==CALL_PIN

    pcs=[]
    trace=[]
    source_writes=[]
    import_calls=0
    new_node_pointer=None
    node_initial=None
    stop_reason=None
    next_pc=None
    next_opcode=None
    next_args=None
    caller_return_observed=False
    def on_write(u,access,address,size,value,_):
        # This is observation only, not a replacement or patch.
        if (pimpl_pointer<=address<pimpl_pointer+192 or
            new_node_pointer is not None and
            new_node_pointer<=address<new_node_pointer+48):
            source_writes.append({
                "pc":hex(u.reg_read(UC_ARM64_REG_PC)),
                "address":hex(address),
                "size":size,
                "value":hex(value)
            })
    def on_code(u,pc,size,_):
        nonlocal import_calls,new_node_pointer,node_initial
        nonlocal stop_reason,next_pc,next_opcode,next_args,caller_return_observed
        if len(pcs)>=370 or pc not in ALLOWED:
            u.emu_stop()
            raise AssertionError(("checkpoint474 source Ceres caller left original window",
                                  hex(pc),[hex(x) for x in pcs[-32:]]))
        pcs.append(pc)
        if pc==HOST_ALLOC:
            assert pcs[:2]==[ENTRY,HOST_ALLOC]
            import_calls+=1
            assert import_calls==1
            trace.append([hex(pc),"host-malloc-import",
                          "declared VM allocator substitute"])
            return
        inst=list(cs.disasm(bytes(u.mem_read(pc,4)),pc))
        assert len(inst)==1,("checkpoint474 source decode failed",hex(pc))
        i=inst[0]
        trace.append([hex(pc),i.mnemonic,i.op_str])
        if pc==ENTRY:
            assert pcs==[ENTRY] and (i.mnemonic,i.op_str)==CALL_PIN
            assert u.reg_read(UC_ARM64_REG_X0)==0x30
            return
        if pc==RETURN_FROM_ALLOC:
            assert import_calls==1
            new_node_pointer=u.reg_read(UC_ARM64_REG_X0)
            assert new_node_pointer and new_node_pointer%16==0
            assert new_node_pointer not in (
                pimpl_pointer,aux_owner,parameter_result_buffer,
                three_owner_vector_pointer,parameter_array_pointer,
                first_residual_vector_storage_pointer,residual_owner_pointer,
                *trees,*owners,cost_owner,loss_owner,point_source)
            node_initial=bytes(u.mem_read(new_node_pointer,48))
            return
        assert new_node_pointer is not None
        if i.mnemonic in ("bl","blr","ret","br"):
            stop_reason="next_source_call_or_return_unexecuted"
            next_pc=pc
            next_opcode=(i.mnemonic,i.op_str)
            next_args=[u.reg_read(r) for r in ARG_REGS]
            u.emu_stop()
        elif i.mnemonic=="b" and i.op_str.startswith("#"):
            target=int(i.op_str[1:],16)
            if target not in ALLOWED:
                stop_reason="next_source_external_branch_unexecuted"
                next_pc=pc
                next_opcode=(i.mnemonic,i.op_str)
                next_args=[u.reg_read(r) for r in ARG_REGS]
                u.emu_stop()
    write_hook=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    code_hook=uc.hook_add(UC_HOOK_CODE,on_code)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=385)
    finally:
        uc.hook_del(code_hook)
        uc.hook_del(write_hook)
    assert pcs[:3]==[ENTRY,HOST_ALLOC,RETURN_FROM_ALLOC]
    assert import_calls==1 and new_node_pointer is not None and node_initial is not None
    assert stop_reason in ("next_source_call_or_return_unexecuted",
                           "next_source_external_branch_unexecuted")
    assert next_pc is not None and uc.reg_read(UC_ARM64_REG_PC)==next_pc
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    assert bytes(uc.mem_read(parameter_result_buffer,32))==result
    assert bytes(uc.mem_read(parameter_array_pointer,32))==result
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert bytes(uc.mem_read(residual_owner_pointer,32))==residual_before
    assert bytes(uc.mem_read(first_residual_vector_storage_pointer,8))==residual_vector_before
    assert bytes(uc.mem_read(aux_owner,56))==aux_before
    assert bytes(uc.mem_read(three_owner_vector_pointer,32))==original_aux_four_before
    assert bytes(uc.mem_read(cost_owner,56))==cost_before
    assert bytes(uc.mem_read(loss_owner,16))==loss_before
    assert bytes(uc.mem_read(point_source,28))==point_before
    for ptr,before in zip(trees,tree_before):
        assert bytes(uc.mem_read(ptr,48))==before
    for ptr,before in zip(owners,owner_before):
        assert bytes(uc.mem_read(ptr,80))==before
    pimpl_after=bytes(uc.mem_read(pimpl_pointer,192))
    pimpl_changed=[i for i,(a,b) in enumerate(zip(
        pimpl_before,pimpl_after)) if a!=b]
    # Existing parameter-map portion plus source auxiliary owned vectors
    # cannot be mutated simply by inserting one residual-node. Observe
    # residual-node tree bookkeeping at original PImpl +0x90..+0xbf.
    assert all(0x90<=i<0xc0 for i in pimpl_changed),(
        "checkpoint474 unexpected Ceres Problem PImpl write",pimpl_changed)
    node_after=bytes(uc.mem_read(new_node_pointer,48))
    observed_node_payload_changed=node_after!=node_initial
    final_node_root=struct.unpack_from("<Q",pimpl_after,0x98)[0]
    original_residual_node_root_points_new=final_node_root==new_node_pointer
    # Preserve checkpoint474's historical pre-helper stop by default.
    # Checkpoint475 opt-in resumes the *same* live VM, entering the actual
    # source ARM64 red-black rebalance helper at original 0x134aa8.
    rebalance_475=None
    if os.environ.get("PHOTOSPHERE_FOURTH_CERES475")=="1":
        assert next_pc==0x134aa8
        assert next_opcode==("bl","#0x110170")
        assert original_residual_node_root_points_new
        source475=(Path(__file__).resolve().parents[1]/
                   "checkpoint475/live_residual_ownership_tree_rebalance.py")
        spec475=spec_from_file_location(
            "photosphere_original_cost_ownership_rebalance475",source475)
        assert spec475 and spec475.loader
        module475=module_from_spec(spec475)
        spec475.loader.exec_module(module475)
        protected=[
            (parameter_result_buffer,result),
            (parameter_array_pointer,result),
            (solver_sp+0x2b0,original_four_parameter_pointer_bytes),
            (residual_owner_pointer,residual_before),
            (first_residual_vector_storage_pointer,residual_vector_before),
            (aux_owner,aux_before),
            (three_owner_vector_pointer,original_aux_four_before),
            (cost_owner,cost_before),(loss_owner,loss_before),
            (point_source,point_before),
        ]
        protected.extend(zip(trees,tree_before))
        protected.extend(zip(owners,owner_before))
        rebalance_475=module475.source_original_residual_ownership_rebalance_475(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            new_node_pointer=new_node_pointer,cost_owner=cost_owner,
            loss_owner=loss_owner,protected_snapshots=protected)
        assert rebalance_475["original_source_rebalance_return_reached"]
        assert rebalance_475["original_source_cost_ownership_root_black"]
    return {
        "original_source_475_cost_ownership_rebalance_probe":rebalance_475,
        "checkpoint":474,
        "original_residual_source_48byte_allocation_BL_executed":True,
        "original_residual_source_48byte_host_malloc_substituted":True,
        "original_residual_source_48byte_allocator_returned":True,
        "original_residual_source_48byte_new_node_pointer":hex(new_node_pointer),
        "original_residual_source_48byte_new_node_sha256_before":
            hashlib.sha256(node_initial).hexdigest(),
        "original_residual_source_48byte_new_node_sha256_at_stop":
            hashlib.sha256(node_after).hexdigest(),
        "original_residual_source_node_payload_modified_by_native":
            observed_node_payload_changed,
        "original_residual_source_original_node_root_before":
            hex(original_node_root),
        "original_residual_source_original_node_root_at_stop":
            hex(final_node_root),
        "original_residual_source_root_points_to_new_48byte_node":
            original_residual_node_root_points_new,
        "original_residual_source_pimpl_changed_offsets":pimpl_changed,
        "original_residual_source_pimpl_sha256_before":
            hashlib.sha256(pimpl_before).hexdigest(),
        "original_residual_source_pimpl_sha256_at_stop":
            hashlib.sha256(pimpl_after).hexdigest(),
        "original_residual_source_native_pimpl_and_node_writes":source_writes,
        "original_residual_source_next_dependency_not_executed":True,
        "original_residual_source_next_dependency_reason":stop_reason,
        "original_residual_source_next_dependency_pc":hex(next_pc),
        "original_residual_source_next_dependency_mnemonic":next_opcode[0],
        "original_residual_source_next_dependency_operands":next_opcode[1],
        "original_residual_source_next_dependency_args_x0_x7":
            [hex(x) for x in next_args],
        "original_residual_source_first_vector_append_retained":True,
        "original_residual_source_auxiliary_residual_vector_unchanged":True,
        "original_residual_source_four_parameter_owners_unchanged":True,
        "original_residual_source_four_parameter_tree_nodes_unchanged":True,
        "original_residual_source_four_pointer_arrays_unchanged":True,
        "original_residual_source_first_constructed_owner_unchanged":True,
        "original_residual_source_point_cost_huber_loss_unchanged":True,
        "original_residual_source_native_opcode_trace":trace,
        "original_residual_source_native_pc_trace":[hex(pc) for pc in pcs],
        "original_ceres_all_residuals_registered_unverified":True,
        "original_ceres_optimizer_unexecuted":True,
    }
