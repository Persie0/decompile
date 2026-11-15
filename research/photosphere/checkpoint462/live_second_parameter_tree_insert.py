"""Checkpoint462: original second Ceres parameter insertion, rebalance and vector reallocation.

Resume verified checkpoint461 at original 0x133ddc with first source-owned
80-byte parameter object, first 48-byte red-black map node, native one-element
auxiliary vector and second original source-initialized 80-byte parameter
object. Execute original ARM64 second tree insertion, real balancing helper
and std::vector growth/memmove/free. Stop at original caller 0x134858
BEFORE that caller instruction executes. Imported malloc/memmove/free use
existing explicitly declared host VM services (not Android Bionic parity).
"""
import hashlib,struct
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
 UC_ARM64_REG_PC,UC_ARM64_REG_SP,UC_ARM64_REG_X0,UC_ARM64_REG_X1,
 UC_ARM64_REG_X2,UC_ARM64_REG_W0,UC_ARM64_REG_X19,UC_ARM64_REG_X20,
 UC_ARM64_REG_X21,UC_ARM64_REG_X22,UC_ARM64_REG_X23,UC_ARM64_REG_X24,
 UC_ARM64_REG_X30,
)
ENTRY=0x133ddc
SECOND_MAP_ALLOC_BL=0x133e4c
MALLOC_IMPORT=0x3f19f4
SECOND_MAP_ALLOC_RETURN=0x133e50
RIGHT_CHILD_WRITE=0x133e60
REBALANCE_BL=0x133e84
REBALANCE_ENTRY=0x110170
REBALANCE_RET=0x11030c
REBALANCE_CALLER_RETURN=0x133e88
VECTOR_GROW_ALLOC_BL=0x133ef8
VECTOR_GROW_RETURN=0x133efc
VECTOR_COPY_BL=0x133f28
MEMMOVE_IMPORT=0x3fbb60
VECTOR_COPY_RETURN=0x133f2c
VECTOR_OLD_FREE_BL=0x133f3c
FREE_IMPORT=0x3f1a98
VECTOR_FREE_RETURN=0x133f40
LOOKUP_RET=0x133f5c
CALLER_STOP=0x134858
PINS={
 ENTRY:("ldr","x8, [x23]"),
 0x133de4:("add","x24, x19, #0x38"),
 0x133e08:("b.hs","#0x133e18"),
 0x133e10:("ldr","x9, [x24, #8]!"),
 0x133e18:("mov","x23, x8"),
 0x133e48:("mov","w0, #0x30"),
 SECOND_MAP_ALLOC_BL:("bl","#0x3f19f4"),
 RIGHT_CHILD_WRITE:("str","x0, [x24]"),
 REBALANCE_BL:("bl","#0x110170"),
 REBALANCE_ENTRY:("cmp","x1, x0"),
 0x11017c:("b.eq","#0x11030c"),
 0x110180:("mov","w10, #1"),
 0x110184:("b","#0x1101a4"),
 0x1101a4:("ldr","x9, [x1, #0x10]"),
 0x1101ac:("cbnz","w8, #0x11030c"),
 REBALANCE_RET:("ret",""),
 0x133e90:("str","x8, [x19, #0x40]"),
 VECTOR_GROW_ALLOC_BL:("bl","#0x3f19f4"),
 0x133f14:("str","x22, [x26], #8"),
 VECTOR_COPY_BL:("bl","#0x3fbb60"),
 0x133f2c:("stp","x23, x26, [x19]"),
 0x133f30:("str","x24, [x19, #0x10]"),
 VECTOR_OLD_FREE_BL:("bl","#0x3f1a98"),
 LOOKUP_RET:("ret",""),
}
EXPECTED=(
 [ENTRY,0x133de0,0x133de4,0x133de8,0x133dfc,
  0x133e00,0x133e04,0x133e08,0x133e0c,0x133e10,
  0x133e14,0x133e18,0x133e1c,0x133e20,0x133e24,
  0x133e48,SECOND_MAP_ALLOC_BL,MALLOC_IMPORT]
 +list(range(0x133e50,0x133e70,4))
 +[0x133e7c,0x133e80,REBALANCE_BL,REBALANCE_ENTRY,
   0x110174,0x110178,0x11017c,0x110180,0x110184,
   0x1101a4,0x1101a8,0x1101ac,REBALANCE_RET]
 +list(range(0x133e88,0x133ea8,4))
 +list(range(0x133eb4,0x133efc,4))
 +[MALLOC_IMPORT,0x133efc,0x133f00,0x133f08,0x133f0c,
   0x133f10,0x133f14,0x133f18,0x133f1c,0x133f20,
   0x133f24,VECTOR_COPY_BL,MEMMOVE_IMPORT,
   VECTOR_COPY_RETURN,0x133f30,0x133f34,0x133f38,
   VECTOR_OLD_FREE_BL,FREE_IMPORT]
 +list(range(0x133f40,0x133f60,4))
 +[CALLER_STOP]
)
def source_original_second_parameter_tree_insert_462(
      vm,solver_sp,*,pimpl_pointer,first_parameter_pointer,
      second_parameter_pointer,first_object_pointer,second_object_pointer,
      first_tree_pointer,first_vector_pointer,parameter_result_buffer,
      original_four_parameter_pointer_bytes,cost_owner,loss_owner,point_source,
      third_463=False):
    uc=vm.uc
    caller_sp=solver_sp-0xd0
    assert uc.reg_read(UC_ARM64_REG_PC)==ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp-0x60
    assert uc.reg_read(UC_ARM64_REG_X19)==pimpl_pointer
    assert uc.reg_read(UC_ARM64_REG_X20)==second_parameter_pointer
    assert uc.reg_read(UC_ARM64_REG_X21)==4
    assert uc.reg_read(UC_ARM64_REG_X22)==second_object_pointer
    assert uc.reg_read(UC_ARM64_REG_X23)==pimpl_pointer+0x38
    assert struct.unpack("<Q",bytes(uc.mem_read(caller_sp-0x60+0x10,8)))[0]==CALLER_STOP
    assert second_parameter_pointer>first_parameter_pointer
    assert second_parameter_pointer>=first_parameter_pointer+32
    original_ptrs=struct.unpack("<4Q",original_four_parameter_pointer_bytes)
    assert original_ptrs[:2]==(first_parameter_pointer,second_parameter_pointer)
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==(
        first_object_pointer,0,0,0)
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    assert struct.unpack_from("<3Q",pimpl_before,0x30)==(
        first_tree_pointer,first_tree_pointer,1)
    first_tree_before=bytes(uc.mem_read(first_tree_pointer,48))
    assert struct.unpack_from("<2Q",first_tree_before,0)==(0,0)
    assert first_tree_before[24]==1
    assert struct.unpack_from("<2Q",first_tree_before,32)==(
        first_parameter_pointer,first_object_pointer)
    first80_before=bytes(uc.mem_read(first_object_pointer,80))
    second80_before=bytes(uc.mem_read(second_object_pointer,80))
    assert struct.unpack_from("<Q",second80_before,0)[0]==second_parameter_pointer
    assert struct.unpack_from("<I",second80_before,8)[0]==4
    assert struct.unpack_from("<I",second80_before,40)[0]==1
    vector_owner=struct.unpack_from("<Q",pimpl_before,0x70)[0]
    assert vector_owner
    owner_before=bytes(uc.mem_read(vector_owner,56))
    assert struct.unpack_from("<3Q",owner_before,0)==(
        first_vector_pointer,first_vector_pointer+8,first_vector_pointer+8)
    first_vector_before=bytes(uc.mem_read(first_vector_pointer,8))
    assert struct.unpack("<Q",first_vector_before)[0]==first_object_pointer
    cost_before=bytes(uc.mem_read(cost_owner,56))
    loss_before=bytes(uc.mem_read(loss_owner,16))
    point_before=bytes(uc.mem_read(point_source,28))
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,pin in PINS.items():
        ins=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==pin,(
            "source-original 462 opcode mismatch",hex(pc),pin,
            [(i.mnemonic,i.op_str) for i in ins])
    trace=[]
    second_tree=None
    second_vector=None
    malloc_calls=0
    copy_called=False
    free_called=False
    reached=False
    def observe(u,pc,size,_):
        nonlocal second_tree,second_vector,malloc_calls,copy_called,free_called,reached
        trace.append(pc)
        if len(trace)>len(EXPECTED) or pc!=EXPECTED[len(trace)-1]:
            u.emu_stop()
            raise AssertionError(("original 462 second Ceres tree path diverged",
                [hex(p) for p in trace[-20:]],
                hex(EXPECTED[len(trace)-1]) if len(trace)<=len(EXPECTED) else "length"))
        if pc==SECOND_MAP_ALLOC_BL:
            assert u.reg_read(UC_ARM64_REG_W0)==48
        if pc==MALLOC_IMPORT:
            malloc_calls+=1
            assert malloc_calls<=2
        if pc==SECOND_MAP_ALLOC_RETURN:
            second_tree=u.reg_read(UC_ARM64_REG_X0)
            assert second_tree and second_tree%16==0
            assert second_tree not in (first_tree_pointer,first_object_pointer,second_object_pointer)
        if pc==RIGHT_CHILD_WRITE:
            assert u.reg_read(UC_ARM64_REG_X24)==first_tree_pointer+8
            assert u.reg_read(UC_ARM64_REG_X0)==second_tree
        if pc==REBALANCE_ENTRY:
            assert u.reg_read(UC_ARM64_REG_X0)==first_tree_pointer
            assert u.reg_read(UC_ARM64_REG_X1)==second_tree
            assert u.reg_read(UC_ARM64_REG_X30)==REBALANCE_CALLER_RETURN
        if pc==0x1101ac:
            assert bytes(uc.mem_read(first_tree_pointer+24,1))==b"\x01"
            assert bytes(uc.mem_read(second_tree+24,1))==b"\x00"
        if pc==REBALANCE_CALLER_RETURN:
            assert bytes(uc.mem_read(second_tree+24,1))==b"\x00"
        if pc==VECTOR_GROW_ALLOC_BL:
            assert u.reg_read(UC_ARM64_REG_X0)==16
        if pc==VECTOR_GROW_RETURN:
            second_vector=u.reg_read(UC_ARM64_REG_X0)
            assert second_vector and second_vector%16==0
            assert second_vector not in (first_vector_pointer,second_tree,second_object_pointer)
        if pc==VECTOR_COPY_BL:
            assert u.reg_read(UC_ARM64_REG_X0)==second_vector
            assert u.reg_read(UC_ARM64_REG_X1)==first_vector_pointer
            assert u.reg_read(UC_ARM64_REG_X2)==8
        if pc==MEMMOVE_IMPORT:
            # Imported copy service may run before this observer.
            copy_called=True
        if pc==VECTOR_COPY_RETURN:
            assert copy_called
            assert struct.unpack("<2Q",bytes(uc.mem_read(second_vector,16)))==(
                first_object_pointer,second_object_pointer)
        if pc==VECTOR_OLD_FREE_BL:
            assert u.reg_read(UC_ARM64_REG_X0)==first_vector_pointer
        if pc==FREE_IMPORT:
            free_called=True
        if pc==VECTOR_FREE_RETURN:
            assert free_called
        if pc==LOOKUP_RET:
            assert u.reg_read(UC_ARM64_REG_X0)==second_object_pointer
            assert u.reg_read(UC_ARM64_REG_SP)==caller_sp
        if pc==CALLER_STOP:
            reached=True
            u.emu_stop()
    hook=uc.hook_add(UC_HOOK_CODE,observe)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=350)
    finally:
        uc.hook_del(hook)
    assert reached and uc.reg_read(UC_ARM64_REG_PC)==CALLER_STOP
    assert trace==EXPECTED
    assert uc.reg_read(UC_ARM64_REG_X0)==second_object_pointer
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    assert malloc_calls==2 and copy_called and free_called
    assert second_tree is not None and second_vector is not None
    assert struct.unpack("<3Q",bytes(uc.mem_read(second_tree,24)))==(
        0,0,first_tree_pointer)
    assert bytes(uc.mem_read(second_tree+24,1))==b"\x00"
    assert struct.unpack("<2Q",bytes(uc.mem_read(second_tree+32,16)))==(
        second_parameter_pointer,second_object_pointer)
    assert struct.unpack("<2Q",bytes(uc.mem_read(first_tree_pointer,16)))==(
        0,second_tree)
    first_tree_expected=bytearray(first_tree_before)
    struct.pack_into("<Q",first_tree_expected,8,second_tree)
    assert bytes(uc.mem_read(first_tree_pointer,48))==bytes(first_tree_expected)
    assert struct.unpack("<3Q",bytes(uc.mem_read(pimpl_pointer+0x30,24)))==(
        first_tree_pointer,first_tree_pointer,2)
    pimpl_expected=bytearray(pimpl_before)
    struct.pack_into("<Q",pimpl_expected,0x40,2)
    assert bytes(uc.mem_read(pimpl_pointer,192))==bytes(pimpl_expected)
    assert struct.unpack("<3Q",bytes(uc.mem_read(vector_owner,24)))==(
        second_vector,second_vector+16,second_vector+16)
    assert bytes(uc.mem_read(vector_owner+24,32))==owner_before[24:]
    assert struct.unpack("<2Q",bytes(uc.mem_read(second_vector,16)))==(
        first_object_pointer,second_object_pointer)
    assert bytes(uc.mem_read(first_object_pointer,80))==first80_before
    assert bytes(uc.mem_read(second_object_pointer,80))==second80_before
    assert struct.unpack("<4Q",bytes(uc.mem_read(parameter_result_buffer,32)))==(
        first_object_pointer,0,0,0)
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==original_four_parameter_pointer_bytes
    assert bytes(uc.mem_read(cost_owner,56))==cost_before
    assert bytes(uc.mem_read(loss_owner,16))==loss_before
    assert bytes(uc.mem_read(point_source,28))==point_before
    third_receipt_463=None
    if third_463:
        assert uc.reg_read(UC_ARM64_REG_PC)==CALLER_STOP
        source463=(Path(__file__).resolve().parents[1] /
                   "checkpoint463/live_third_parameter_nonempty_two_tree.py")
        spec463=spec_from_file_location("photosphere_third_native_463",source463)
        assert spec463 and spec463.loader
        module463=module_from_spec(spec463)
        spec463.loader.exec_module(module463)
        third_receipt_463=module463.source_original_third_parameter_owner_463(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            original_four_parameter_pointer_bytes=original_four_parameter_pointer_bytes,
            first_object_pointer=first_object_pointer,
            second_object_pointer=second_object_pointer,
            first_tree_pointer=first_tree_pointer,
            second_tree_pointer=second_tree,
            first_second_vector_pointer=second_vector,
            parameter_result_buffer=parameter_result_buffer,
            cost_owner=cost_owner,loss_owner=loss_owner,point_source=point_source)
        assert third_receipt_463["original_third_parameter_native_80byte_metadata_initialized"]
        assert third_receipt_463["original_third_parameter_native_tree_insertion_stop_pc"]=="0x133ddc"
    return {
      "checkpoint":462,
      "original_second_tree_source_native_48byte_allocation_executed":True,
      "original_second_tree_source_native_right_child_inserted":True,
      "original_second_tree_native_rebalance_helper_executed":True,
      "original_second_tree_root_black_child_red_verified":True,
      "original_second_tree_node_count":2,
      "original_second_tree_16byte_vector_growth_source_executed":True,
      "original_second_tree_8byte_imported_memmove_host_substituted":True,
      "original_second_tree_old_vector_imported_free_host_substituted":True,
      "original_second_tree_auxiliary_parameter_vector_two_owners_verified":True,
      "original_second_tree_source_original_lookup_native_return_executed":True,
      "original_second_tree_native_return_pc":hex(CALLER_STOP),
      "original_second_tree_first_and_second_80byte_objects_unchanged":True,
      "original_second_tree_first_observation_cost_loss_unchanged":True,
      "original_second_tree_four_parameter_pointer_words_unchanged":True,
      "original_second_tree_32byte_result_array_first_only":True,
      "original_second_tree_48byte_node_pointer":hex(second_tree),
      "original_second_tree_48byte_node_sha256":hashlib.sha256(bytes(uc.mem_read(second_tree,48))).hexdigest(),
      "original_second_tree_16byte_aux_vector_pointer":hex(second_vector),
      "original_second_tree_16byte_aux_vector_sha256":hashlib.sha256(bytes(uc.mem_read(second_vector,16))).hexdigest(),
      "original_second_tree_native_pc_trace":[hex(p) for p in trace],
      "original_third_parameter_lookup_unexecuted":True,
      "original_ceres_residual_registration_unexecuted":True,
      "original_ceres_optimizer_unexecuted":True,
      "original_source_463_third_parameter_probe":third_receipt_463,
    }
