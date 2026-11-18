"""Checkpoint483: source-native second HuberLoss(35) factory on the live Ceres path.

Checkpoint482 reached the original parent BL 0x128e40 -> 0x129e80 with
W0=1 naturally loaded from source options and the first Ceres residual
already registered. Execute that original BL and loss factory in the SAME
Unicorn VM, including only the inherited declared host malloc substitute.
Stop before the original parent 0x128e44 instruction.

Checkpoint445 independently executed the same method with an explicit ABI
join; checkpoint446 removed direct W0 replacement on a bounded path.
This checkpoint adds native factory return *after* the first registered
Ceres residual without synthesizing W0, the factory result, or writes.
"""
import hashlib
import struct
import os
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC,UC_ARM64_REG_SP,UC_ARM64_REG_X0,
    UC_ARM64_REG_W0,UC_ARM64_REG_X19,UC_ARM64_REG_X21,
    UC_ARM64_REG_X25,UC_ARM64_REG_X30,
)

CALLSITE=0x128e40
ENTRY=0x129e80
RETURN=0x128e44
MALLOC=0x3f19f4
HELPER_LIMIT=0x12a300
ALLOWED={CALLSITE,RETURN,MALLOC}|set(range(ENTRY,HELPER_LIMIT,4))
HUBER_VPTR=0x3fe228
DELTA_BITS=struct.unpack("<Q",struct.pack("<d",35.0))[0]
DELTA_SQUARED_BITS=struct.unpack("<Q",struct.pack("<d",1225.0))[0]


