"""Checkpoint464: native insertion of source-original third (size-two) Ceres parameter.

Starts at the exact checkpoint463 stop (0x133ddc) with a genuine two-node
source-created RB tree and a source-initialized third 80-byte owner. Executes
original ARM64 tree insertion, balancing, vector growth and lookup return.
Imported libc calls remain explicit VM host substitutes, not Bionic parity.
No ARM64 bytes, source camera or Ceres data are synthesized by this probe.
"""
import hashlib
import struct
import os
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_X0,
    UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X19,
    UC_ARM64_REG_X20, UC_ARM64_REG_X21, UC_ARM64_REG_X22,
    UC_ARM64_REG_X24, UC_ARM64_REG_X30, UC_ARM64_REG_W0,
)

ENTRY = 0x133ddc
RB_ALLOC_BL = 0x133e4c
MALLOC = 0x3f19f4
RB_ALLOC_RETURN = 0x133e50
CHILD_WRITE = 0x133e60
BALANCE_BL = 0x133e84
BALANCE_ENTRY = 0x110170
BALANCE_RETURN = 0x133e88
VECTOR_ALLOC_BL = 0x133ef8
VECTOR_ALLOC_RETURN = 0x133efc
VECTOR_COPY_BL = 0x133f28
MEMMOVE = 0x3fbb60
VECTOR_COPY_RETURN = 0x133f2c
VECTOR_FREE_BL = 0x133f3c
FREE = 0x3f1a98
VECTOR_FREE_RETURN = 0x133f40
LOOKUP_RETURN = 0x133f5c
CALLER_STOP = 0x134858

# All admitted instruction addresses are inside original source functions
# identified in prior source-backed checkpoints. No arbitrary return PC allowed.
ALLOWED = (set(range(ENTRY, LOOKUP_RETURN + 4, 4))
           | set(range(BALANCE_ENTRY, 0x110310, 4))
           | {MALLOC, MEMMOVE, FREE, CALLER_STOP})
PINS = {
    ENTRY: ("ldr", "x8, [x23]"),
    0x133e48: ("mov", "w0, #0x30"),
    RB_ALLOC_BL: ("bl", "#0x3f19f4"),
    CHILD_WRITE: ("str", "x0, [x24]"),
    BALANCE_BL: ("bl", "#0x110170"),
    BALANCE_ENTRY: ("cmp", "x1, x0"),
    0x133e90: ("str", "x8, [x19, #0x40]"),
    VECTOR_ALLOC_BL: ("bl", "#0x3f19f4"),
    0x133f14: ("str", "x22, [x26], #8"),
    VECTOR_COPY_BL: ("bl", "#0x3fbb60"),
    VECTOR_COPY_RETURN: ("stp", "x23, x26, [x19]"),
    0x133f30: ("str", "x24, [x19, #0x10]"),
    VECTOR_FREE_BL: ("bl", "#0x3f1a98"),
    LOOKUP_RETURN: ("ret", ""),
}

