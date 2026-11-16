"""Checkpoint466: native fourth Ceres owner insertion into original red-black tree.

Continue the verified original 465 fourth owner at original PC 0x133ddc.
Execute source-original ARM64 insertion, original 0x110170 red-black
balancing helper, source owner-vector append, and lookup return to original
caller 0x134858 (stop before the caller instruction). No native ELF, PImpl,
tree, owner or camera bytes are synthesized by this probe.

The original source malloc import is the declared host VM allocator;
no Bionic parity is claimed. Tree recoloring is checked by actual memory
bytes produced by the original ARM64 helper, not Python-side mutations.
"""
import hashlib
import struct
import os
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_X0,
    UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X19,
    UC_ARM64_REG_X20, UC_ARM64_REG_X21, UC_ARM64_REG_X22,
    UC_ARM64_REG_X24, UC_ARM64_REG_X30, UC_ARM64_REG_W0,
)

ENTRY=0x133ddc
TREE_ALLOC_BL=0x133e4c
IMPORT_MALLOC=0x3f19f4
TREE_ALLOC_RETURN=0x133e50
CHILD_WRITE=0x133e60
BALANCE_BL=0x133e84
BALANCE_ENTRY=0x110170
BALANCE_RETURN=0x133e88
TREE_COUNT_WRITE=0x133e90
VECTOR_ALLOC_BL=0x133ef8
VECTOR_COPY_BL=0x133f28
VECTOR_FREE_BL=0x133f3c
VECTOR_APPEND=0x133f14
LOOKUP_RETURN=0x133f5c
CALLER_STOP=0x134858
IMPORT_MEMMOVE=0x3fbb60
IMPORT_FREE=0x3f1a98
ALLOWED=(set(range(ENTRY,LOOKUP_RETURN+4,4)) |
         set(range(BALANCE_ENTRY,0x1103b0,4)) |
         {IMPORT_MALLOC,CALLER_STOP})
PINS={
    ENTRY:("ldr","x8, [x23]"),
    0x133e48:("mov","w0, #0x30"),
    TREE_ALLOC_BL:("bl","#0x3f19f4"),
    CHILD_WRITE:("str","x0, [x24]"),
    BALANCE_BL:("bl","#0x110170"),
    BALANCE_ENTRY:("cmp","x1, x0"),
    TREE_COUNT_WRITE:("str","x8, [x19, #0x40]"),
    VECTOR_ALLOC_BL:("bl","#0x3f19f4"),
    VECTOR_COPY_BL:("bl","#0x3fbb60"),
    VECTOR_FREE_BL:("bl","#0x3f1a98"),
    LOOKUP_RETURN:("ret",""),
}

