"""Checkpoint484: original second-row point cost payload after native HuberLoss.

Checkpoint483 naturally reached source 0x128e44 with HuberLoss(35) on the
same live ARM64 VM after the first registered Ceres residual. Continue the
original ARM64 parent from that PC to the 0x128e80 cost-owner allocation
frontier. Execute the source BL requesting 40 bytes using the preexisting
declared host malloc substitute, and prove the actual source ARM64 writes
produce four widened f64 coordinates and the source f32 scale of the
*second* genuine 28-byte matcher point record. No synthetic Ceres writes.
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
    UC_ARM64_REG_X25,UC_ARM64_REG_X30,
)

BEGIN=0x128e44
STOP=0x128e80
SOURCE_MALLOC_PC=0x128e4c
HOST_MALLOC=0x3f19f4
RETURN_FROM_MALLOC=0x128e50
ALLOWED=set(range(BEGIN,STOP+4,4))|{HOST_MALLOC}
HUBER_VPTR=0x3fe228
HUBER_DATA=struct.pack("<Qdd",HUBER_VPTR,35.0,1225.0)


def source_original_second_point_cost_data_484(
        vm,solver_sp,*,pimpl_pointer,first_node_pointer,
        loss_node_pointer,cost_owner,loss_owner,
        new_huber_pointer,protected_snapshots):
    uc=vm.uc
    assert uc.reg_read(UC_ARM64_REG_PC)==BEGIN
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp
    assert uc.reg_read(UC_ARM64_REG_X0)==new_huber_pointer
    assert bytes(uc.mem_read(new_huber_pointer,24))==HUBER_DATA
    assert (uc.reg_read(UC_ARM64_REG_X25)%28)==0
    x28=uc.reg_read(UC_ARM64_REG_X28)
    x25=uc.reg_read(UC_ARM64_REG_X25)
    point_ptr=x28+x25
    assert point_ptr and point_ptr%4==0 and point_ptr!=x28,(
        "checkpoint484 must sample source next point after first native row",
        hex(x28),hex(x25))
    source_row=bytes(uc.mem_read(point_ptr,28))
    original_floats=struct.unpack_from("<4f",source_row)
    expected36=struct.pack("<4d",*original_floats)+source_row[24:28]
    # Original first-row object is tracked separately by checkpoint474.
    # The native observation itself, not an oracle, owns the future cost data.
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    first_before=bytes(uc.mem_read(first_node_pointer,48))
    loss_before=bytes(uc.mem_read(loss_node_pointer,48))
    assert struct.unpack_from("<3Q",pimpl_before,0x90)==(
        first_node_pointer,first_node_pointer,1)
    assert struct.unpack_from("<3Q",pimpl_before,0xa8)==(
        loss_node_pointer,loss_node_pointer,1)
    assert struct.unpack_from("<QI",first_before,0x20)==(cost_owner,1)
    assert struct.unpack_from("<QI",loss_before,0x20)==(loss_owner,1)
    assert first_before[24]==loss_before[24]==1
    for ptr,expected in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(expected)))==expected,(
            "checkpoint484 protected original Ceres predecessor mutated at entry",
            hex(ptr))

    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    def decode(pc):
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1,("checkpoint484 undecodable original opcode",hex(pc))
        return ins[0]
    source_opcodes={pc:(decode(pc).mnemonic,decode(pc).op_str)
                    for pc in range(BEGIN,STOP+4,4)}
    assert source_opcodes[BEGIN]==("mov","x26, x0")
    assert source_opcodes[0x128e48]==("mov","w0, #0x28")
    assert source_opcodes[SOURCE_MALLOC_PC]==("bl","#0x3f19f4")
    assert source_opcodes[STOP]==("mov","w0, #0x38")
    opcodes=[]
    visited=[]
    writes=[]
    protected_writes=[]
    malloc_visits=0
    native_requested_sizes=[]
    host_visible_ptrs=[]
    allocated=None
    before_payload=None
    reached_stop=False
    watch=[(pimpl_pointer,192,"ceres_pimpl"),
           (first_node_pointer,48,"first_cost_tree_node"),
           (loss_node_pointer,48,"first_huber_tree_node"),
           (new_huber_pointer,24,"second_huber_loss"),
           (point_ptr,28,"second_matcher_point_row")]
    watch.extend((ptr,len(data),f"earlier_predecessor_{index}")
                 for index,(ptr,data) in enumerate(protected_snapshots))

    def on_write(u,access,address,size,value,_):
        row={"pc":hex(u.reg_read(UC_ARM64_REG_PC)),
             "address":hex(address),"size":size,"value":hex(value)}
        writes.append(row)
        assert len(writes)<=32,(
            "checkpoint484 native cost payload writes unexpectedly unbounded",
            len(writes))
        overlap=[name for ptr,n,name in watch
                 if address<ptr+n and address+size>ptr]
        if overlap:
            protected_writes.append({**row,"regions":overlap})
    def on_code(u,pc,size,_):
        nonlocal malloc_visits,allocated,before_payload,reached_stop
        if pc not in ALLOWED or len(visited)>=40:
            u.emu_stop()
            raise AssertionError((
                "checkpoint484 unexpected source branch or native call",
                hex(pc),[hex(v) for v in visited[-16:]]))
        visited.append(pc)
        if pc==STOP:
            reached_stop=True
            u.emu_stop()
            return
        if pc==HOST_MALLOC:
            malloc_visits+=1
            assert malloc_visits==1
            assert visited[:4]==[
                BEGIN,0x128e48,SOURCE_MALLOC_PC,HOST_MALLOC]
            returned=u.reg_read(UC_ARM64_REG_X0)
            host_visible_ptrs.append(hex(returned))
            opcodes.append([hex(pc),"declared-host-malloc",
                            "source BL executed; Bionic body not executed"])
            return
        ins=decode(pc)
        opcodes.append([hex(pc),ins.mnemonic,ins.op_str])
        if pc==SOURCE_MALLOC_PC:
            size_before_hook=u.reg_read(UC_ARM64_REG_X0)
            assert size_before_hook==40,(
                "original point-cost allocation request size",size_before_hook)
            native_requested_sizes.append(size_before_hook)
        if pc==RETURN_FROM_MALLOC:
            assert malloc_visits==1
            allocated=u.reg_read(UC_ARM64_REG_X0)
            assert allocated and allocated%16==0
            assert allocated not in (pimpl_pointer,first_node_pointer,
                                     loss_node_pointer,cost_owner,
                                     loss_owner,new_huber_pointer)
            before_payload=bytes(u.mem_read(allocated,40))
    wh=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    ch=uc.hook_add(UC_HOOK_CODE,on_code)
    try:
        uc.emu_start(BEGIN,vm.ns["RET"],timeout=5_000_000,count=48)
    finally:
        uc.hook_del(ch)
        uc.hook_del(wh)

    assert reached_stop and visited[-1]==STOP
    assert visited[:5]==[BEGIN,0x128e48,SOURCE_MALLOC_PC,
                         HOST_MALLOC,RETURN_FROM_MALLOC]
    assert native_requested_sizes==[40] and malloc_visits==1
    assert allocated and before_payload is not None
    assert uc.reg_read(UC_ARM64_REG_PC)==STOP
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp
    assert uc.reg_read(UC_ARM64_REG_X26)==new_huber_pointer
    assert uc.reg_read(UC_ARM64_REG_X27)==allocated
    assert uc.reg_read(UC_ARM64_REG_X28)==x28
    assert uc.reg_read(UC_ARM64_REG_X25)==x25
    assert bytes(uc.mem_read(point_ptr,28))==source_row
    produced=bytes(uc.mem_read(allocated,40))
    assert produced[:36]==expected36,(
        "checkpoint484 native source 36-byte cost payload mismatch",
        produced[:36].hex(),expected36.hex())
    assert bytes(uc.mem_read(new_huber_pointer,24))==HUBER_DATA
    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    assert bytes(uc.mem_read(first_node_pointer,48))==first_before
    assert bytes(uc.mem_read(loss_node_pointer,48))==loss_before
    for ptr,expected in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(expected)))==expected,(
            "checkpoint484 genuine native point builder altered predecessor",
            hex(ptr))
    assert not protected_writes,(
        "checkpoint484 original point constructor modified prior source state",
        protected_writes)
    original_owner_485=None
    if os.environ.get("PHOTOSPHERE_FOURTH_CERES485")=="1":
        assert uc.reg_read(UC_ARM64_REG_PC)==STOP
        assert allocated and uc.reg_read(UC_ARM64_REG_X27)==allocated
        source485=(Path(__file__).resolve().parents[1]/
                   "checkpoint485/live_second_point_owner_constructor.py")
        spec485=spec_from_file_location(
            "photosphere_original_second_point_owner485",source485)
        assert spec485 and spec485.loader
        module485=module_from_spec(spec485)
        spec485.loader.exec_module(module485)
        original_owner_485=module485.source_original_second_point_owner_constructor_485(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            first_node_pointer=first_node_pointer,
            loss_node_pointer=loss_node_pointer,
            cost_owner=cost_owner,loss_owner=loss_owner,
            second_huber_pointer=new_huber_pointer,
            second_cost_data_pointer=allocated,
            original_row_pointer=point_ptr,
            protected_snapshots=protected_snapshots)
        assert original_owner_485["original_source_second_owner_constructor_executed"]
        assert original_owner_485["original_source_second_owner_native_first36_match"]
    return {
        "original_source_485_second_point_owner_constructor_probe":original_owner_485,
        "checkpoint":484,
        "original_source_point_cost_caller_entry":hex(BEGIN),
        "original_source_point_cost_allocator_callsite":hex(SOURCE_MALLOC_PC),
        "original_source_point_cost_host_malloc_entry":hex(HOST_MALLOC),
        "original_source_point_cost_source_allocation_sizes":native_requested_sizes,
        "original_source_point_cost_host_malloc_substituted":True,
        "original_source_point_cost_host_return_pointers":host_visible_ptrs,
        "original_source_point_cost_allocation_pointer":hex(allocated),
        "original_source_point_cost_original_row_pointer":hex(point_ptr),
        "original_source_point_cost_original_row_cursor":hex(x25),
        "original_source_point_cost_original_row_sha256":
            hashlib.sha256(source_row).hexdigest(),
        "original_source_point_cost_original_row_28_bytes":source_row.hex(),
        "original_source_point_cost_original_row_first_four_f32":
            list(original_floats),
        "original_source_point_cost_expected_36_bytes":expected36.hex(),
        "original_source_point_cost_native_36_bytes":produced[:36].hex(),
        "original_source_point_cost_native_40_bytes":produced.hex(),
        "original_source_point_cost_padding_4_bytes":produced[36:40].hex(),
        "original_source_point_cost_native_payload_matches_f32_to_f64":True,
        "original_source_point_cost_native_caller_executed":True,
        "original_source_point_cost_native_next_allocation_stop":hex(STOP),
        "original_source_point_cost_next_56byte_owner_unexecuted":True,
        "original_source_point_cost_native_pc_trace":[hex(pc) for pc in visited],
        "original_source_point_cost_native_opcode_trace":opcodes,
        "original_source_point_cost_native_writes":writes,
        "original_source_point_cost_protected_region_writes":protected_writes,
        "original_source_point_cost_new_huber_loss_retained":True,
        "original_source_point_cost_first_cost_tree_retained":True,
        "original_source_point_cost_first_loss_tree_retained":True,
        "original_source_point_cost_four_parameters_first_residual_retained":True,
        "original_source_point_cost_original_bionic_malloc_unexecuted":True,
        "original_source_point_cost_original_bionic_free_unexecuted":True,
        "original_source_point_cost_second_residual_not_registered":True,
        "original_source_point_cost_solver_unexecuted":True,
        "original_source_point_cost_image_pixel_parity_unverified":True,
    }
