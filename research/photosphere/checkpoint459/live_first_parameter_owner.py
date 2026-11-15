"""Checkpoint459: execute first original Ceres parameter-block owner to tree-insertion gate.

Resume the exact four-image source VM at original 0x134854, after verified
458 caller cleanup and all original owner construction. Execute only original
first Ceres parameter lookup, its first 80-byte parameter-node allocation and
source-original metadata writes. Stop BEFORE original RB-tree insertion
at 0x133ddc. Imported allocator remains declared host VM service.
"""
import hashlib,struct
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from unicorn import UC_HOOK_CODE
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn.arm64_const import (
 UC_ARM64_REG_PC,UC_ARM64_REG_SP,UC_ARM64_REG_X0,UC_ARM64_REG_X1,
 UC_ARM64_REG_W2,UC_ARM64_REG_X19,UC_ARM64_REG_X20,UC_ARM64_REG_X21,
 UC_ARM64_REG_X22,UC_ARM64_REG_X23,UC_ARM64_REG_W0
)
CALLSITE=0x134854
ENTRY=0x133bd0
EMPTY_TREE_GATE=0x133c00
FIRST_NEW_ALLOC_BL=0x133d8c
HOST_ALLOC_ENTRY=0x3f19f4
FIRST_NEW_ALLOC_RETURN=0x133d90
FIRST_INSERT_STOP=0x133ddc
PINS={
  CALLSITE:("bl","#0x133bd0"),
  ENTRY:("sub","sp, sp, #0x60"),
  0x133bec:("cbz","x1, #0x133f60"),
  EMPTY_TREE_GATE:("cbz","x8, #0x133c70"),
  0x133c70:("ldrb","w8, [x19, #0xd]"),
  0x133c80:("cbz","x8, #0x133d88"),
  0x133d88:("mov","w0, #0x50"),
  FIRST_NEW_ALLOC_BL:("bl","#0x3f19f4"),
  0x133da0:("str","x20, [x0]"),
  0x133da4:("str","w21, [x0, #8]"),
  0x133dd0:("cbz","w9, #0x133ddc"),
}
# Source-original empty RB-tree first-insertion path: no fabricated nodes.
# Allocate native 0x50 bytes and stop before the first native red-black
# tree insertion. A different original branch fails closed rather than
# claiming to match this empty-tree path.
EXPECTED_PCS=(
 [CALLSITE]
 + list(range(0x133bd0,0x133c04,4))
 + list(range(0x133c70,0x133c84,4))
 + [0x133d88,FIRST_NEW_ALLOC_BL,HOST_ALLOC_ENTRY]
 + list(range(0x133d90,0x133dd4,4))
 + [FIRST_INSERT_STOP]
)
def source_original_first_parameter_owner_459(vm,solver_sp,*,pimpl_pointer,
   parameter_pointer,parameter_size,cost_owner,loss_owner,point_source,
   original_four_parameter_pointer_bytes,source_zero_buffer_pointer,
   source_zero_buffer_bytes_before,tree_insert_460=False,second_461=False,
   second_insert_462=False,third_463=False):
    assert not third_463 or second_insert_462, "463 requires source two-node tree"
    assert not second_insert_462 or second_461, "462 requires source second node"
    assert not second_461 or tree_insert_460, "461 requires original source first tree"
    uc=vm.uc
    assert uc.reg_read(UC_ARM64_REG_PC)==CALLSITE
    assert uc.reg_read(UC_ARM64_REG_X0)==pimpl_pointer
    assert uc.reg_read(UC_ARM64_REG_X1)==parameter_pointer
    assert uc.reg_read(UC_ARM64_REG_W2)==parameter_size==4
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert bytes(uc.mem_read(source_zero_buffer_pointer,32))==source_zero_buffer_bytes_before==bytes(32)
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    assert struct.unpack_from("<Q",pimpl_before,0x38)[0]==0,(
       "first Ceres parameter tree unexpectedly has native root")
    assert struct.unpack_from("<Q",pimpl_before,0x40)[0]==0,(
       "first Ceres parameter tree unexpectedly has entries")
    assert pimpl_before[0xc]==0 and pimpl_before[0xd]==0,(
       "first Ceres Problem native options differ")
    source_vector_ptr=struct.unpack_from("<Q",pimpl_before,0x70)[0]
    assert source_vector_ptr
    source_vector_bytes=bytes(uc.mem_read(source_vector_ptr,24))
    vec_begin,vec_end=struct.unpack_from("<2Q",source_vector_bytes)
    assert vec_end>=vec_begin and (vec_end-vec_begin)%8==0
    native_existing_param_count=(vec_end-vec_begin)//8
    assert native_existing_param_count==0, "first Ceres param owner was not first"
    cost_before=bytes(uc.mem_read(cost_owner,56))
    loss_before=bytes(uc.mem_read(loss_owner,16))
    point_before=bytes(uc.mem_read(point_source,28))
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,pin in PINS.items():
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==pin,(
            "original native Ceres parameter block opcode changed",hex(pc),
            pin,[(x.mnemonic,x.op_str) for x in ins])
    trace=[]
    first_80_pointer=None
    allocator_seen=False
    stopped=False
    def on_code(u,pc,size,_):
        nonlocal first_80_pointer,allocator_seen,stopped
        trace.append(pc)
        if len(trace)>len(EXPECTED_PCS) or pc!=EXPECTED_PCS[len(trace)-1]:
            u.emu_stop()
            raise AssertionError(("first original Ceres parameter owner left empty-map path",
                                  [hex(x) for x in trace[-25:]],
                                  hex(EXPECTED_PCS[len(trace)-1]) if len(trace)<=len(EXPECTED_PCS) else "limit"))
        if pc==ENTRY:
            assert u.reg_read(UC_ARM64_REG_X0)==pimpl_pointer
            assert u.reg_read(UC_ARM64_REG_X1)==parameter_pointer
        if pc==FIRST_NEW_ALLOC_BL:
            assert u.reg_read(UC_ARM64_REG_W0)==80
        if pc==HOST_ALLOC_ENTRY:
            allocator_seen=True
            # Host service may already have replaced X0 with returned pointer;
            # request was pinned at the original caller BL.
        if pc==FIRST_NEW_ALLOC_RETURN:
            assert allocator_seen
            first_80_pointer=u.reg_read(UC_ARM64_REG_X0)
            assert first_80_pointer and first_80_pointer%16==0
            assert first_80_pointer!=source_zero_buffer_pointer
        if pc==FIRST_INSERT_STOP:
            stopped=True
            u.emu_stop()
    h=uc.hook_add(UC_HOOK_CODE,on_code)
    try:
        uc.emu_start(CALLSITE,vm.ns["RET"],timeout=5_000_000,count=180)
    finally:
        uc.hook_del(h)
    assert stopped and uc.reg_read(UC_ARM64_REG_PC)==FIRST_INSERT_STOP
    assert trace==EXPECTED_PCS
    assert first_80_pointer is not None and allocator_seen
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0-0x60
    assert uc.reg_read(UC_ARM64_REG_X19)==pimpl_pointer
    assert uc.reg_read(UC_ARM64_REG_X20)==parameter_pointer
    assert uc.reg_read(UC_ARM64_REG_X21)==4
    assert uc.reg_read(UC_ARM64_REG_X22)==first_80_pointer
    node=bytes(uc.mem_read(first_80_pointer,80))
    assert struct.unpack_from("<Q",node,0)[0]==parameter_pointer
    assert struct.unpack_from("<I",node,8)[0]==parameter_size
    assert node[12]==0
    assert struct.unpack_from("<Q",node,16)[0]==0
    assert struct.unpack_from("<Q",node,24)[0]==parameter_pointer
    assert struct.unpack_from("<Q",node,32)[0]==0
    assert struct.unpack_from("<I",node,40)[0]==native_existing_param_count
    assert node[44:52]==bytes([0xff])*8
    assert struct.unpack_from("<Q",node,56)[0]==0
    assert struct.unpack_from("<Q",node,64)[0]==0
    assert struct.unpack_from("<Q",node,72)[0]==0
    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    assert bytes(uc.mem_read(source_vector_ptr,24))==source_vector_bytes
    assert bytes(uc.mem_read(cost_owner,56))==cost_before
    assert bytes(uc.mem_read(loss_owner,16))==loss_before
    assert bytes(uc.mem_read(point_source,28))==point_before
    assert bytes(uc.mem_read(source_zero_buffer_pointer,32))==bytes(32)
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    tree_receipt_460=None
    if tree_insert_460:
        assert uc.reg_read(UC_ARM64_REG_PC)==FIRST_INSERT_STOP
        source460=(Path(__file__).resolve().parents[1] /
                   "checkpoint460/live_first_parameter_tree_insert.py")
        spec460=spec_from_file_location("photosphere_original_first_tree_460",source460)
        assert spec460 and spec460.loader
        module460=module_from_spec(spec460)
        spec460.loader.exec_module(module460)
        tree_receipt_460=module460.source_original_first_parameter_tree_insert_460(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            parameter_pointer=parameter_pointer,
            parameter_object_pointer=first_80_pointer,
            parameter_size=parameter_size,cost_owner=cost_owner,
            loss_owner=loss_owner,point_source=point_source,
            original_four_parameter_pointer_bytes=original_four_parameter_pointer_bytes,
            first_parameter_result_buffer=source_zero_buffer_pointer,
            second_461=second_461,second_insert_462=second_insert_462,third_463=third_463)
        assert tree_receipt_460["source_original_first_parameter_lookup_native_return_executed"]
        assert tree_receipt_460["source_original_first_parameter_tree_count"]==1
    return {
       "checkpoint":459,
       "original_first_parameter_ceres_callsite_executed":True,
       "original_source_native_parameter_tree_empty_confirmed":True,
       "original_first_parameter_80byte_malloc_BL_executed":True,
       "original_first_parameter_80byte_allocation_host_mapped":True,
       "original_first_parameter_native_metadata_writes_executed":True,
       "original_first_parameter_object_byte_size":80,
       "original_first_parameter_object_parameter_size":parameter_size,
       "original_first_parameter_object_pointer":hex(first_80_pointer),
       "original_first_parameter_object_sha256":hashlib.sha256(node).hexdigest(),
       "original_first_parameter_lookup_native_tree_insert_stop_pc":hex(FIRST_INSERT_STOP),
       "original_first_parameter_native_tree_insertion_unexecuted":True,
       "original_first_parameter_lookup_return_unexecuted":True,
       "original_residual_registration_unexecuted":True,
       "original_ceres_optimizer_unexecuted":True,
       "original_native_parameter_source_bytes_unchanged":True,
       "original_native_parameter_result_vector_unchanged":True,
       "original_native_problem_owner_unchanged":True,
       "original_source_459_executed_pc_trace":[hex(p) for p in trace],
       "original_source_460_first_tree_insert_probe":tree_receipt_460,
       "original_source_461_second_parameter_probe":(
           tree_receipt_460.get("source_original_461_second_parameter_probe")
           if tree_receipt_460 is not None else None),
       "original_source_462_second_tree_insert_probe":(
           tree_receipt_460.get("source_original_462_second_tree_insert_probe")
           if tree_receipt_460 is not None else None),
       "original_source_463_third_parameter_probe": (
           tree_receipt_460.get("source_original_463_third_parameter_probe")
           if tree_receipt_460 is not None else None),
    }
