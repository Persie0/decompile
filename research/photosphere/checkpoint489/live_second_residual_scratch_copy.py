"""Checkpoint489: same-VM second residual original scratch allocation/copy.

Checkpoint488 stopped at original 0x13478c BL with X0=32. Reuse the
already source-native verified checkpoint456 allocation and copy walker
on this *continuous second-residual state*, not its earlier first-point
fixture. Its original ARM64 caller BLs execute and imported malloc and
memmove implementations remain explicitly host-substituted. Stop before
0x1347b4 BL original four-pointer sort; don't register second residual.
"""
import hashlib
import struct
import os
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC,UC_ARM64_REG_SP,
    UC_ARM64_REG_X0,UC_ARM64_REG_X1,UC_ARM64_REG_X2,
    UC_ARM64_REG_X19,UC_ARM64_REG_X20,UC_ARM64_REG_X21,
    UC_ARM64_REG_X22,UC_ARM64_REG_X23,UC_ARM64_REG_X24,
    UC_ARM64_REG_X25,UC_ARM64_REG_X26,UC_ARM64_REG_X27,UC_ARM64_REG_X28,
)

ENTRY=0x13478c
SOURCE_MEMMOVE=0x1347a0
HOST_MALLOC=0x3f19f4
HOST_MEMMOVE=0x3fbb60
NEXT_SORT=0x1347b4
SOURCE_PCS=list(range(ENTRY,NEXT_SORT+4,4))


