"""Checkpoint463: source-original third Ceres parameter (dimension 2).

Continue the same source-original four-input VM after checkpoint462 returned
from second parameter owner to caller 0x134858. Execute the original caller
for its third pointer, traverse the genuine populated two-node parameter
red-black tree, run source-original non-overlap validation, create and
initialize the third 80-byte parameter object. STOP before its insertion
at 0x133ddc. Imported malloc remains a declared VM host service.
"""
import hashlib,struct,os
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
 UC_ARM64_REG_PC,UC_ARM64_REG_SP,UC_ARM64_REG_X0,UC_ARM64_REG_X1,
 UC_ARM64_REG_X2,UC_ARM64_REG_X19,UC_ARM64_REG_X20,UC_ARM64_REG_X21,
 UC_ARM64_REG_X22,UC_ARM64_REG_X24,UC_ARM64_REG_X25,UC_ARM64_REG_W0,
 UC_ARM64_REG_W1,UC_ARM64_REG_W2,UC_ARM64_REG_W3,
)
ENTRY=0x134858
LOOKUP_CALL=0x134854
LOOKUP_ENTRY=0x133bd0
TREE_ROOT_CHECK=0x133c00
TREE_COMPARE=0x133c0c
OVERLAP_CALLS={0x133d68,0x133d84}
OVERLAP_ENTRY=0x134004
OVERLAP_RET=0x134048
OWNER_ALLOC_BL=0x133d8c
IMPORT_MALLOC=0x3f19f4
OWNER_ALLOC_RETURN=0x133d90
STOP=0x133ddc
CALLER_PCS=set(range(0x134840,0x13486c,4))
OWNER_PCS=set(range(0x133bd0,0x133ca8,4)) | set(range(0x133d28,0x133d88,4)) | set(range(0x133d88,0x133de0,4))
OVERLAP_PCS=set(range(OVERLAP_ENTRY,OVERLAP_RET+4,4))
PINS={
 ENTRY:("add","x24, x24, #1"),
 0x134864:("str","x0, [x8, x26]"),
 0x134868:("b.ne","#0x134840"),
 LOOKUP_CALL:("bl","#0x133bd0"),
 LOOKUP_ENTRY:("sub","sp, sp, #0x60"),
 TREE_ROOT_CHECK:("cbz","x8, #0x133c70"),
 TREE_COMPARE:("ldr","x11, [x10, #0x20]"),
 0x133d68:("bl","#0x134004"),
 0x133d84:("bl","#0x134004"),
 OVERLAP_ENTRY:("sub","sp, sp, #0x40"),
 0x134038:("b.eq","#0x13404c"),
 OVERLAP_RET:("ret",""),
 0x133d88:("mov","w0, #0x50"),
 OWNER_ALLOC_BL:("bl","#0x3f19f4"),
 0x133da0:("str","x20, [x0]"),
 0x133da4:("str","w21, [x0, #8]"),
 0x133dd0:("cbz","w9, #0x133ddc"),
}
def source_original_third_parameter_owner_463(
    vm,solver_sp,*,pimpl_pointer,original_four_parameter_pointer_bytes,
    first_object_pointer,second_object_pointer,first_tree_pointer,
    second_tree_pointer,first_second_vector_pointer,parameter_result_buffer,
    cost_owner,loss_owner,point_source):
    uc=vm.uc
    caller_sp=solver_sp-0xd0
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    assert uc.reg_read(UC_ARM64_REG_X0)==second_object_pointer
    assert uc.reg_read(UC_ARM64_REG_X24)==1
    assert uc.reg_read(UC_ARM64_REG_X25)==4
    source_pointers=struct.unpack("<4Q",original_four_parameter_pointer_bytes)
    a,b,c,d=source_pointers
    assert c<a<b and c==solver_sp+0x4b0 and d==solver_sp+0x4a8, (
        "original 463 stack-backed third parameter must precede both heap-backed camera parameters",
        [hex(x) for x in source_pointers],hex(solver_sp))
    assert c+16<=a and c+16<=b, (
        "original dimension-two stack parameter must not overlap dimension-four camera parameters",
        [hex(x) for x in source_pointers])
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==(
        first_object_pointer,0,0,0)
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    assert struct.unpack_from("<3Q",pimpl_before,0x30)==(
        first_tree_pointer,first_tree_pointer,2)
    first_tree_before=bytes(uc.mem_read(first_tree_pointer,48))
    second_tree_before=bytes(uc.mem_read(second_tree_pointer,48))
    assert struct.unpack_from("<2Q",first_tree_before,0)==(0,second_tree_pointer)
    assert first_tree_before[24]==1
    assert struct.unpack_from("<2Q",first_tree_before,32)==(a,first_object_pointer)
    assert struct.unpack_from("<3Q",second_tree_before,0)==(
        0,0,first_tree_pointer)
    assert second_tree_before[24]==0
    assert struct.unpack_from("<2Q",second_tree_before,32)==(b,second_object_pointer)
    first80=bytes(uc.mem_read(first_object_pointer,80))
    second80=bytes(uc.mem_read(second_object_pointer,80))
    assert struct.unpack_from("<Q",first80,0)[0]==a
    assert struct.unpack_from("<Q",second80,0)[0]==b
    owner=struct.unpack_from("<Q",pimpl_before,0x70)[0]
    assert owner
    owner_before=bytes(uc.mem_read(owner,56))
    assert struct.unpack_from("<3Q",owner_before,0)==(
        first_second_vector_pointer,first_second_vector_pointer+16,
        first_second_vector_pointer+16)
    two_vector_before=bytes(uc.mem_read(first_second_vector_pointer,16))
    assert struct.unpack("<2Q",two_vector_before)==(
        first_object_pointer,second_object_pointer)
    cost_before=bytes(uc.mem_read(cost_owner,56))
    loss_before=bytes(uc.mem_read(loss_owner,16))
    point_before=bytes(uc.mem_read(point_source,28))
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,pin in PINS.items():
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==pin,(
          "source original third Ceres opcode mismatch",hex(pc),pin,
          [(i.mnemonic,i.op_str) for i in ins])
    trace=[]
    caller_trace=[]
    tree_visits=0
    comparison_visits=0
    check_calls=[]
    overlap_returns=0
    malloc_calls=0
    third_object=None
    reached_stop=False
    def observe(u,pc,size,_):
        nonlocal tree_visits,comparison_visits,overlap_returns,malloc_calls,third_object,reached_stop
        trace.append(pc)
        if len(trace)>350 or pc not in CALLER_PCS|OWNER_PCS|OVERLAP_PCS|{IMPORT_MALLOC}:
            u.emu_stop()
            raise AssertionError(("unexpected source Ceres third-owner native PC",
                                  hex(pc),[hex(x) for x in trace[-32:]]))
        if pc in CALLER_PCS:caller_trace.append(pc)
        if pc==0x134864:
            assert u.reg_read(UC_ARM64_REG_X0)==second_object_pointer
            assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==(
                first_object_pointer,0,0,0)
        if pc==LOOKUP_CALL:
            assert u.reg_read(UC_ARM64_REG_X0)==pimpl_pointer
            assert u.reg_read(UC_ARM64_REG_X1)==c
            assert u.reg_read(UC_ARM64_REG_W2)==2
            assert u.reg_read(UC_ARM64_REG_X24)==2
            assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==(
                first_object_pointer,second_object_pointer,0,0)
        if pc==LOOKUP_ENTRY:
            assert u.reg_read(UC_ARM64_REG_X1)==c
            assert u.reg_read(UC_ARM64_REG_X0)==pimpl_pointer
        if pc==TREE_ROOT_CHECK:
            tree_visits+=1
            assert u.reg_read(UC_ARM64_REG_X19)==pimpl_pointer
            assert u.reg_read(UC_ARM64_REG_X20)==c
            assert struct.unpack_from("<3Q",bytes(uc.mem_read(pimpl_pointer+0x30,24)))==(
                first_tree_pointer,first_tree_pointer,2)
        if pc==TREE_COMPARE:
            comparison_visits+=1
        if pc in OVERLAP_CALLS:
            assert comparison_visits>=1
            assert u.reg_read(UC_ARM64_REG_X0) in (a,b)
            assert u.reg_read(UC_ARM64_REG_X2)==c
            assert u.reg_read(UC_ARM64_REG_W1)==4
            assert u.reg_read(UC_ARM64_REG_W3)==2
        if pc==OVERLAP_ENTRY:
            prev=u.reg_read(UC_ARM64_REG_X0)
            assert prev in (a,b) and u.reg_read(UC_ARM64_REG_X2)==c
            assert u.reg_read(UC_ARM64_REG_W1)==4
            assert u.reg_read(UC_ARM64_REG_W3)==2
            assert c+16<=prev, (
                "source third parameter successor overlaps original camera parameter",
                hex(c),hex(prev))
            check_calls.append(prev)
        if pc==OVERLAP_RET:
            assert trace[-18:]==list(range(OVERLAP_ENTRY,OVERLAP_RET+4,4)),(
               "original Ceres third-owner overlap exception path unexpectedly taken")
            overlap_returns+=1
        if pc==OWNER_ALLOC_BL:
            assert u.reg_read(UC_ARM64_REG_W0)==80
            assert u.reg_read(UC_ARM64_REG_X20)==c
            assert u.reg_read(UC_ARM64_REG_X21)==2
            assert tree_visits==1 and comparison_visits>=1
            assert len(check_calls)==overlap_returns>=1
        if pc==IMPORT_MALLOC:
            malloc_calls+=1
        if pc==OWNER_ALLOC_RETURN:
            assert malloc_calls==1
            third_object=u.reg_read(UC_ARM64_REG_X0)
            assert third_object and third_object%16==0
            assert third_object not in (
                first_object_pointer,second_object_pointer,
                first_tree_pointer,second_tree_pointer,first_second_vector_pointer)
        if pc==STOP:
            reached_stop=True
            u.emu_stop()
    hook=uc.hook_add(UC_HOOK_CODE,observe)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=400)
    finally:
        uc.hook_del(hook)
    assert reached_stop and uc.reg_read(UC_ARM64_REG_PC)==STOP
    assert trace[0]==ENTRY and trace[-1]==STOP
    assert trace.count(LOOKUP_CALL)==trace.count(LOOKUP_ENTRY)==1
    assert tree_visits==1 and comparison_visits>=1
    assert len(check_calls)==overlap_returns>=1
    assert malloc_calls==1 and third_object is not None
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp-0x60
    assert uc.reg_read(UC_ARM64_REG_X19)==pimpl_pointer
    assert uc.reg_read(UC_ARM64_REG_X20)==c
    assert uc.reg_read(UC_ARM64_REG_X21)==2
    assert uc.reg_read(UC_ARM64_REG_X22)==third_object
    created=bytes(uc.mem_read(third_object,80))
    assert struct.unpack_from("<Q",created,0)[0]==c
    assert struct.unpack_from("<I",created,8)[0]==2
    assert created[12]==0
    assert struct.unpack_from("<Q",created,16)[0]==0
    assert struct.unpack_from("<Q",created,24)[0]==c
    assert struct.unpack_from("<Q",created,32)[0]==0
    assert struct.unpack_from("<I",created,40)[0]==2
    assert created[44:52]==b"\xff"*8
    assert struct.unpack_from("<3Q",created,56)==(0,0,0)
    assert bytes(uc.mem_read(pimpl_pointer,192))==pimpl_before
    assert bytes(uc.mem_read(first_tree_pointer,48))==first_tree_before
    assert bytes(uc.mem_read(second_tree_pointer,48))==second_tree_before
    assert bytes(uc.mem_read(first_object_pointer,80))==first80
    assert bytes(uc.mem_read(second_object_pointer,80))==second80
    assert bytes(uc.mem_read(owner,56))==owner_before
    assert bytes(uc.mem_read(first_second_vector_pointer,16))==two_vector_before
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==(
        first_object_pointer,second_object_pointer,0,0)
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert bytes(uc.mem_read(cost_owner,56))==cost_before
    assert bytes(uc.mem_read(loss_owner,16))==loss_before
    assert bytes(uc.mem_read(point_source,28))==point_before
    # Checkpoint464 is an independent, opt-in extension of this *verified*
    # pre-insertion boundary. The 463 receipt retains its boundary claims.
    third_tree_464=None
    if (os.environ.get("PHOTOSPHERE_FOURTH_CERES464")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES465")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES466")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES467")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES468")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES469")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES470")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES471")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES472")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES473")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES474")=="1"):
        source464=(Path(__file__).resolve().parents[1] /
                   "checkpoint464/live_third_parameter_tree_insert.py")
        spec464=spec_from_file_location("photosphere_third_tree_464",source464)
        assert spec464 and spec464.loader
        module464=module_from_spec(spec464)
        spec464.loader.exec_module(module464)
        third_tree_464=module464.source_original_third_parameter_tree_insert_464(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            original_four_parameter_pointer_bytes=original_four_parameter_pointer_bytes,
            first_object_pointer=first_object_pointer,
            second_object_pointer=second_object_pointer,
            third_object_pointer=third_object,
            first_tree_pointer=first_tree_pointer,
            second_tree_pointer=second_tree_pointer,
            first_second_vector_pointer=first_second_vector_pointer,
            parameter_result_buffer=parameter_result_buffer,
            cost_owner=cost_owner,loss_owner=loss_owner,point_source=point_source)
        assert third_tree_464["original_third_tree_source_lookup_return_executed"]
    return {
      "checkpoint":463,
      "original_source_464_third_tree_insert_probe":third_tree_464,
      "original_third_parameter_caller_advance_executed":True,
      "original_third_parameter_native_lookup_executed":True,
      "original_third_parameter_nonempty_two_node_tree_traversed":True,
      "original_third_parameter_original_overlap_helper_executed":True,
      "original_third_parameter_original_overlap_nonthrow_verified":True,
      "original_third_parameter_source_size_two":True,
      "original_third_parameter_original_80byte_allocator_BL_executed":True,
      "original_third_parameter_native_80byte_metadata_initialized":True,
      "original_third_parameter_native_80byte_object_pointer":hex(third_object),
      "original_third_parameter_native_80byte_object_sha256":hashlib.sha256(created).hexdigest(),
      "original_third_parameter_tree_count_still_two":True,
      "original_third_parameter_existing_two_tree_nodes_unchanged":True,
      "original_third_parameter_existing_two_80byte_objects_unchanged":True,
      "original_third_parameter_existing_two_owner_vector_unchanged":True,
      "original_third_parameter_native_result_array_two_pointers":True,
      "original_third_parameter_input_point_cost_loss_unchanged":True,
      "original_third_parameter_original_overlap_checked_pointers":[hex(x) for x in check_calls],
      "original_third_parameter_native_pc_trace":[hex(x) for x in trace],
      "original_third_parameter_native_caller_pc_trace":[hex(x) for x in caller_trace],
      "original_third_parameter_native_tree_insertion_stop_pc":hex(STOP),
      "original_third_parameter_native_tree_insertion_unexecuted":True,
      "original_fourth_parameter_lookup_unexecuted":True,
      "original_ceres_residual_registration_unexecuted":True,
      "original_ceres_optimizer_unexecuted":True,
    }
