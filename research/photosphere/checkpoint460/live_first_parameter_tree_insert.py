"""Checkpoint460: source-original first Ceres parameter RB-tree insertion and lookup return.

Continues exactly checkpoint459 at original 0x133ddc. Native 48-byte tree
node, original rebalance helper, vector allocation and caller return execute;
imported malloc remains host-mapped. Stops before caller 0x134858 executes.
"""
import hashlib,struct
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
 UC_ARM64_REG_PC,UC_ARM64_REG_SP,UC_ARM64_REG_X0,UC_ARM64_REG_X1,
 UC_ARM64_REG_X19,UC_ARM64_REG_X20,UC_ARM64_REG_X21,UC_ARM64_REG_X22,
 UC_ARM64_REG_X23,UC_ARM64_REG_X24,UC_ARM64_REG_X30,UC_ARM64_REG_W0,
)

START=0x133ddc
RB_ALLOC_BL=0x133e4c
ALLOC_IMPORT=0x3f19f4
RB_ALLOC_RETURN=0x133e50
ROOT_WRITE=0x133e60
REBALANCE_BL=0x133e84
REBALANCE_ENTRY=0x110170
REBALANCE_RET=0x11030c
REBALANCE_CALLER=0x133e88
VECTOR_ALLOC_BL=0x133ef8
VECTOR_ALLOC_RETURN=0x133efc
LOOKUP_RET=0x133f5c
CALLER_STOP=0x134858

PINS={
 START:("ldr","x8, [x23]"),
 0x133e28:("mov","x24, x23"),
 0x133e48:("mov","w0, #0x30"),
 RB_ALLOC_BL:("bl","#0x3f19f4"),
 ROOT_WRITE:("str","x0, [x24]"),
 REBALANCE_BL:("bl","#0x110170"),
 REBALANCE_ENTRY:("cmp","x1, x0"),
 0x110178:("strb","w8, [x1, #0x18]"),
 0x11017c:("b.eq","#0x11030c"),
 REBALANCE_RET:("ret",""),
 0x133e90:("str","x8, [x19, #0x40]"),
 VECTOR_ALLOC_BL:("bl","#0x3f19f4"),
 0x133f14:("str","x22, [x26], #8"),
 0x133f2c:("stp","x23, x26, [x19]"),
 0x133f30:("str","x24, [x19, #0x10]"),
 LOOKUP_RET:("ret",""),
}
EXPECTED=(
 [START,0x133de0,0x133e28,0x133e2c,0x133e30,0x133e34,
  0x133e48,RB_ALLOC_BL,ALLOC_IMPORT]
 +list(range(0x133e50,0x133e78,4))
 +[0x133e78,0x133e80,REBALANCE_BL,REBALANCE_ENTRY,
   0x110174,0x110178,0x11017c,REBALANCE_RET]
 +list(range(0x133e88,0x133ea8,4))
 +list(range(0x133eb4,0x133efc,4))
 +[ALLOC_IMPORT,0x133efc,0x133f00,
   0x133f08,0x133f0c,0x133f10,0x133f14,0x133f18,
   0x133f2c,0x133f30,0x133f34]
 +list(range(0x133f40,0x133f60,4))
 +[CALLER_STOP]
)