def source_original_fourth_parameter_tree_insert_466(
        vm,solver_sp,*,pimpl_pointer,
        original_four_parameter_pointer_bytes,
        first_object_pointer,second_object_pointer,
        third_object_pointer,fourth_object_pointer,
        first_tree_pointer,second_tree_pointer,third_tree_pointer,
        three_owner_vector_pointer,parameter_result_buffer,
        cost_owner,loss_owner,point_source):
    uc=vm.uc
    caller_sp=solver_sp-0xd0
    a,b,c,d=struct.unpack("<4Q",original_four_parameter_pointer_bytes)
    assert d+8==c and c+16<=a<b
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp-0x60
    assert uc.reg_read(UC_ARM64_REG_X19)==pimpl_pointer
    assert uc.reg_read(UC_ARM64_REG_X20)==d
    assert uc.reg_read(UC_ARM64_REG_X21)==1
    assert uc.reg_read(UC_ARM64_REG_X22)==fourth_object_pointer
    assert struct.unpack("<Q",bytes(uc.mem_read(caller_sp-0x60+0x10,8)))[0]==CALLER_STOP
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==(
        first_object_pointer,second_object_pointer,third_object_pointer,0)

    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    assert struct.unpack_from("<3Q",pimpl_before,0x30)==(
        third_tree_pointer,first_tree_pointer,3)
    root_before=bytes(uc.mem_read(first_tree_pointer,48))
    right_before=bytes(uc.mem_read(second_tree_pointer,48))
    left_before=bytes(uc.mem_read(third_tree_pointer,48))
    assert struct.unpack_from("<3Q",root_before)==(
        third_tree_pointer,second_tree_pointer,pimpl_pointer+0x38)
    assert root_before[24]==1 and right_before[24]==left_before[24]==0
    assert struct.unpack_from("<3Q",right_before)==(0,0,first_tree_pointer)
    assert struct.unpack_from("<3Q",left_before)==(0,0,first_tree_pointer)
    assert struct.unpack_from("<2Q",root_before,32)==(a,first_object_pointer)
    assert struct.unpack_from("<2Q",right_before,32)==(b,second_object_pointer)
    assert struct.unpack_from("<2Q",left_before,32)==(c,third_object_pointer)

    owners=(first_object_pointer,second_object_pointer,
            third_object_pointer,fourth_object_pointer)
    owner_before=[bytes(uc.mem_read(p,80)) for p in owners]
    assert [struct.unpack_from("<QI",x,0) for x in owner_before]==[
        (a,4),(b,4),(c,2),(d,1)]
    vector_owner=struct.unpack_from("<Q",pimpl_before,0x70)[0]
    assert vector_owner
    aux_before=bytes(uc.mem_read(vector_owner,56))
    assert struct.unpack_from("<3Q",aux_before)==(
        three_owner_vector_pointer,three_owner_vector_pointer+24,
        three_owner_vector_pointer+32)
    vector_before=bytes(uc.mem_read(three_owner_vector_pointer,32))
    assert struct.unpack_from("<3Q",vector_before)==owners[:3]
    cost_before=bytes(uc.mem_read(cost_owner,56))
    loss_before=bytes(uc.mem_read(loss_owner,16))
    point_before=bytes(uc.mem_read(point_source,28))

    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,pin in PINS.items():
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==pin,(
            "checkpoint466 original ARM64 opcode pin differs",hex(pc),pin,
            [(i.mnemonic,i.op_str) for i in ins])

    pcs=[]
    balance_pcs=[]
    new_tree=None
    malloc_count=0
    child_written=False
    balance_returned=False
    reached=False
    def observe(u,pc,size,_):
        nonlocal new_tree,malloc_count,child_written,balance_returned,reached
        pcs.append(pc)
        if len(pcs)>480 or pc not in ALLOWED:
            u.emu_stop()
            raise AssertionError(("checkpoint466 unexpected original ARM64 PC",
                                  hex(pc),[hex(x) for x in pcs[-28:]]))
        if pc==TREE_ALLOC_BL:
            assert u.reg_read(UC_ARM64_REG_W0)==48
        if pc==IMPORT_MALLOC:
            malloc_count+=1
            assert malloc_count==1,(
                "checkpoint466 fourth owner should append to 4-entry capacity")
        if pc==TREE_ALLOC_RETURN:
            assert malloc_count==1
            new_tree=u.reg_read(UC_ARM64_REG_X0)
            assert new_tree and new_tree%16==0
            assert new_tree not in (first_tree_pointer,second_tree_pointer,
                    third_tree_pointer,three_owner_vector_pointer,*owners)
        if pc==CHILD_WRITE:
            assert new_tree and u.reg_read(UC_ARM64_REG_X0)==new_tree
            assert u.reg_read(UC_ARM64_REG_X24)==third_tree_pointer,(
                "new minimum parameter must insert as third node's left child",
                hex(u.reg_read(UC_ARM64_REG_X24)))
            child_written=True
        if BALANCE_ENTRY<=pc<0x1103b0:
            balance_pcs.append(pc)
        if pc==BALANCE_ENTRY:
            assert child_written
            assert u.reg_read(UC_ARM64_REG_X0)==first_tree_pointer
            assert u.reg_read(UC_ARM64_REG_X1)==new_tree
            assert u.reg_read(UC_ARM64_REG_X30)==BALANCE_RETURN
        if pc==BALANCE_RETURN:
            assert balance_pcs and balance_pcs[0]==BALANCE_ENTRY
            balance_returned=True
        if pc in (VECTOR_ALLOC_BL,VECTOR_COPY_BL,VECTOR_FREE_BL,
                  IMPORT_MEMMOVE,IMPORT_FREE):
            u.emu_stop()
            raise AssertionError(("unexpected fourth-owner vector capacity growth/import",
                                  hex(pc),[hex(x) for x in pcs[-22:]]))
        if pc==LOOKUP_RETURN:
            assert u.reg_read(UC_ARM64_REG_X0)==fourth_object_pointer
            assert u.reg_read(UC_ARM64_REG_SP)==caller_sp
        if pc==CALLER_STOP:
            reached=True
            u.emu_stop()
    hook=uc.hook_add(UC_HOOK_CODE,observe)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=500)
    finally:
        uc.hook_del(hook)
    assert reached and pcs[0]==ENTRY and pcs[-1]==CALLER_STOP
    assert uc.reg_read(UC_ARM64_REG_PC)==CALLER_STOP
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    assert uc.reg_read(UC_ARM64_REG_X0)==fourth_object_pointer
    assert malloc_count==1 and child_written and balance_returned and new_tree

    # The original source is responsible for every map, color and vector write.
    # Expected red-parent/red-uncle case: recolor both children black, retain
    # black root, insert red left child of the former third (left) node.
    actual_root=bytes(uc.mem_read(first_tree_pointer,48))
    actual_right=bytes(uc.mem_read(second_tree_pointer,48))
    actual_left=bytes(uc.mem_read(third_tree_pointer,48))
    actual_new=bytes(uc.mem_read(new_tree,48))
    root_expected=bytearray(root_before)
    right_expected=bytearray(right_before)
    left_expected=bytearray(left_before)
    left_expected[24]=1
    right_expected[24]=1
    struct.pack_into("<Q",left_expected,0,new_tree)
    assert actual_root==bytes(root_expected),(
        "native root unexpectedly rotated or changed",actual_root.hex(),bytes(root_expected).hex())
    assert actual_right==bytes(right_expected),(
        "native right recolor differs",actual_right.hex(),bytes(right_expected).hex())
    assert actual_left==bytes(left_expected),(
        "native left recolor/child link differs",actual_left.hex(),bytes(left_expected).hex())
    assert struct.unpack_from("<3Q",actual_new,0)==(0,0,third_tree_pointer)
    assert actual_new[24]==0
    assert struct.unpack_from("<2Q",actual_new,32)==(d,fourth_object_pointer)
    assert actual_root[24]==actual_left[24]==actual_right[24]==1
    assert actual_new[24]==0

    pimpl_expected=bytearray(pimpl_before)
    struct.pack_into("<Q",pimpl_expected,0x30,new_tree)
    struct.pack_into("<Q",pimpl_expected,0x40,4)
    actual_pimpl=bytes(uc.mem_read(pimpl_pointer,192))
    if actual_pimpl!=bytes(pimpl_expected):
        changes=[(hex(i),hex(pimpl_before[i]),hex(pimpl_expected[i]),
                  hex(actual_pimpl[i])) for i in range(192)
                 if actual_pimpl[i]!=pimpl_expected[i]]
        raise AssertionError(("checkpoint466 original PImpl changed outside leftmost/count",
                              changes))
    expected_aux=bytearray(aux_before)
    struct.pack_into("<Q",expected_aux,8,three_owner_vector_pointer+32)
    assert bytes(uc.mem_read(vector_owner,56))==bytes(expected_aux)
    expected_vector=struct.pack("<4Q",*owners)
    assert bytes(uc.mem_read(three_owner_vector_pointer,32))==expected_vector
    for p,expected in zip(owners,owner_before):
        assert bytes(uc.mem_read(p,80))==expected
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==(
        first_object_pointer,second_object_pointer,third_object_pointer,0)
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert bytes(uc.mem_read(cost_owner,56))==cost_before
    assert bytes(uc.mem_read(loss_owner,16))==loss_before
    assert bytes(uc.mem_read(point_source,28))==point_before

    # Checkpoint467 independently resumes exactly after all 466 native
    # post-return invariants above. The historical 466 boundary remains
    # a pre-caller result array with only three owner pointers.
    caller_467=None
    if (os.environ.get("PHOTOSPHERE_FOURTH_CERES467")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES468")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES469")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES470")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES471")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES472")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES473")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES474")=="1"):
        path467=(Path(__file__).resolve().parents[1]/
                 "checkpoint467/live_fourth_parameter_caller_completion.py")
        spec467=spec_from_file_location("photosphere_ceres_fourth_caller_467",path467)
        assert spec467 and spec467.loader
        module467=module_from_spec(spec467)
        spec467.loader.exec_module(module467)
        caller_467=module467.source_original_fourth_parameter_caller_completion_467(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            original_four_parameter_pointer_bytes=original_four_parameter_pointer_bytes,
            first_object_pointer=first_object_pointer,
            second_object_pointer=second_object_pointer,
            third_object_pointer=third_object_pointer,
            fourth_object_pointer=fourth_object_pointer,
            first_tree_pointer=first_tree_pointer,
            second_tree_pointer=second_tree_pointer,
            third_tree_pointer=third_tree_pointer,
            fourth_tree_pointer=new_tree,
            three_owner_vector_pointer=three_owner_vector_pointer,
            parameter_result_buffer=parameter_result_buffer,
            cost_owner=cost_owner,loss_owner=loss_owner,point_source=point_source)
        assert caller_467["original_four_parameter_result_array_all_four_owners"]
        assert caller_467["original_next_native_call_not_executed"]
    return {
        "checkpoint":466,
        "original_source_467_fourth_caller_completion_probe":caller_467,
        "original_fourth_tree_source_native_48byte_allocation_executed":True,
        "original_fourth_tree_source_native_left_child_inserted":True,
        "original_fourth_tree_native_rebalance_helper_executed":True,
        "original_fourth_tree_red_uncle_recolor_verified":True,
        "original_fourth_tree_root_remains_black":True,
        "original_fourth_tree_node_count":4,
        "original_fourth_tree_source_native_4entry_vector_append_verified":True,
        "original_fourth_tree_no_vector_reallocation":True,
        "original_fourth_tree_native_lookup_return_executed":True,
        "original_fourth_tree_original_caller_stop_pc":hex(CALLER_STOP),
        "original_fourth_tree_all_four_80byte_objects_unchanged":True,
        "original_fourth_tree_source_parameters_point_cost_loss_unchanged":True,
        "original_fourth_tree_result_array_first_three_only":True,
        "original_fourth_tree_new_node_pointer":hex(new_tree),
        "original_fourth_tree_new_node_sha256":hashlib.sha256(actual_new).hexdigest(),
        "original_fourth_tree_owner_vector_sha256":hashlib.sha256(expected_vector).hexdigest(),
        "original_fourth_tree_source_native_pc_trace":[hex(x) for x in pcs],
        "original_fourth_tree_native_rebalance_pcs":[hex(x) for x in balance_pcs],
        "original_ceres_residual_registration_unexecuted":True,
        "original_ceres_optimizer_unexecuted":True,
    }