def source_original_post_first_residual_huber_factory_483(
        vm,solver_sp,*,pimpl_pointer,first_node_pointer,
        loss_node_pointer,cost_owner,loss_owner,protected_snapshots):
    uc=vm.uc
    assert uc.reg_read(UC_ARM64_REG_PC)==CALLSITE
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp
    assert uc.reg_read(UC_ARM64_REG_W0)==1,(
        "checkpoint483 live source options selector was not 1",
        uc.reg_read(UC_ARM64_REG_W0))
    assert uc.reg_read(UC_ARM64_REG_X0)==1
    entry_x21=uc.reg_read(UC_ARM64_REG_X21)
    entry_x25=uc.reg_read(UC_ARM64_REG_X25)
    original_opts=struct.unpack("<Q",bytes(uc.mem_read(solver_sp+0x4e8,8)))[0]
    assert original_opts!=0
    original_selector=struct.unpack("<I",bytes(uc.mem_read(original_opts+0x20,4)))[0]
    assert original_selector==1,(
        "checkpoint483 W0 not sourced from the saved options selector",
        original_selector)
    assert uc.reg_read(UC_ARM64_REG_X21)==entry_x21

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
    for ptr,data in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(data)))==data,(
            "checkpoint483 protected predecessor already modified",
            hex(ptr))
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    def decode(pc):
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1,("checkpoint483 original ARM64 decode",hex(pc))
        return ins[0]
    assert (decode(CALLSITE).mnemonic,decode(CALLSITE).op_str)==(
        "bl","#0x129e80")
    visited=[]
    opcodes=[]
    source_writes=[]
    protected_writes=[]
    entry_visits=0
    malloc_visits=0
    seen_return=False
    native_malloc_requests=[]
    malloc_hook_visible_x0=[]
    def on_write(u,access,address,size,value,_):
        x={"pc":hex(u.reg_read(UC_ARM64_REG_PC)),
           "address":hex(address),"size":size,"value":hex(value)}
        source_writes.append(x)
        assert len(source_writes)<=256,(
            "checkpoint483 unexpectedly many original source writes")
        locations=[(pimpl_pointer,192,"pimpl"),
                   (first_node_pointer,48,"cost_owner_node"),
                   (loss_node_pointer,48,"huber_owner_node")]
        locations.extend((ptr,len(data),f"predecessor_{idx}")
                         for idx,(ptr,data) in enumerate(protected_snapshots))
        changed=[name for ptr,n,name in locations
                 if address<ptr+n and address+size>ptr]
        if changed:
            protected_writes.append({**x,"regions":changed})
    def on_code(u,pc,size,_):
        nonlocal entry_visits,malloc_visits,seen_return
        if pc not in ALLOWED or len(visited)>=450:
            u.emu_stop()
            raise AssertionError((
                "checkpoint483 native factory escaped bounded ARM64 interval",
                hex(pc),[hex(x) for x in visited[-28:]]))
        visited.append(pc)
        if pc==RETURN:
            assert entry_visits==1 and malloc_visits>=1
            seen_return=True
            u.emu_stop()
            return
        if pc==MALLOC:
            malloc_visits+=1
            assert malloc_visits<=3,(
                "checkpoint483 unexpected number of host malloc imports",
                malloc_visits)
            # The preinstalled VM malloc code hook runs before this observer:
            # X0 already contains the resulting pointer at this point.
            # The actual request size must be read at the original BL.
            malloc_hook_visible_x0.append(hex(u.reg_read(UC_ARM64_REG_X0)))
            opcodes.append([hex(pc),"host-malloc-import",
                            "existing VM allocation substitute, not Bionic"])
            return
        i=decode(pc)
        opcodes.append([hex(pc),i.mnemonic,i.op_str])
        if pc==CALLSITE:
            assert visited==[CALLSITE]
            assert (i.mnemonic,i.op_str)==("bl","#0x129e80")
            assert u.reg_read(UC_ARM64_REG_X0)==1
        if pc==0x129ed8:
            assert (i.mnemonic,i.op_str)==("bl","#0x3f19f4")
            requested=u.reg_read(UC_ARM64_REG_X0)
            assert requested==24,("source Huber allocation must be 24 bytes",requested)
            native_malloc_requests.append(requested)
        if pc==ENTRY:
            entry_visits+=1
            assert entry_visits==1
            assert visited[:2]==[CALLSITE,ENTRY]
            assert u.reg_read(UC_ARM64_REG_X30)==RETURN
            assert u.reg_read(UC_ARM64_REG_W0)==1
    wh=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    ch=uc.hook_add(UC_HOOK_CODE,on_code)
    try:
        uc.emu_start(CALLSITE,vm.ns["RET"],timeout=5_000_000,count=470)
    finally:
        uc.hook_del(ch)
        uc.hook_del(wh)
    assert seen_return and visited[:2]==[CALLSITE,ENTRY]
    assert visited[-1]==RETURN
    assert uc.reg_read(UC_ARM64_REG_PC)==RETURN
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp
    assert malloc_visits==1 and native_malloc_requests==[24]
    result_pointer=uc.reg_read(UC_ARM64_REG_X0)
    assert result_pointer and result_pointer%8==0
    assert result_pointer not in (pimpl_pointer,first_node_pointer,
                                  loss_node_pointer,cost_owner,loss_owner)
    obj=bytes(uc.mem_read(result_pointer,24))
    vtable,delta_bits,delta_squared_bits=struct.unpack("<3Q",obj)
    assert vtable==HUBER_VPTR,(
        "checkpoint483 source factory did not create HuberLoss",hex(vtable))
    assert delta_bits==DELTA_BITS,(
        "checkpoint483 source factory delta not 35.0",hex(delta_bits))
    assert delta_squared_bits==DELTA_SQUARED_BITS,(
        "checkpoint483 source factory delta-squared not 1225.0",
        hex(delta_squared_bits))
    assert uc.reg_read(UC_ARM64_REG_X21)==entry_x21
    assert uc.reg_read(UC_ARM64_REG_X25)==entry_x25
    assert struct.unpack("<I",bytes(uc.mem_read(original_opts+0x20,4)))[0]==1
    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    assert bytes(uc.mem_read(first_node_pointer,48))==cost_node_before
    assert bytes(uc.mem_read(loss_node_pointer,48))==loss_node_before
    for ptr,data in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(data)))==data,(
            "checkpoint483 real Huber factory changed protected predecessor",
            hex(ptr))
    assert not protected_writes,(
        "checkpoint483 Huber factory unexpectedly wrote protected state",
        protected_writes)
    cost_data_484=None
    if os.environ.get("PHOTOSPHERE_FOURTH_CERES484")=="1":
        assert uc.reg_read(UC_ARM64_REG_PC)==0x128e44
        assert struct.unpack("<3Q",obj)==(
            HUBER_VPTR,DELTA_BITS,DELTA_SQUARED_BITS)
        source484=(Path(__file__).resolve().parents[1]/
                   "checkpoint484/live_second_point_cost_data.py")
        spec484=spec_from_file_location(
            "photosphere_original_second_point_cost_data484",source484)
        assert spec484 and spec484.loader
        module484=module_from_spec(spec484)
        spec484.loader.exec_module(module484)
        cost_data_484=module484.source_original_second_point_cost_data_484(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            first_node_pointer=first_node_pointer,
            loss_node_pointer=loss_node_pointer,
            cost_owner=cost_owner,loss_owner=loss_owner,
            new_huber_pointer=result_pointer,
            protected_snapshots=protected_snapshots)
        assert cost_data_484["original_source_point_cost_native_payload_matches_f32_to_f64"]
        assert cost_data_484["original_source_point_cost_four_parameters_first_residual_retained"]
    return {
        "original_source_484_second_point_cost_data_probe":cost_data_484,
        "checkpoint":483,
        "original_source_factory_callsite":hex(CALLSITE),
        "original_source_factory_entry":hex(ENTRY),
        "original_source_factory_return_pc":hex(RETURN),
        "original_source_factory_native_bl_executed":True,
        "original_source_factory_native_body_executed":True,
        "original_source_factory_return_reached":True,
        "original_source_factory_return_instruction_unexecuted":True,
        "original_source_factory_entry_w0":1,
        "original_source_factory_original_saved_options_ptr":hex(original_opts),
        "original_source_factory_original_saved_options_selector":original_selector,
        "original_source_factory_w0_not_replaced_or_patched":True,
        "original_source_factory_native_return_pointer":hex(result_pointer),
        "original_source_factory_native_huber_vptr":hex(vtable),
        "original_source_factory_native_delta35_bits":hex(delta_bits),
        "original_source_factory_native_delta_squared1225_bits":hex(delta_squared_bits),
        "original_source_factory_native_huber_allocation_24_bytes_verified":True,
        "original_source_factory_native_huber_object_bytes":obj.hex(),
        "original_source_factory_huber_loss35_verified":True,
        "original_source_factory_host_malloc_entry":hex(MALLOC),
        "original_source_factory_host_malloc_substituted":True,
        "original_source_factory_host_malloc_visits":malloc_visits,
        "original_source_factory_native_malloc_requested_sizes":native_malloc_requests,
        "original_source_factory_host_malloc_hook_x0_after_substitution":
            malloc_hook_visible_x0,
        "original_source_factory_native_pc_trace":[hex(pc) for pc in visited],
        "original_source_factory_native_opcode_trace":opcodes,
        "original_source_factory_native_writes":source_writes,
        "original_source_factory_protected_region_writes":protected_writes,
        "original_source_factory_cost_ownership_tree_unchanged":True,
        "original_source_factory_loss_ownership_tree_unchanged":True,
        "original_source_factory_registered_parameter_and_residual_unchanged":True,
        "original_source_factory_original_bionic_malloc_unexecuted":True,
        "original_source_factory_original_bionic_free_unexecuted":True,
        "original_source_factory_second_residual_not_registered":True,
        "original_source_factory_optimizer_unexecuted":True,
        "original_source_factory_all_residuals_registered_unverified":True,
        "original_source_factory_output_pixel_parity_unverified":True,
    }