def source_original_first_parameter_tree_insert_460(
    vm,solver_sp,*,pimpl_pointer,parameter_pointer,parameter_object_pointer,
    parameter_size,cost_owner,loss_owner,point_source,
    original_four_parameter_pointer_bytes,first_parameter_result_buffer,
    second_461=False,second_insert_462=False,third_463=False):
    assert not third_463 or second_insert_462, "463 requires source two-node tree"
    assert not second_insert_462 or second_461, "462 requires 461 second node"
    uc=vm.uc
    sp=solver_sp-0xd0-0x60
    assert uc.reg_read(UC_ARM64_REG_PC)==START
    assert uc.reg_read(UC_ARM64_REG_SP)==sp
    assert uc.reg_read(UC_ARM64_REG_X19)==pimpl_pointer
    assert uc.reg_read(UC_ARM64_REG_X20)==parameter_pointer
    assert uc.reg_read(UC_ARM64_REG_X21)==parameter_size==4
    assert uc.reg_read(UC_ARM64_REG_X22)==parameter_object_pointer
    assert uc.reg_read(UC_ARM64_REG_X23)==pimpl_pointer+0x38
    assert struct.unpack("<Q",bytes(uc.mem_read(sp+0x10,8)))[0]==CALLER_STOP
    pimpl_before=bytes(uc.mem_read(pimpl_pointer,192))
    assert struct.unpack_from("<3Q",pimpl_before,0x30)==(pimpl_pointer+0x38,0,0)
    vector_owner=struct.unpack_from("<Q",pimpl_before,0x70)[0]
    assert vector_owner
    vector_before=bytes(uc.mem_read(vector_owner,56))
    assert vector_before[:24]==bytes(24)
    node80_before=bytes(uc.mem_read(parameter_object_pointer,80))
    assert struct.unpack_from("<Q",node80_before,0)[0]==parameter_pointer
    assert struct.unpack_from("<I",node80_before,8)[0]==4
    source_bytes=bytes(uc.mem_read(solver_sp+0x2b0,32))
    assert source_bytes==original_four_parameter_pointer_bytes
    assert bytes(uc.mem_read(first_parameter_result_buffer,32))==bytes(32)
    cost_before=bytes(uc.mem_read(cost_owner,56))
    loss_before=bytes(uc.mem_read(loss_owner,16))
    point_before=bytes(uc.mem_read(point_source,28))
    cs=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
    for pc,expected in PINS.items():
        instructions=list(cs.disasm(bytes(uc.mem_read(pc,4)),pc))
        assert len(instructions)==1 and (
            instructions[0].mnemonic,instructions[0].op_str)==expected,(
            "original first Ceres parameter RB-tree opcode mismatch",hex(pc),
            expected,[(i.mnemonic,i.op_str) for i in instructions])
    pcs=[]
    rb_node=None
    new_vector=None
    malloc_visits=0
    stop=False
    def trace(u,pc,size,_):
        nonlocal rb_node,new_vector,malloc_visits,stop
        pcs.append(pc)
        if len(pcs)>len(EXPECTED) or pc!=EXPECTED[len(pcs)-1]:
            u.emu_stop()
            raise AssertionError(("source-original first Ceres RB-tree native path changed",
                [hex(v) for v in pcs[-22:]],
                hex(EXPECTED[len(pcs)-1]) if len(pcs)<=len(EXPECTED) else "PC bound"))
        if pc==RB_ALLOC_BL:
            assert u.reg_read(UC_ARM64_REG_W0)==48
        if pc==ALLOC_IMPORT:
            # Existing allocator hook may already have replaced X0 with
            # the returned pointer. Size is pinned at the original BL.
            malloc_visits+=1
        if pc==RB_ALLOC_RETURN:
            rb_node=u.reg_read(UC_ARM64_REG_X0)
            assert rb_node and rb_node%16==0 and rb_node!=parameter_object_pointer
        if pc==ROOT_WRITE:
            assert u.reg_read(UC_ARM64_REG_X0)==rb_node
            assert u.reg_read(UC_ARM64_REG_X24)==pimpl_pointer+0x38
        if pc==REBALANCE_ENTRY:
            assert u.reg_read(UC_ARM64_REG_X0)==rb_node
            assert u.reg_read(UC_ARM64_REG_X1)==rb_node
            assert u.reg_read(UC_ARM64_REG_X30)==REBALANCE_CALLER
        if pc==REBALANCE_CALLER:
            assert bytes(uc.mem_read(rb_node+0x18,1))==b"\x01"
        if pc==VECTOR_ALLOC_BL:
            assert u.reg_read(UC_ARM64_REG_X0)==8
        if pc==VECTOR_ALLOC_RETURN:
            new_vector=u.reg_read(UC_ARM64_REG_X0)
            assert new_vector and new_vector%16==0
            assert new_vector not in (parameter_object_pointer,rb_node)
        if pc==LOOKUP_RET:
            assert u.reg_read(UC_ARM64_REG_X0)==parameter_object_pointer
            assert u.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0
        if pc==CALLER_STOP:
            stop=True
            u.emu_stop()
    hook=uc.hook_add(UC_HOOK_CODE,trace)
    try:
        uc.emu_start(START,vm.ns["RET"],timeout=5_000_000,count=320)
    finally:
        uc.hook_del(hook)
    assert stop and pcs==EXPECTED
    assert uc.reg_read(UC_ARM64_REG_PC)==CALLER_STOP
    assert uc.reg_read(UC_ARM64_REG_SP)==solver_sp-0xd0
    assert uc.reg_read(UC_ARM64_REG_X0)==parameter_object_pointer
    assert malloc_visits==2 and rb_node is not None and new_vector is not None
    assert struct.unpack("<2Q",bytes(uc.mem_read(rb_node,16)))==(0,0)
    assert struct.unpack("<Q",bytes(uc.mem_read(rb_node+16,8)))[0]==pimpl_pointer+0x38
    assert bytes(uc.mem_read(rb_node+24,1))==b"\x01"
    assert struct.unpack("<2Q",bytes(uc.mem_read(rb_node+32,16)))==(
        parameter_pointer,parameter_object_pointer)
    assert struct.unpack("<3Q",bytes(uc.mem_read(pimpl_pointer+0x30,24)))==(
        rb_node,rb_node,1)
    assert struct.unpack("<3Q",bytes(uc.mem_read(vector_owner,24)))==(
        new_vector,new_vector+8,new_vector+8)
    assert struct.unpack("<Q",bytes(uc.mem_read(new_vector,8)))[0]==parameter_object_pointer
    assert bytes(uc.mem_read(parameter_object_pointer,80))==node80_before
    expect_pimpl=bytearray(pimpl_before)
    struct.pack_into("<3Q",expect_pimpl,0x30,rb_node,rb_node,1)
    assert bytes(uc.mem_read(pimpl_pointer,192))==bytes(expect_pimpl)
    assert bytes(uc.mem_read(vector_owner+24,32))==vector_before[24:]
    assert bytes(uc.mem_read(first_parameter_result_buffer,32))==bytes(32)
    assert bytes(uc.mem_read(cost_owner,56))==cost_before
    assert bytes(uc.mem_read(loss_owner,16))==loss_before
    assert bytes(uc.mem_read(point_source,28))==point_before
    assert bytes(uc.mem_read(solver_sp+0x2b0,32))==source_bytes
    second_receipt_461=None
    if second_461:
        assert uc.reg_read(UC_ARM64_REG_PC)==CALLER_STOP
        pointer_words=struct.unpack("<4Q",original_four_parameter_pointer_bytes)
        source_461=(Path(__file__).resolve().parents[1] /
                    "checkpoint461/live_second_parameter_nonempty_tree.py")
        spec_461=spec_from_file_location("photosphere_second_parameter_461",source_461)
        assert spec_461 and spec_461.loader
        module_461=module_from_spec(spec_461)
        spec_461.loader.exec_module(module_461)
        second_receipt_461=module_461.source_original_second_parameter_owner_461(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            first_parameter_pointer=pointer_words[0],
            second_parameter_pointer=pointer_words[1],
            first_object_pointer=parameter_object_pointer,
            first_tree_node_pointer=rb_node,
            first_parameter_vector_pointer=new_vector,
            parameter_result_buffer=first_parameter_result_buffer,
            original_four_parameter_pointer_bytes=original_four_parameter_pointer_bytes,
            cost_owner=cost_owner,loss_owner=loss_owner,point_source=point_source,
            second_insert_462=second_insert_462,third_463=third_463)
        assert second_receipt_461["original_second_parameter_nonempty_tree_traversal_executed"]
        assert second_receipt_461["original_second_parameter_tree_insertion_unexecuted"]
    return {
      "checkpoint":460,
      "source_original_first_tree_48byte_malloc_BL_executed":True,
      "source_original_first_tree_native_rebalance_call_executed":True,
      "source_original_first_tree_native_rebalance_root_color_verified":True,
      "source_original_first_tree_root_and_header_source_written":True,
      "source_original_first_parameter_tree_count":1,
      "source_original_native_parameter_first_vector_malloc_BL_executed":True,
      "source_original_native_first_parameter_aux_vector_append_verified":True,
      "source_original_first_parameter_lookup_return_pc":hex(CALLER_STOP),
      "source_original_first_parameter_lookup_native_return_executed":True,
      "source_original_first_parameter_object_unchanged":True,
      "source_original_original_pimpl_tree_invariants_verified":True,
      "source_original_source_28byte_point_unchanged":True,
      "source_original_first_result_buffer_unchanged":True,
      "source_original_imported_allocator_host_substituted":True,
      "source_original_original_input_four_parameter_pointer_bytes_unchanged":True,
      "source_original_first_tree_node_pointer":hex(rb_node),
      "source_original_first_tree_node_sha256":hashlib.sha256(bytes(uc.mem_read(rb_node,48))).hexdigest(),
      "source_original_first_aux_parameter_vector_pointer":hex(new_vector),
      "source_original_first_aux_parameter_vector_sha256":hashlib.sha256(bytes(uc.mem_read(new_vector,8))).hexdigest(),
      "source_original_native_parameter_tree_source_pcs":[hex(pc) for pc in pcs],
      "source_original_second_parameter_lookup_unexecuted":True,
      "source_original_ceres_residual_registration_unexecuted":True,
      "source_original_ceres_optimizer_unexecuted":True,
      "source_original_461_second_parameter_probe":second_receipt_461,
      "source_original_462_second_tree_insert_probe":(
          second_receipt_461.get("original_source_462_second_tree_insert_probe")
          if second_receipt_461 is not None else None),
      "source_original_463_third_parameter_probe": (
          second_receipt_461.get("original_source_463_third_parameter_probe")
          if second_receipt_461 is not None else None),
    }