def source_original_third_parameter_tree_insert_464(
        vm, solver_sp, *, pimpl_pointer, original_four_parameter_pointer_bytes,
        first_object_pointer, second_object_pointer, third_object_pointer,
        first_tree_pointer, second_tree_pointer, first_second_vector_pointer,
        parameter_result_buffer, cost_owner, loss_owner, point_source):
    uc = vm.uc
    source = struct.unpack("<4Q", original_four_parameter_pointer_bytes)
    first_key, second_key, third_key, fourth_key = source
    caller_sp = solver_sp - 0xd0
    assert third_key == solver_sp + 0x4b0 and third_key < first_key < second_key
    assert fourth_key == solver_sp + 0x4a8
    assert uc.reg_read(UC_ARM64_REG_PC) == ENTRY
    assert uc.reg_read(UC_ARM64_REG_SP) == caller_sp - 0x60
    assert uc.reg_read(UC_ARM64_REG_X19) == pimpl_pointer
    assert uc.reg_read(UC_ARM64_REG_X20) == third_key
    assert uc.reg_read(UC_ARM64_REG_X21) == 2
    assert uc.reg_read(UC_ARM64_REG_X22) == third_object_pointer
    assert bytes(uc.mem_read(solver_sp+0x2b0, 32)) == original_four_parameter_pointer_bytes
    assert struct.unpack("<4Q", bytes(uc.mem_read(parameter_result_buffer, 32))) == (
        first_object_pointer, second_object_pointer, 0, 0)

    pimpl_before = bytes(uc.mem_read(pimpl_pointer, 192))
    assert struct.unpack_from("<3Q", pimpl_before, 0x30) == (
        first_tree_pointer, first_tree_pointer, 2)
    first_tree_before = bytes(uc.mem_read(first_tree_pointer, 48))
    second_tree_before = bytes(uc.mem_read(second_tree_pointer, 48))
    assert struct.unpack_from("<3Q", first_tree_before, 0) == (
        0, second_tree_pointer, pimpl_pointer+0x38)
    assert first_tree_before[24] == 1
    assert struct.unpack_from("<2Q", first_tree_before, 32) == (
        first_key, first_object_pointer)
    assert struct.unpack_from("<3Q", second_tree_before, 0) == (
        0, 0, first_tree_pointer)
    assert second_tree_before[24] == 0
    assert struct.unpack_from("<2Q", second_tree_before, 32) == (
        second_key, second_object_pointer)
    owner_pointer = struct.unpack_from("<Q", pimpl_before, 0x70)[0]
    assert owner_pointer
    owner_before = bytes(uc.mem_read(owner_pointer, 56))
    assert struct.unpack_from("<3Q", owner_before) == (
        first_second_vector_pointer, first_second_vector_pointer+16,
        first_second_vector_pointer+16)
    old_vector = bytes(uc.mem_read(first_second_vector_pointer, 16))
    assert struct.unpack("<2Q", old_vector) == (
        first_object_pointer, second_object_pointer)
    first80 = bytes(uc.mem_read(first_object_pointer, 80))
    second80 = bytes(uc.mem_read(second_object_pointer, 80))
    third80 = bytes(uc.mem_read(third_object_pointer, 80))
    assert struct.unpack_from("<QI", third80, 0) == (third_key, 2)
    cost_before = bytes(uc.mem_read(cost_owner, 56))
    loss_before = bytes(uc.mem_read(loss_owner, 16))
    point_before = bytes(uc.mem_read(point_source, 28))

    cs = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    for pc, pin in PINS.items():
        ins = list(cs.disasm(bytes(uc.mem_read(pc,4)), pc))
        assert len(ins)==1 and (ins[0].mnemonic,ins[0].op_str)==pin, (
            "checkpoint464 original opcode mismatch", hex(pc), pin,
            [(i.mnemonic,i.op_str) for i in ins])

    pcs = []
    balance_pcs = []
    third_node = None
    grown_vector = None
    malloc_count = 0
    memmove_seen = False
    free_seen = False
    child_written = False
    balanced = False
    reached = False
    def observe(u, pc, size, _):
        nonlocal third_node, grown_vector, malloc_count
        nonlocal memmove_seen, free_seen, child_written, balanced, reached
        pcs.append(pc)
        if len(pcs)>400 or pc not in ALLOWED:
            u.emu_stop()
            raise AssertionError(("checkpoint464 unverified original PC",hex(pc),
                                  [hex(p) for p in pcs[-25:]]))
        if pc == RB_ALLOC_BL:
            assert u.reg_read(UC_ARM64_REG_W0) == 48
        if pc == MALLOC:
            malloc_count += 1
            assert malloc_count <= 2
        if pc == RB_ALLOC_RETURN:
            assert malloc_count == 1
            third_node = u.reg_read(UC_ARM64_REG_X0)
            assert third_node and third_node%16 == 0
            assert third_node not in (first_tree_pointer, second_tree_pointer,
                                     first_object_pointer, second_object_pointer,
                                     third_object_pointer, first_second_vector_pointer)
        if pc == CHILD_WRITE:
            assert u.reg_read(UC_ARM64_REG_X0)==third_node
            assert u.reg_read(UC_ARM64_REG_X24)==first_tree_pointer, (
                "source third lower-key node must be inserted as root left child",
                hex(u.reg_read(UC_ARM64_REG_X24)))
            child_written = True
        if BALANCE_ENTRY <= pc <= 0x11030c:
            balance_pcs.append(pc)
        if pc == BALANCE_ENTRY:
            assert child_written
            assert u.reg_read(UC_ARM64_REG_X0)==first_tree_pointer
            assert u.reg_read(UC_ARM64_REG_X1)==third_node
            assert u.reg_read(UC_ARM64_REG_X30)==BALANCE_RETURN
        if pc == BALANCE_RETURN:
            balanced = True
            assert bytes(uc.mem_read(first_tree_pointer+24,1))==b"\x01"
            assert bytes(uc.mem_read(second_tree_pointer+24,1))==b"\x00"
            assert bytes(uc.mem_read(third_node+24,1))==b"\x00"
        if pc == VECTOR_ALLOC_BL:
            assert balanced and u.reg_read(UC_ARM64_REG_X0)==32, (
                "third Ceres parameter must double two-entry vector capacity")
        if pc == VECTOR_ALLOC_RETURN:
            assert malloc_count == 2
            grown_vector = u.reg_read(UC_ARM64_REG_X0)
            assert grown_vector and grown_vector%16 == 0
            assert grown_vector not in (first_second_vector_pointer,third_node,
                                         first_object_pointer,second_object_pointer,
                                         third_object_pointer)
        if pc == VECTOR_COPY_BL:
            assert u.reg_read(UC_ARM64_REG_X0)==grown_vector
            assert u.reg_read(UC_ARM64_REG_X1)==first_second_vector_pointer
            assert u.reg_read(UC_ARM64_REG_X2)==16
        if pc == MEMMOVE:
            memmove_seen = True
        if pc == VECTOR_COPY_RETURN:
            assert memmove_seen
            assert struct.unpack("<3Q",bytes(uc.mem_read(grown_vector,24))) == (
                first_object_pointer,second_object_pointer,third_object_pointer)
        if pc == VECTOR_FREE_BL:
            assert u.reg_read(UC_ARM64_REG_X0)==first_second_vector_pointer
        if pc == FREE:
            free_seen = True
        if pc == VECTOR_FREE_RETURN:
            assert free_seen
        if pc == LOOKUP_RETURN:
            assert u.reg_read(UC_ARM64_REG_X0)==third_object_pointer
            assert u.reg_read(UC_ARM64_REG_SP)==caller_sp
        if pc == CALLER_STOP:
            reached=True
            u.emu_stop()
    hook=uc.hook_add(UC_HOOK_CODE,observe)
    try:
        uc.emu_start(ENTRY,vm.ns["RET"],timeout=5_000_000,count=450)
    finally:
        uc.hook_del(hook)
    assert reached and pcs[0]==ENTRY and pcs[-1]==CALLER_STOP
    assert uc.reg_read(UC_ARM64_REG_PC)==CALLER_STOP
    assert uc.reg_read(UC_ARM64_REG_SP)==caller_sp
    assert uc.reg_read(UC_ARM64_REG_X0)==third_object_pointer
    assert malloc_count==2 and memmove_seen and free_seen
    assert child_written and balanced and third_node is not None and grown_vector is not None
    assert len(balance_pcs)>0 and balance_pcs[0]==BALANCE_ENTRY

    # The already-black root receives a red left child without rotation.
    # An unexpected original native rotation is a failure, not a modeled repair.
    assert struct.unpack("<3Q",bytes(uc.mem_read(first_tree_pointer,24))) == (
        third_node,second_tree_pointer,pimpl_pointer+0x38)
    assert bytes(uc.mem_read(first_tree_pointer+24,1))==b"\x01"
    assert struct.unpack("<3Q",bytes(uc.mem_read(third_node,24))) == (
        0,0,first_tree_pointer)
    assert bytes(uc.mem_read(third_node+24,1))==b"\x00"
    assert struct.unpack("<2Q",bytes(uc.mem_read(third_node+32,16))) == (
        third_key,third_object_pointer)
    assert bytes(uc.mem_read(second_tree_pointer,48))==second_tree_before
    root_expected=bytearray(first_tree_before)
    struct.pack_into("<Q",root_expected,0,third_node)
    assert bytes(uc.mem_read(first_tree_pointer,48))==bytes(root_expected)
    pimpl_expected=bytearray(pimpl_before)
    # Constructor initializes P+0x30 to the address of the root/header
    # sentinel (P+0x38). The source new-minimum path updates P+0x30;
    # P+0x38 still points to the black root, not the new red child.
    struct.pack_into("<Q",pimpl_expected,0x30,third_node)
    struct.pack_into("<Q",pimpl_expected,0x40,3)
    # Gather *all* post-return differences in one failure rather than
    # hiding the next source-native mismatch behind the first assertion.
    actual_pimpl=bytes(uc.mem_read(pimpl_pointer,192))
    actual_owner=bytes(uc.mem_read(owner_pointer,56))
    actual_grown=bytes(uc.mem_read(grown_vector,24))
    issues=[]
    if actual_pimpl!=bytes(pimpl_expected):
        changes=[
            {"offset":hex(i),
             "before":hex(pimpl_before[i]),
             "expected":hex(pimpl_expected[i]),
             "actual":hex(actual_pimpl[i])}
            for i in range(192) if actual_pimpl[i]!=pimpl_expected[i]]
        issues.append(("pimpl_native_bytes",changes,
                       [hex(x) for x in struct.unpack_from("<12Q",actual_pimpl)]))
    actual_vec_header=struct.unpack_from("<3Q",actual_owner)
    expected_vec_header=(grown_vector,grown_vector+24,grown_vector+32)
    if actual_vec_header!=expected_vec_header:
        issues.append(("vector_header",
                       [hex(x) for x in actual_vec_header],
                       [hex(x) for x in expected_vec_header]))
    if actual_owner[24:]!=owner_before[24:]:
        issues.append(("vector_owner_trailing_bytes",
                       actual_owner[24:].hex(),owner_before[24:].hex()))
    expected_vec=struct.pack("<3Q",first_object_pointer,
                             second_object_pointer,third_object_pointer)
    if actual_grown!=expected_vec:
        issues.append(("three_vector_entries",actual_grown.hex(),expected_vec.hex()))
    for label,pointer,expected in (
        ("first80",first_object_pointer,first80),
        ("second80",second_object_pointer,second80),
        ("third80",third_object_pointer,third80),
        ("parameter_inputs",solver_sp+0x2b0,original_four_parameter_pointer_bytes),
        ("result_buffer",parameter_result_buffer,struct.pack(
            "<4Q",first_object_pointer,second_object_pointer,0,0)),
        ("cost",cost_owner,cost_before),
        ("loss",loss_owner,loss_before),
        ("point",point_source,point_before)):
        actual=bytes(uc.mem_read(pointer,len(expected)))
        if actual!=expected:
            issues.append((label,actual.hex(),expected.hex()))
    assert not issues, ("checkpoint464 native state mismatches",issues)
    # Checkpoint465 resumes the native *returned* caller with the full
    # original 3-node tree. All 464 validations above still run first.
    fourth_465=None
    if (os.environ.get("PHOTOSPHERE_FOURTH_CERES465")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES466")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES467")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES468")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES469")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES470")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES471")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES472")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES473")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES474")=="1"):
        source465=(Path(__file__).resolve().parents[1]/
                   "checkpoint465/live_fourth_parameter_nonempty_three_tree.py")
        spec465=spec_from_file_location("photosphere_fourth_owner_465",source465)
        assert spec465 and spec465.loader
        module465=module_from_spec(spec465)
        spec465.loader.exec_module(module465)
        fourth_465=module465.source_original_fourth_parameter_owner_465(
            vm,solver_sp,pimpl_pointer=pimpl_pointer,
            original_four_parameter_pointer_bytes=original_four_parameter_pointer_bytes,
            first_object_pointer=first_object_pointer,
            second_object_pointer=second_object_pointer,
            third_object_pointer=third_object_pointer,
            first_tree_pointer=first_tree_pointer,
            second_tree_pointer=second_tree_pointer,
            third_tree_pointer=third_node,
            three_owner_vector_pointer=grown_vector,
            parameter_result_buffer=parameter_result_buffer,
            cost_owner=cost_owner,loss_owner=loss_owner,point_source=point_source)
        assert fourth_465["original_fourth_parameter_native_80byte_metadata_initialized"]
        assert fourth_465["original_fourth_parameter_native_insertion_stop_pc"]=="0x133ddc"
    return {
        "checkpoint":464,
        "original_source_465_fourth_parameter_probe":fourth_465,
        "original_third_tree_source_native_left_child_inserted":True,
        "original_third_tree_native_rebalance_helper_executed":True,
        "original_third_tree_root_black_two_red_children_verified":True,
        "original_third_tree_node_count":3,
        "original_third_tree_native_48byte_malloc_executed":True,
        "original_third_tree_32byte_vector_growth_source_executed":True,
        "original_third_tree_16byte_imported_memmove_host_substituted":True,
        "original_third_tree_old_vector_imported_free_host_substituted":True,
        "original_third_tree_source_lookup_return_executed":True,
        "original_third_tree_native_return_pc":hex(CALLER_STOP),
        "original_third_tree_three_80byte_objects_unchanged":True,
        "original_third_tree_four_parameter_pointer_words_unchanged":True,
        "original_third_tree_result_array_first_two_only":True,
        "original_third_tree_input_point_cost_loss_unchanged":True,
        "original_third_tree_node_pointer":hex(third_node),
        "original_third_tree_node_sha256":hashlib.sha256(bytes(uc.mem_read(third_node,48))).hexdigest(),
        "original_third_tree_owner_vector_pointer":hex(grown_vector),
        "original_third_tree_owner_vector_sha256":hashlib.sha256(bytes(uc.mem_read(grown_vector,24))).hexdigest(),
        "original_third_tree_source_native_pc_trace":[hex(x) for x in pcs],
        "original_third_tree_source_rebalance_pcs":[hex(x) for x in balance_pcs],
        "original_fourth_parameter_lookup_unexecuted":True,
        "original_ceres_residual_registration_unexecuted":True,
        "original_ceres_optimizer_unexecuted":True,
    }
