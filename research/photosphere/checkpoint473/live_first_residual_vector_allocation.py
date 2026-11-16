"""Checkpoint473: original ARM64 first residual vector's eight-byte allocator.

Continue the verified original Ceres Problem caller from checkpoint472:
0x134994 BL 0x3f19f4 with X0=8. Execute the original source call with the
already explicitly declared VM host malloc override, then original Ceres
caller instructions up to its next unverified BL/BLR/RET/indirect transfer.
Inspect but never synthesize residual vector ownership or append stores.

Original ELF instructions and Ceres-owned structures are never patched.
Imported malloc remains host-substituted rather than Android Bionic parity.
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
 UC_ARM64_REG_X7,UC_ARM64_REG_X19,UC_ARM64_REG_X23,
 UC_ARM64_REG_X24,UC_ARM64_REG_X25,
)

ENTRY=0x134994
ALLOC_IMPORT=0x3f19f4
AFTER_ALLOC=0x134998
CALLER_LIMIT=0x134d00
ALLOWED=set(range(ENTRY,CALLER_LIMIT,4))|{ALLOC_IMPORT}
EXPECTED_PIN=("bl","#0x3f19f4")
ARG_REGS=(UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
          UC_ARM64_REG_X3,UC_ARM64_REG_X4,UC_ARM64_REG_X5,
          UC_ARM64_REG_X6,UC_ARM64_REG_X7)

def source_original_first_residual_vector_allocation_473(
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
    trees=(first_tree_pointer,second_tree_pointer,
           third_tree_pointer,fourth_tree_pointer)
    source_result=struct.pack("<4Q",*owners)
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    assert uc.reg_read(UC_ARM64_REG_X0)==8
    assert uc.reg_read(UC_ARM64_REG_X24)==4
    assert uc.reg_read(UC_ARM64_REG_X25)!=0
    assert bytes(uc.mem_read(parameter_result_buffer,32))==source_result
    assert bytes(uc.mem_read(parameter_array_pointer,32))==source_result
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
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
    assert [struct.unpack_from("<QI",n) for n in owner_before]==[
        (source[0],4),(source[1],4),(source[2],2),(source[3],1)]
    assert [n[24] for n in tree_before]==[1,1,1,0]
    vector_owner=struct.unpack_from("<Q",pimpl_before,0x70)[0]
    assert vector_owner==uc.reg_read(UC_ARM64_REG_X25)
    vector_header_before=bytes(uc.mem_read(vector_owner,56))
    assert struct.unpack_from("<3Q",vector_header_before,0)==(
        three_owner_vector_pointer,three_owner_vector_pointer+32,
        three_owner_vector_pointer+32)
    vector_before=bytes(uc.mem_read(three_owner_vector_pointer,32))
    assert vector_before==source_result
    old_residual_vector=struct.unpack_from("<3Q",vector_header_before,0x18)
    assert old_residual_vector[1]==old_residual_vector[2],(
        "checkpoint472 source vector capacity state not full",
        tuple(hex(v) for v in old_residual_vector))
    assert old_residual_vector[0]<=old_residual_vector[1]
    assert (old_residual_vector[1]-old_residual_vector[0])%8==0
    cost_before=bytes(uc.mem_read(cost_owner,56))
    loss_before=bytes(uc.mem_read(loss_owner,16))
    point_before=bytes(uc.mem_read(point_source,28))
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    pin=list(cs.disasm(bytes(uc.mem_read(ENTRY,4)),ENTRY))
    assert len(pin)==1 and (pin[0].mnemonic,pin[0].op_str)==EXPECTED_PIN
    pcs=[]
    trace=[]
    import_count=0
    malloc_pointer=None
    returned=False
    next_pc=None
    next_opcode=None
    next_args=None
    stop_reason=None
    def observe(u,pc,size,_):
        nonlocal import_count,malloc_pointer,returned
        nonlocal next_pc,next_opcode,next_args,stop_reason
        if len(pcs)>=380 or pc not in ALLOWED:
            u.emu_stop()
            raise AssertionError(("checkpoint473 original Ceres caller escaped verified region",
                                  hex(pc),[hex(x) for x in pcs[-32:]]))
        pcs.append(pc)
        if pc==ALLOC_IMPORT:
            assert pcs[:2]==[ENTRY,ALLOC_IMPORT]
            import_count+=1
            assert import_count==1
            trace.append([hex(pc),"host-malloc-import","declared VM substitute"])
            return
        ins=list(cs.disasm(bytes(u.mem_read(pc,4)),pc))
        assert len(ins)==1,("checkpoint473 source ARM64 decode",hex(pc))
        i=ins[0]
        trace.append([hex(pc),i.mnemonic,i.op_str])
        if pc==ENTRY:
            assert pcs==[ENTRY] and (i.mnemonic,i.op_str)==EXPECTED_PIN
            assert u.reg_read(UC_ARM64_REG_X0)==8
        elif pc==AFTER_ALLOC:
            assert import_count==1
            malloc_pointer=u.reg_read(UC_ARM64_REG_X0)
            assert malloc_pointer and malloc_pointer%16==0
            assert malloc_pointer not in (
                pimpl_pointer,vector_owner,parameter_result_buffer,
                three_owner_vector_pointer,parameter_array_pointer,
                residual_owner_pointer,*owners,*trees,cost_owner,
                loss_owner,point_source)
            returned=True
        if pc==ENTRY:
            return
        if pc==AFTER_ALLOC:
            return
        if i.mnemonic in ("bl","blr","ret","br"):
            assert returned
            next_pc=pc
            next_opcode=(i.mnemonic,i.op_str)
            next_args=[u.reg_read(r) for r in ARG_REGS]
            stop_reason="next_native_dependency_unexecuted"
            u.emu_stop()
        elif i.mnemonic=="b":
            target=i.op_str
            if target.startswith("#"):
                dst=int(target[1:],16)
                if dst not in ALLOWED:
                    next_pc=pc
                    next_opcode=(i.mnemonic,i.op_str)
                    next_args=[u.reg_read(r) for r in ARG_REGS]
                    stop_reason="next_external_branch_unexecuted"
                    u.emu_stop()
    hook=uc.hook_add(UC_HOOK_CODE,observe)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=390)
    finally:
        uc.hook_del(hook)
    assert pcs[:3]==[ENTRY,ALLOC_IMPORT,AFTER_ALLOC]
    assert import_count==1 and returned and malloc_pointer
    assert stop_reason in ("next_native_dependency_unexecuted",
                           "next_external_branch_unexecuted")
    assert next_pc is not None and uc.reg_read(UC_ARM64_REG_PC)==next_pc
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    for p,before in zip(trees,tree_before):
        assert bytes(uc.mem_read(p,48))==before
    for p,before in zip(owners,owner_before):
        assert bytes(uc.mem_read(p,80))==before
    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    header_after=bytes(uc.mem_read(vector_owner,56))
    # Original vector owner has two distinct vectors. The first owns
    # the four parameter pointers, and only +0x18..+0x2f is eligible
    # for residual-vector growth. No code-generated repairs are allowed.
    assert header_after[:0x18]==vector_header_before[:0x18]
    assert header_after[0x30:]==vector_header_before[0x30:]
    changed_header_offsets=[i for i,(a,b) in enumerate(zip(
        vector_header_before,header_after)) if a!=b]
    assert all(0x18<=i<0x30 for i in changed_header_offsets)
    assert bytes(uc.mem_read(three_owner_vector_pointer,32))==vector_before
    assert bytes(uc.mem_read(parameter_result_buffer,32))==source_result
    assert bytes(uc.mem_read(parameter_array_pointer,32))==source_result
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert bytes(uc.mem_read(residual_owner_pointer,32))==residual_before
    assert bytes(uc.mem_read(cost_owner,56))==cost_before
    assert bytes(uc.mem_read(loss_owner,16))==loss_before
    assert bytes(uc.mem_read(point_source,28))==point_before
    updated_residual_vector=struct.unpack_from("<3Q",header_after,0x18)
    observed_first_append=(
        updated_residual_vector[0]==malloc_pointer
        and updated_residual_vector[1]==malloc_pointer+8
        and updated_residual_vector[2]>=malloc_pointer+8
        and struct.unpack("<Q",bytes(uc.mem_read(malloc_pointer,8)))[0]
            ==residual_owner_pointer)
    new_storage_bytes=bytes(uc.mem_read(malloc_pointer,8))
    # Preserve the verified checkpoint473 first vector append before
    # optionally executing its next original 48-byte native allocator.
    residual_node_474=None
    if os.environ.get("PHOTOSPHERE_FOURTH_CERES474")=="1":
        assert stop_reason=="next_native_dependency_unexecuted"
        assert next_pc==0x134a5c and next_opcode==("bl","#0x3f19f4")
        assert next_args[0]==0x30
        assert observed_first_append
        source474=(Path(__file__).resolve().parents[1]/
                   "checkpoint474/live_residual_node_48byte_allocation.py")
        spec474=spec_from_file_location("photosphere_residual_node_allocator474",source474)
        assert spec474 and spec474.loader
        module474=module_from_spec(spec474)
        spec474.loader.exec_module(module474)
        residual_node_474=module474.source_original_residual_node_allocator_474(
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
            parameter_array_pointer=parameter_array_pointer,
            first_residual_vector_storage_pointer=malloc_pointer)
        assert residual_node_474["original_residual_source_48byte_allocation_BL_executed"]
        assert residual_node_474["original_residual_source_48byte_allocator_returned"]
    return {
        "checkpoint":473,
        "original_source_474_residual_node_allocation_probe":residual_node_474,
        "original_residual_source_8byte_allocation_BL_executed":True,
        "original_residual_source_malloc_host_substituted":True,
        "original_residual_source_8byte_allocator_returned":True,
        "original_residual_source_8byte_storage_pointer":hex(malloc_pointer),
        "original_residual_source_8byte_storage_payload_sha256":
            hashlib.sha256(new_storage_bytes).hexdigest(),
        "original_residual_source_next_dependency_not_executed":True,
        "original_residual_source_next_dependency_stop_reason":stop_reason,
        "original_residual_source_next_dependency_pc":hex(next_pc),
        "original_residual_source_next_dependency_mnemonic":next_opcode[0],
        "original_residual_source_next_dependency_operands":next_opcode[1],
        "original_residual_source_next_dependency_args_x0_x7":
            [hex(x) for x in next_args],
        "original_residual_source_vector_header_before":
            [hex(v) for v in old_residual_vector],
        "original_residual_source_vector_header_after":
            [hex(v) for v in updated_residual_vector],
        "original_residual_source_vector_header_changed_offsets":
            changed_header_offsets,
        "original_residual_source_first_owner_append_observed":
            observed_first_append,
        "original_residual_source_pimpl_four_registered_parameter_owners_unchanged":True,
        "original_residual_source_four_parameter_vector_unchanged":True,
        "original_residual_source_cost_loss_point_inputs_unchanged":True,
        "original_residual_source_constructor_owner_and_copy_unchanged":True,
        "original_residual_source_native_pc_trace":[hex(v) for v in pcs],
        "original_residual_source_native_opcode_trace":trace,
        "original_ceres_all_residuals_registered_unverified":True,
        "original_ceres_optimizer_unexecuted":True,
    }
