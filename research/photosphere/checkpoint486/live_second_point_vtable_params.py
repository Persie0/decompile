"""Checkpoint486: source-produced stack vtable and second point owner parameter sizes.

Continue the SAME original GCam ARM64 Ceres VM after native checkpoint485:
  0x128e90..0x128eb4 original second cost-owner vtable/dimension/size wiring,
  0x128ea4 BL 0x3f19f4 uses the already declared host malloc substitute.
Stop BEFORE the conditional backward edge at 0x128eb8. No second
AddResidualBlock and no synthetic object/stack writes.

Verify the source stack inputs against original ELF GOT 0x412180 + 0x10,
rodata 0x620f0, and the previous original stack-producer opcodes
0x128af4/0x128b00 before any wiring execution.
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
    UC_ARM64_REG_X26,UC_ARM64_REG_X27,UC_ARM64_REG_X28,
    UC_ARM64_REG_X29,UC_ARM64_REG_X30,
)

BEGIN=0x128e90
MALLOC_BL=0x128ea4
HOST_MALLOC=0x3f19f4
AFTER_MALLOC=0x128ea8
STOP=0x128eb8
GOT_B=0x412180
PARAM_RODATA=0x620f0
PARAM_SIZES=(4,4,2,1)
TEMPLATE=struct.pack("<4I",*PARAM_SIZES)
SOURCE_PCS=[
    0x128e90,0x128e94,0x128e98,0x128e9c,0x128ea0,
    0x128ea4,HOST_MALLOC,0x128ea8,0x128eac,0x128eb0,
    0x128eb4,STOP]
ALLOWED=set(SOURCE_PCS)


def source_original_second_point_vtable_params_486(
        vm,solver_sp,*,pimpl_pointer,first_node_pointer,loss_node_pointer,
        cost_owner,loss_owner,second_owner_pointer,
        second_huber_pointer,second_cost_data_pointer,
        original_row_pointer,protected_snapshots):
    uc=vm.uc
    assert uc.reg_read(UC_ARM64_REG_PC)==BEGIN
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp
    assert uc.reg_read(UC_ARM64_REG_X28)==second_owner_pointer
    assert uc.reg_read(UC_ARM64_REG_X26)==second_huber_pointer
    assert uc.reg_read(UC_ARM64_REG_X27)==second_cost_data_pointer
    stack_ptr_vtable=struct.unpack("<Q",bytes(uc.mem_read(solver_sp+0x40,8)))[0]
    source_got_ptr=struct.unpack("<Q",bytes(uc.mem_read(GOT_B,8)))[0]
    vtable_from_got=source_got_ptr+0x10
    stack_template=bytes(uc.mem_read(solver_sp+0x50,16))
    source_rodata=bytes(uc.mem_read(PARAM_RODATA,16))
    stack_40_before=bytes(uc.mem_read(solver_sp+0x40,0x20))
    assert source_got_ptr!=0 and source_got_ptr%8==0,(
        "checkpoint486 original ELF GOT owner source is invalid",
        hex(source_got_ptr))
    assert stack_ptr_vtable==vtable_from_got==0x3fe0b8,(
        "checkpoint486 source stack vtable does not match ELF GOT+0x10",
        hex(stack_ptr_vtable),hex(vtable_from_got))
    assert stack_template==source_rodata==TEMPLATE,(
        "checkpoint486 source parameter-size template mismatch",
        stack_template.hex(),source_rodata.hex())
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    def decode(pc):
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1,("checkpoint486 undecodable original opcode",hex(pc))
        return ins[0]
    for pc,mnem,ops in [
        (0x128af4,"str","q0, [sp, #0x50]"),
        (0x128afc,"add","x8, x10, #0x10"),
        (0x128b00,"str","x8, [sp, #0x40]"),
        (BEGIN,"ldr","x8, [sp, #0x40]"),
        (0x128e94,"mov","w0, #0x10"),
        (0x128e98,"str","x8, [x28]"),
        (0x128e9c,"mov","w8, #2"),
        (0x128ea0,"str","w8, [x28, #0x20]"),
        (MALLOC_BL,"bl","#0x3f19f4"),
        (0x128ea8,"mov","x29, x0"),
        (0x128eac,"ldr","x0, [x28, #8]"),
        (0x128eb0,"ldr","q0, [sp, #0x50]"),
        (0x128eb4,"str","q0, [x29]"),
        (STOP,"cbz","x0, #0x128db4"),
    ]:
        inst=decode(pc)
        assert (inst.mnemonic,inst.op_str)==(mnem,ops),(
            "checkpoint486 source opcode mismatch",hex(pc),
            (inst.mnemonic,inst.op_str),(mnem,ops))
    second_owner_before=bytes(uc.mem_read(second_owner_pointer,56))
    assert second_owner_before[:36]==(
        struct.pack("<Q",0x3fe1e0)+bytes(28)),(
        "checkpoint486 second owner was not bare source-native constructor")
    huber_before=bytes(uc.mem_read(second_huber_pointer,24))
    cost_data_before=bytes(uc.mem_read(second_cost_data_pointer,40))
    point_before=bytes(uc.mem_read(original_row_pointer,28))
    assert huber_before==struct.pack("<Qdd",0x3fe228,35.,1225.)
    assert cost_data_before[:36]==(
        struct.pack("<4d",*struct.unpack_from("<4f",point_before))
        +point_before[24:28])
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    cost_node_before=bytes(uc.mem_read(first_node_pointer,48))
    loss_node_before=bytes(uc.mem_read(loss_node_pointer,48))
    assert struct.unpack_from("<3Q",pimpl_before,0x90)==(
        first_node_pointer,first_node_pointer,1)
    assert struct.unpack_from("<3Q",pimpl_before,0xa8)==(
        loss_node_pointer,loss_node_pointer,1)
    assert struct.unpack_from("<QI",cost_node_before,0x20)==(cost_owner,1)
    assert struct.unpack_from("<QI",loss_node_before,0x20)==(loss_owner,1)
    assert cost_node_before[0x18]==loss_node_before[0x18]==1
    for ptr,expected in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(expected)))==expected,(
            "checkpoint486 protected predecessor changed before wiring",
            hex(ptr))

    visited=[]
    native_opcodes=[]
    native_writes=[]
    protected_writes=[]
    requested=[]
    imported_result=[]
    params_ptr=None
    params_before=None
    stop_reached=False
    watch=[(solver_sp+0x40,0x20,"original_stack_vtable_and_sizes"),
           (pimpl_pointer,192,"ceres_problem_pimpl"),
           (first_node_pointer,48,"first_cost_owner_tree"),
           (loss_node_pointer,48,"first_huber_owner_tree"),
           (second_huber_pointer,24,"second_huber_loss"),
           (second_cost_data_pointer,40,"second_cost_data"),
           (original_row_pointer,28,"source_second_matcher_record")]
    watch += [(ptr,len(data),f"earlier_ceres_predecessor_{i}")
              for i,(ptr,data) in enumerate(protected_snapshots)]
    def on_write(u,access,address,size,value,_):
        obj={"pc":hex(u.reg_read(UC_ARM64_REG_PC)),
             "address":hex(address),"size":size,"value":hex(value)}
        native_writes.append(obj)
        assert len(native_writes)<=20,(
            "checkpoint486 unbounded original native writes",len(native_writes))
        overlap=[label for ptr,n,label in watch
                 if address<ptr+n and address+size>ptr]
        if overlap:
            protected_writes.append({**obj,"protected_regions":overlap})
    def on_code(u,pc,size,_):
        nonlocal params_ptr,params_before,stop_reached
        if pc not in ALLOWED or len(visited)>=20:
            u.emu_stop()
            raise AssertionError((
                "checkpoint486 original Ceres owner wiring left native window",
                hex(pc),[hex(v) for v in visited[-14:]]))
        visited.append(pc)
        if pc==STOP:
            assert visited==SOURCE_PCS,(
                "checkpoint486 unexpected original native branch path",
                [hex(v) for v in visited])
            stop_reached=True
            u.emu_stop()
            return
        if pc==HOST_MALLOC:
            assert visited[:7]==SOURCE_PCS[:7]
            imported_result.append(hex(u.reg_read(UC_ARM64_REG_X0)))
            native_opcodes.append([hex(pc),"inherited-host-malloc",
                                   "source BL, original Bionic body not executed"])
            return
        ins=decode(pc)
        native_opcodes.append([hex(pc),ins.mnemonic,ins.op_str])
        if pc==MALLOC_BL:
            req=u.reg_read(UC_ARM64_REG_X0)
            assert req==16,("checkpoint486 original parameter sizes allocation",req)
            requested.append(req)
        elif pc==AFTER_MALLOC:
            params_ptr=u.reg_read(UC_ARM64_REG_X0)
            assert params_ptr and params_ptr%16==0
            assert params_ptr not in (
                second_owner_pointer,second_huber_pointer,
                second_cost_data_pointer,first_node_pointer,
                loss_node_pointer,pimpl_pointer)
            params_before=bytes(u.mem_read(params_ptr,16))
        elif pc==0x128eac:
            assert u.reg_read(UC_ARM64_REG_X29)==params_ptr
        elif pc==0x128eb4:
            assert u.reg_read(UC_ARM64_REG_X29)==params_ptr
    wh=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    ch=uc.hook_add(UC_HOOK_CODE,on_code)
    try:
        uc.emu_start(BEGIN,vm.ns["RET"],timeout=5_000_000,count=22)
    finally:
        uc.hook_del(ch)
        uc.hook_del(wh)

    assert stop_reached and visited==SOURCE_PCS
    assert requested==[16] and len(imported_result)==1
    assert params_ptr and params_before is not None
    assert uc.reg_read(UC_ARM64_REG_PC)==STOP
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp
    assert uc.reg_read(UC_ARM64_REG_X28)==second_owner_pointer
    assert uc.reg_read(UC_ARM64_REG_X29)==params_ptr
    assert uc.reg_read(UC_ARM64_REG_X0)==0,(
        "checkpoint486 native CBZ source x0 must remain null")
    after=bytes(uc.mem_read(second_owner_pointer,56))
    assert struct.unpack_from("<Q",after)[0]==stack_ptr_vtable
    assert struct.unpack_from("<I",after,0x20)[0]==2
    assert after[8:32]==second_owner_before[8:32]
    assert after[36:]==second_owner_before[36:]
    assert bytes(uc.mem_read(params_ptr,16))==TEMPLATE
    assert bytes(uc.mem_read(solver_sp+0x40,0x20))==stack_40_before
    assert bytes(uc.mem_read(second_huber_pointer,24))==huber_before
    assert bytes(uc.mem_read(second_cost_data_pointer,40))==cost_data_before
    assert bytes(uc.mem_read(original_row_pointer,28))==point_before
    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    assert bytes(uc.mem_read(first_node_pointer,48))==cost_node_before
    assert bytes(uc.mem_read(loss_node_pointer,48))==loss_node_before
    for ptr,expected in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(expected)))==expected,(
            "checkpoint486 original cost wiring mutated Ceres predecessor",
            hex(ptr))
    assert not protected_writes,(
        "checkpoint486 source cost wiring changed protected Ceres memory",
        protected_writes)
    owner_writes=[w for w in native_writes
                  if second_owner_pointer<=int(w["address"],16)<second_owner_pointer+56]
    parameter_writes=[w for w in native_writes
                      if params_ptr<=int(w["address"],16)<params_ptr+16]
    assert len(owner_writes)==2 and len(parameter_writes)==2,(
        "checkpoint486 expected exact original vtable/dimension/size writes",
        owner_writes,parameter_writes)
    assert {w["pc"] for w in owner_writes}=={"0x128e98","0x128ea0"}
    assert {w["pc"] for w in parameter_writes}=={"0x128eb4"}
    second_wrapper_487=None
    if os.environ.get("PHOTOSPHERE_FOURTH_CERES487")=="1":
        assert uc.reg_read(UC_ARM64_REG_PC)==STOP
        assert uc.reg_read(UC_ARM64_REG_X0)==0
        assert params_ptr
        source487=(Path(__file__).resolve().parents[1]/
                   "checkpoint487/live_second_residual_wrapper_branch.py")
        spec487=spec_from_file_location(
            "photosphere_original_second_residual_wrapper487",source487)
        assert spec487 and spec487.loader
        module487=module_from_spec(spec487)
        spec487.loader.exec_module(module487)
        second_wrapper_487=module487.source_original_second_residual_wrapper_branch_487(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            first_node_pointer=first_node_pointer,
            loss_node_pointer=loss_node_pointer,
            cost_owner=cost_owner,loss_owner=loss_owner,
            second_owner_pointer=second_owner_pointer,
            second_param_sizes_pointer=params_ptr,
            second_huber_pointer=second_huber_pointer,
            second_cost_data_pointer=second_cost_data_pointer,
            original_row_pointer=original_row_pointer,
            protected_snapshots=protected_snapshots)
        assert second_wrapper_487["source_original_branch_native_executed"]
        assert second_wrapper_487["source_original_second_registration_call_not_executed"]
        assert second_wrapper_487["source_original_predecessor_bytes_retained"]
    return {
        "original_source_487_second_residual_wrapper_probe":second_wrapper_487,
        "checkpoint":486,
        "original_source_wiring_entry":hex(BEGIN),
        "original_source_wiring_parent_stop":hex(STOP),
        "original_source_wiring_parent_branch_unexecuted":True,
        "original_source_stack_vtable_source_pc":"0x128b00",
        "original_source_stack_param_sizes_source_pc":"0x128af4",
        "original_source_stack_vtable_got_address":hex(GOT_B),
        "original_source_stack_vtable_got_pointer":hex(source_got_ptr),
        "original_source_stack_vtable_from_got":hex(vtable_from_got),
        "original_source_stack_vtable_actual":hex(stack_ptr_vtable),
        "original_source_stack_vtable_got_matches_native_stack":True,
        "original_source_stack_param_sizes_rodata_pc":hex(PARAM_RODATA),
        "original_source_stack_param_sizes_raw":stack_template.hex(),
        "original_source_stack_param_sizes_values":list(PARAM_SIZES),
        "original_source_stack_param_sizes_matches_original_rodata":True,
        "original_source_elf_producer_opcodes_verified":True,
        "original_source_second_owner_pointer":hex(second_owner_pointer),
        "original_source_second_owner_native_vtable":hex(
            struct.unpack_from("<Q",after)[0]),
        "original_source_second_owner_native_residual_dimension":2,
        "original_source_second_owner_native_first36_bytes":after[:36].hex(),
        "original_source_second_owner_parameters_pointer":hex(params_ptr),
        "original_source_second_owner_parameter_sizes_16bytes":
            bytes(uc.mem_read(params_ptr,16)).hex(),
        "original_source_second_owner_native_malloc_request_sizes":requested,
        "original_source_second_owner_native_malloc_host_return":imported_result,
        "original_source_second_owner_native_wiring_executed":True,
        "original_source_wiring_pc_trace":[hex(pc) for pc in visited],
        "original_source_wiring_opcode_trace":native_opcodes,
        "original_source_wiring_native_writes":native_writes,
        "original_source_wiring_native_owner_writes":owner_writes,
        "original_source_wiring_native_param_size_writes":parameter_writes,
        "original_source_wiring_protected_region_writes":protected_writes,
        "original_source_second_owner_cost_data_preserved":True,
        "original_source_second_owner_huber_preserved":True,
        "original_source_first_cost_tree_retained":True,
        "original_source_first_loss_tree_retained":True,
        "original_source_four_parameters_first_residual_retained":True,
        "original_source_bionic_malloc_free_unexecuted":True,
        "original_source_second_residual_not_yet_registered":True,
        "original_source_ceres_solver_unexecuted":True,
        "original_source_output_pixel_parity_unverified":True,
    }