def source_original_second_residual_scratch_copy_489(
        vm,solver_sp,*,pimpl_pointer,first_node_pointer,
        loss_node_pointer,cost_owner,loss_owner,
        second_owner_pointer,second_param_sizes_pointer,
        second_huber_pointer,second_cost_data_pointer,
        original_row_pointer,protected_snapshots):
    uc=vm.uc
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0
    assert uc.reg_read(UC_ARM64_REG_X0)==32
    assert uc.reg_read(UC_ARM64_REG_X26)==32
    assert uc.reg_read(UC_ARM64_REG_X27)==16
    assert uc.reg_read(UC_ARM64_REG_X19)==pimpl_pointer
    assert uc.reg_read(UC_ARM64_REG_X20)==second_huber_pointer
    assert uc.reg_read(UC_ARM64_REG_X21)==second_owner_pointer
    assert uc.reg_read(UC_ARM64_REG_X22)==4
    assert uc.reg_read(UC_ARM64_REG_X23)==solver_sp+0x2b0
    assert uc.reg_read(UC_ARM64_REG_X24)==4
    args=bytes(uc.mem_read(solver_sp+0x2b0,32))
    ptrs=struct.unpack("<4Q",args)
    assert all(ptrs) and len(set(ptrs))==4
    assert ptrs[2:]==(solver_sp+0x4b0,solver_sp+0x4a8)
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    first_node_before=bytes(uc.mem_read(first_node_pointer,48))
    loss_node_before=bytes(uc.mem_read(loss_node_pointer,48))
    assert struct.unpack_from("<3Q",pimpl_before,0x90)==(
        first_node_pointer,first_node_pointer,1)
    assert struct.unpack_from("<3Q",pimpl_before,0xa8)==(
        loss_node_pointer,loss_node_pointer,1)
    assert struct.unpack_from("<QI",first_node_before,0x20)==(cost_owner,1)
    assert struct.unpack_from("<QI",loss_node_before,0x20)==(loss_owner,1)
    owner_before=bytes(uc.mem_read(second_owner_pointer,56))
    size_before=bytes(uc.mem_read(second_param_sizes_pointer,16))
    huber_before=bytes(uc.mem_read(second_huber_pointer,24))
    data_before=bytes(uc.mem_read(second_cost_data_pointer,40))
    row_before=bytes(uc.mem_read(original_row_pointer,28))
    assert struct.unpack_from("<Q",owner_before,0)[0]==0x3fe060
    assert struct.unpack_from("<I",owner_before,0x20)[0]==2
    assert struct.unpack_from("<Q",owner_before,0x28)[0]==second_cost_data_pointer
    assert size_before==struct.pack("<4I",4,4,2,1)
    assert huber_before==struct.pack("<Qdd",0x3fe228,35.,1225.)
    assert data_before[:36]==(
        struct.pack("<4d",*struct.unpack_from("<4f",row_before))
        +row_before[24:28])
    for p,b in protected_snapshots:
        assert bytes(uc.mem_read(p,len(b)))==b,(
            "checkpoint489 earlier native predecessor was modified",hex(p))

    source_events=[]
    protected_writes=[]
    watched=[
        (pimpl_pointer,192,"original_first_residual_problem"),
        (first_node_pointer,48,"first_cost_tree_node"),
        (loss_node_pointer,48,"first_huber_tree_node"),
        (second_owner_pointer,56,"second_cost_owner"),
        (second_param_sizes_pointer,16,"second_parameter_sizes"),
        (second_huber_pointer,24,"second_huber"),
        (second_cost_data_pointer,40,"second_point_cost_data"),
        (original_row_pointer,28,"native_second_matcher_row"),
        (solver_sp+0x2b0,32,"original_parameter_pointer_array"),
    ]+[(p,len(b),f"first_residual_predecessor_{i}")
       for i,(p,b) in enumerate(protected_snapshots)]
    def on_code(u,pc,size,_):
        if pc in (ENTRY,HOST_MALLOC,SOURCE_MEMMOVE,HOST_MEMMOVE,NEXT_SORT):
            source_events.append({
                "pc":hex(pc),
                "x0":hex(u.reg_read(UC_ARM64_REG_X0)),
                "x1":hex(u.reg_read(UC_ARM64_REG_X1)),
                "x2":hex(u.reg_read(UC_ARM64_REG_X2)),
            })
        assert len(source_events)<=5,(
            "checkpoint489 unexpected host-import/call count",source_events)
    def on_write(u,access,address,size,value,_):
        hits=[label for p,n,label in watched
              if address<p+n and address+size>p]
        if hits:
            protected_writes.append({
                "pc":hex(u.reg_read(UC_ARM64_REG_PC)),
                "address":hex(address),"size":size,
                "value":hex(value),"regions":hits})
    code_hook=uc.hook_add(UC_HOOK_CODE,on_code)
    mem_hook=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    try:
        # Proven checkpoint456 original-native walker: same exact source
        # ARM64 PCs, import boundaries, byte-exact copy, sorter stop.
        source456=(Path(__file__).resolve().parents[1]/
                   "checkpoint456/live_first_scratch_copy.py")
        spec=spec_from_file_location(
            "photosphere_original_second_residual_scratch489_using456",source456)
        assert spec and spec.loader
        mod=module_from_spec(spec)
        spec.loader.exec_module(mod)
        inner=mod.original_first_ceres_scratch_copy_456(
            vm,solver_sp,source_parameter_bytes=args,
            cost_owner=second_owner_pointer,
            loss_owner=second_huber_pointer,
            point_source=original_row_pointer)
    finally:
        uc.hook_del(mem_hook)
        uc.hook_del(code_hook)

    assert inner["checkpoint"]==456
    assert inner["source_original_32byte_malloc_BL_executed"]
    assert inner["source_original_32byte_allocation_returned"]
    assert inner["source_original_source_memmove_BL_executed"]
    assert inner["source_original_memmove_import_host_substituted"]
    assert inner["source_original_parameter_pointer_copy_verified"]
    assert inner["source_original_source_pcs"]==[
        hex(pc) for pc in SOURCE_PCS]
    assert not inner["source_original_sort_executed"]
    assert not inner["source_original_residual_registered"]
    assert len(source_events)==5,("checkpoint489 import events",source_events)
    assert [x["pc"] for x in source_events]==[
        hex(ENTRY),hex(HOST_MALLOC),hex(SOURCE_MEMMOVE),
        hex(HOST_MEMMOVE),hex(NEXT_SORT)],source_events
    assert int(source_events[0]["x0"],16)==32
    # Native import hook may have already rewritten X0 at the imported PC:
    # the unmodified source BL at 0x13478c is the request-size witness.
    assert int(source_events[2]["x2"],16)==32
    scratch=int(inner["source_original_scratch_pointer"],16)
    assert scratch and scratch%16==0
    assert int(source_events[2]["x0"],16)==scratch
    assert int(source_events[2]["x1"],16)==solver_sp+0x2b0
    assert int(source_events[3]["x2"],16)==32
    assert uc.reg_read(UC_ARM64_REG_PC)==NEXT_SORT
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0
    assert uc.reg_read(UC_ARM64_REG_X25)==scratch
    assert uc.reg_read(UC_ARM64_REG_X28)==4
    assert uc.reg_read(UC_ARM64_REG_X26)==32
    assert uc.reg_read(UC_ARM64_REG_X0)==scratch
    assert uc.reg_read(UC_ARM64_REG_X1)==scratch+32
    assert uc.reg_read(UC_ARM64_REG_X2)==solver_sp-0xa0
    assert bytes(uc.mem_read(scratch,32))==args
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==args
    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    assert bytes(uc.mem_read(first_node_pointer,48))==first_node_before
    assert bytes(uc.mem_read(loss_node_pointer,48))==loss_node_before
    assert bytes(uc.mem_read(second_owner_pointer,56))==owner_before
    assert bytes(uc.mem_read(second_param_sizes_pointer,16))==size_before
    assert bytes(uc.mem_read(second_huber_pointer,24))==huber_before
    assert bytes(uc.mem_read(second_cost_data_pointer,40))==data_before
    assert bytes(uc.mem_read(original_row_pointer,28))==row_before
    for p,b in protected_snapshots:
        assert bytes(uc.mem_read(p,len(b)))==b,(
            "checkpoint489 second scratch copy changed prior Ceres state",
            hex(p))
    assert not protected_writes,(
        "checkpoint489 scratch copy wrote protected memory",protected_writes)
    copied_at_489_stop=bytes(uc.mem_read(scratch,32))
    assert copied_at_489_stop==args
    native_sort_490=None
    if os.environ.get("PHOTOSPHERE_FOURTH_CERES490")=="1":
        assert uc.reg_read(UC_ARM64_REG_PC)==NEXT_SORT
        source490=(Path(__file__).resolve().parents[1]/
                   "checkpoint490/live_second_residual_four_pointer_sort.py")
        spec490=spec_from_file_location(
            "photosphere_second_original_four_pointer_sort490",source490)
        assert spec490 and spec490.loader
        module490=module_from_spec(spec490)
        spec490.loader.exec_module(module490)
        native_sort_490=module490.source_original_second_residual_four_pointer_sort_490(
            vm,solver_sp,scratch_pointer=scratch,
            source_parameter_bytes=args,
            pimpl_pointer=pimpl_pointer,
            first_node_pointer=first_node_pointer,
            loss_node_pointer=loss_node_pointer,
            cost_owner=cost_owner,loss_owner=loss_owner,
            second_owner_pointer=second_owner_pointer,
            second_param_sizes_pointer=second_param_sizes_pointer,
            second_huber_pointer=second_huber_pointer,
            second_cost_data_pointer=second_cost_data_pointer,
            original_row_pointer=original_row_pointer,
            protected_snapshots=protected_snapshots)
        assert native_sort_490["source_original_second_sort_byte_exact"]
        assert native_sort_490["source_original_first_residual_and_parameter_trees_unchanged"]
    return {
        "original_source_490_second_four_pointer_sort_probe":native_sort_490,
        "checkpoint":489,
        "source_original_second_scratch_entry":hex(ENTRY),
        "source_original_second_scratch_allocator_import":hex(HOST_MALLOC),
        "source_original_second_native_allocation_size":32,
        "source_original_second_native_allocator_bl_executed":True,
        "source_original_second_native_scratch_pointer":hex(scratch),
        "source_original_second_native_parameter_pointer_bytes":args.hex(),
        "source_original_second_native_parameter_pointer_sha256":
            hashlib.sha256(args).hexdigest(),
        "source_original_second_native_copied_bytes":
            copied_at_489_stop.hex(),
        "source_original_second_native_source_pcs":inner["source_original_source_pcs"],
        "source_original_second_native_source_import_events":source_events,
        "source_original_second_native_source_memmove_bl_executed":True,
        "source_original_second_original_bionic_malloc_host_substituted":True,
        "source_original_second_original_bionic_memmove_host_substituted":True,
        "source_original_second_source_copy_byte_exact":True,
        "source_original_second_four_pointer_count":4,
        "source_original_second_next_sort_call_pc":hex(NEXT_SORT),
        "source_original_second_sort_not_executed":True,
        "source_original_second_native_protected_memory_writes":protected_writes,
        "source_original_second_existing_four_parameter_owners_retained":True,
        "source_original_second_existing_first_residual_retained":True,
        "source_original_second_existing_cost_loss_trees_retained":True,
        "source_original_second_owner_huber_cost_data_retained":True,
        "source_original_second_residual_not_yet_registered":True,
        "source_original_ceres_optimizer_unexecuted":True,
        "source_original_panorama_pixel_parity_unverified":True,
    }
