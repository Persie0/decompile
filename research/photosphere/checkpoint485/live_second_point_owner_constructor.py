"""Checkpoint485: source-native second point Ceres cost-owner constructor.

Execute original 0x128e80..0x128e8c after checkpoint484's 40-byte
second matcher-row cost payload, including the genuine ARM64 constructor
at 0x12e2fc..0x12e314. Stop before 0x128e90; do NOT execute the
unproven source stack pointer/vtable binding or residual registration.
Only inherited host malloc substitution, no synthetic Ceres writes.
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
    UC_ARM64_REG_X30,
)

BEGIN=0x128e80
MALLOC_BL=0x128e84
MALLOC_IMPORT=0x3f19f4
AFTER_MALLOC=0x128e88
CTOR_BL=0x128e8c
CTOR=0x12e2fc
CTOR_RET=0x12e314
STOP=0x128e90
OWNER_VPTR=0x3fe1e0
EXPECTED_PREFIX=struct.pack("<Q",OWNER_VPTR)+bytes(28)
EXPECTED_PCS=[
    BEGIN,MALLOC_BL,MALLOC_IMPORT,AFTER_MALLOC,CTOR_BL,
    *range(CTOR,CTOR_RET+4,4),STOP]
ALLOWED=set(EXPECTED_PCS)


def source_original_second_point_owner_constructor_485(
        vm,solver_sp,*,pimpl_pointer,first_node_pointer,
        loss_node_pointer,cost_owner,loss_owner,
        second_huber_pointer,second_cost_data_pointer,
        original_row_pointer,protected_snapshots):
    uc=vm.uc
    assert uc.reg_read(UC_ARM64_REG_PC)==BEGIN
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp
    assert uc.reg_read(UC_ARM64_REG_X26)==second_huber_pointer
    assert uc.reg_read(UC_ARM64_REG_X27)==second_cost_data_pointer
    assert original_row_pointer and original_row_pointer%4==0
    point_before=bytes(uc.mem_read(original_row_pointer,28))
    cost_data_before=bytes(uc.mem_read(second_cost_data_pointer,40))
    huber_before=bytes(uc.mem_read(second_huber_pointer,24))
    assert huber_before==struct.pack("<Qdd",0x3fe228,35.,1225.)
    widened=(struct.pack(
        "<4d",*struct.unpack_from("<4f",point_before))
        +point_before[24:28])
    assert cost_data_before[:36]==widened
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
    for ptr,data in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(data)))==data,(
            "checkpoint485 protected predecessor already changed",hex(ptr))

    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    def decode(pc):
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1,("checkpoint485 original opcode decode",hex(pc))
        return ins[0]
    assert (decode(BEGIN).mnemonic,decode(BEGIN).op_str)==(
        "mov","w0, #0x38")
    assert (decode(MALLOC_BL).mnemonic,decode(MALLOC_BL).op_str)==(
        "bl","#0x3f19f4")
    assert (decode(CTOR_BL).mnemonic,decode(CTOR_BL).op_str)==(
        "bl","#0x12e2fc")
    assert decode(CTOR_RET).mnemonic=="ret"
    assert (decode(STOP).mnemonic,decode(STOP).op_str)==(
        "ldr","x8, [sp, #0x40]")

    visited=[]
    instructions=[]
    writes=[]
    protected_writes=[]
    requests=[]
    imported_ptrs=[]
    owner=None
    owner_before=None
    factory_entries=0
    returned=False
    watch=[(pimpl_pointer,192,"ceres_pimpl"),
           (first_node_pointer,48,"first_cost_owner_node"),
           (loss_node_pointer,48,"first_huber_owner_node"),
           (second_huber_pointer,24,"second_huber_loss"),
           (second_cost_data_pointer,40,"second_cost_data"),
           (original_row_pointer,28,"original_second_matcher_row")]
    watch += [(ptr,len(data),f"original_predecessor_{i}")
              for i,(ptr,data) in enumerate(protected_snapshots)]
    def on_write(u,access,address,size,value,_):
        obj={"pc":hex(u.reg_read(UC_ARM64_REG_PC)),
             "address":hex(address),"size":size,"value":hex(value)}
        writes.append(obj)
        assert len(writes)<=24,("checkpoint485 unbounded source writes",len(writes))
        regions=[name for ptr,n,name in watch
                 if address<ptr+n and address+size>ptr]
        if regions:
            protected_writes.append({**obj,"regions":regions})
    def on_code(u,pc,size,_):
        nonlocal owner,owner_before,factory_entries,returned
        if pc not in ALLOWED or len(visited)>=28:
            u.emu_stop()
            raise AssertionError((
                "checkpoint485 original constructor escaped native interval",
                hex(pc),[hex(x) for x in visited[-16:]]))
        visited.append(pc)
        if pc==STOP:
            assert factory_entries==1 and visited==EXPECTED_PCS
            returned=True
            u.emu_stop()
            return
        if pc==MALLOC_IMPORT:
            assert visited[:3]==[BEGIN,MALLOC_BL,MALLOC_IMPORT]
            imported_ptrs.append(hex(u.reg_read(UC_ARM64_REG_X0)))
            instructions.append([hex(pc),"host-malloc-import",
                                 "inherited VM substitute, not Bionic"])
            return
        inst=decode(pc)
        instructions.append([hex(pc),inst.mnemonic,inst.op_str])
        if pc==MALLOC_BL:
            request=u.reg_read(UC_ARM64_REG_X0)
            assert request==56,("checkpoint485 56-byte owner request",request)
            requests.append(request)
        if pc==AFTER_MALLOC:
            owner=u.reg_read(UC_ARM64_REG_X0)
            assert owner and owner%16==0
            assert owner not in (
                pimpl_pointer,first_node_pointer,loss_node_pointer,
                cost_owner,loss_owner,second_huber_pointer,
                second_cost_data_pointer)
            owner_before=bytes(u.mem_read(owner,56))
        if pc==CTOR_BL:
            assert owner and u.reg_read(UC_ARM64_REG_X0)==owner
            assert (inst.mnemonic,inst.op_str)==("bl","#0x12e2fc")
        if pc==CTOR:
            factory_entries+=1
            assert factory_entries==1
            assert u.reg_read(UC_ARM64_REG_X30)==STOP
            assert u.reg_read(UC_ARM64_REG_X0)==owner
    wh=uc.hook_add(UC_HOOK_MEM_WRITE,on_write)
    ch=uc.hook_add(UC_HOOK_CODE,on_code)
    try:
        uc.emu_start(BEGIN,vm.ns["RET"],timeout=5_000_000,count=32)
    finally:
        uc.hook_del(ch)
        uc.hook_del(wh)

    assert returned and visited==EXPECTED_PCS
    assert requests==[56] and len(imported_ptrs)==1
    assert owner and owner_before is not None
    assert uc.reg_read(UC_ARM64_REG_PC)==STOP
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp
    assert uc.reg_read(UC_ARM64_REG_X28)==owner
    assert uc.reg_read(UC_ARM64_REG_X26)==second_huber_pointer
    assert uc.reg_read(UC_ARM64_REG_X27)==second_cost_data_pointer
    after=bytes(uc.mem_read(owner,56))
    assert after[:36]==EXPECTED_PREFIX,(
        "checkpoint485 original owner layout mismatch",
        after[:36].hex(),EXPECTED_PREFIX.hex())
    assert bytes(uc.mem_read(original_row_pointer,28))==point_before
    assert bytes(uc.mem_read(second_cost_data_pointer,40))==cost_data_before
    assert bytes(uc.mem_read(second_huber_pointer,24))==huber_before
    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    assert bytes(uc.mem_read(first_node_pointer,48))==first_before
    assert bytes(uc.mem_read(loss_node_pointer,48))==loss_before
    for ptr,data in protected_snapshots:
        assert bytes(uc.mem_read(ptr,len(data)))==data,(
            "checkpoint485 native constructor modified protected predecessor",
            hex(ptr))
    assert not protected_writes,(
        "checkpoint485 original owner constructor wrote protected state",
        protected_writes)
    expected_written_offsets=set(range(36))
    owner_writes=[w for w in writes
                  if owner<=int(w["address"],16)<owner+56]
    assert owner_writes
    assert all(CTOR<=int(w["pc"],16)<=CTOR_RET for w in owner_writes),(
        "checkpoint485 non-native constructor mutated owner",owner_writes)
    native_wiring_486=None
    if os.environ.get("PHOTOSPHERE_FOURTH_CERES486")=="1":
        assert uc.reg_read(UC_ARM64_REG_PC)==STOP
        assert owner and uc.reg_read(UC_ARM64_REG_X28)==owner
        source486=(Path(__file__).resolve().parents[1]/
                   "checkpoint486/live_second_point_vtable_params.py")
        spec486=spec_from_file_location(
            "photosphere_original_second_owner_wiring486",source486)
        assert spec486 and spec486.loader
        module486=module_from_spec(spec486)
        spec486.loader.exec_module(module486)
        native_wiring_486=module486.source_original_second_point_vtable_params_486(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            first_node_pointer=first_node_pointer,
            loss_node_pointer=loss_node_pointer,
            cost_owner=cost_owner,loss_owner=loss_owner,
            second_owner_pointer=owner,
            second_huber_pointer=second_huber_pointer,
            second_cost_data_pointer=second_cost_data_pointer,
            original_row_pointer=original_row_pointer,
            protected_snapshots=protected_snapshots)
        assert native_wiring_486["original_source_second_owner_native_wiring_executed"]
        assert native_wiring_486["original_source_second_owner_cost_data_preserved"]
    return {
        "original_source_486_second_owner_vtable_params_probe":native_wiring_486,
        "checkpoint":485,
        "original_source_second_owner_start":hex(BEGIN),
        "original_source_second_owner_allocator_callsite":hex(MALLOC_BL),
        "original_source_second_owner_allocator_import":hex(MALLOC_IMPORT),
        "original_source_second_owner_native_allocation_requests":requests,
        "original_source_second_owner_host_allocator_substituted":True,
        "original_source_second_owner_host_return_pointers":imported_ptrs,
        "original_source_second_owner_native_pointer":hex(owner),
        "original_source_second_owner_constructor_callsite":hex(CTOR_BL),
        "original_source_second_owner_constructor_native_entry":hex(CTOR),
        "original_source_second_owner_constructor_return_instruction":hex(CTOR_RET),
        "original_source_second_owner_constructor_executed":True,
        "original_source_second_owner_parent_return_pc":hex(STOP),
        "original_source_second_owner_parent_instruction_not_executed":True,
        "original_source_second_owner_vtable":hex(OWNER_VPTR),
        "original_source_second_owner_native_first36_bytes":after[:36].hex(),
        "original_source_second_owner_expected_first36_bytes":EXPECTED_PREFIX.hex(),
        "original_source_second_owner_native_first36_match":True,
        "original_source_second_owner_uninitialized_tail20_bytes":after[36:].hex(),
        "original_source_second_owner_native_before_sha256":
            hashlib.sha256(owner_before).hexdigest(),
        "original_source_second_owner_native_after_sha256":
            hashlib.sha256(after).hexdigest(),
        "original_source_second_owner_second_40byte_cost_data_sha256":
            hashlib.sha256(cost_data_before).hexdigest(),
        "original_source_second_owner_second_24byte_huber_sha256":
            hashlib.sha256(huber_before).hexdigest(),
        "original_source_second_owner_original_second_row_sha256":
            hashlib.sha256(point_before).hexdigest(),
        "original_source_second_owner_original_pc_trace":[hex(x) for x in visited],
        "original_source_second_owner_original_opcode_trace":instructions,
        "original_source_second_owner_native_write_trace":writes,
        "original_source_second_owner_native_owner_writes":owner_writes,
        "original_source_second_owner_protected_region_writes":protected_writes,
        "original_source_second_owner_first_cost_tree_unchanged":True,
        "original_source_second_owner_first_loss_tree_unchanged":True,
        "original_source_second_owner_four_parameter_and_first_residual_retained":True,
        "original_source_second_owner_second_residual_not_registered":True,
        "original_source_second_owner_bionic_malloc_free_unexecuted":True,
        "original_source_second_owner_ceres_optimizer_unexecuted":True,
        "original_source_second_owner_pixel_parity_unverified":True,
    }
