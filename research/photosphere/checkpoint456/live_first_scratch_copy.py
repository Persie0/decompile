"""Checkpoint456 original Ceres first-parameter scratch allocation and copy.

Resume the exact original 455 source-native four-image VM at 0x13478c.
Execute the genuine ARM64 caller's 32-byte allocator BL and original
memmove BL, whose imported body is served by the existing declared VM
host copy shim. Stop BEFORE the original 0x3cedb0 sorting call.
Neither sorting nor parameter-block creation/registration is claimed.
"""
import hashlib
import struct
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC, UC_ARM64_REG_SP,
    UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2,
    UC_ARM64_REG_X25, UC_ARM64_REG_X26, UC_ARM64_REG_X28,
)

FIRST_ALLOC_BL = 0x13478c
ALLOC_RETURN = 0x134790
MEMMOVE_BL = 0x1347a0
MEMMOVE_ENTRY = 0x3fbb60
MEMMOVE_RETURN = 0x1347a4
SORT_STOP = 0x1347b4
EXPECTED_SOURCE_PCS = list(range(FIRST_ALLOC_BL, SORT_STOP + 4, 4))
PINS = {
    FIRST_ALLOC_BL: ("bl", "#0x3f19f4"),
    0x134790: ("mov", "x1, x23"),
    0x134794: ("mov", "x2, x26"),
    0x134798: ("mov", "x25, x0"),
    0x13479c: ("ubfx", "x28, x27, #2, #0x3d"),
    MEMMOVE_BL: ("bl", "#0x3fbb60"),
    0x1347a4: ("lsl", "x26, x28, #3"),
    0x1347a8: ("add", "x2, sp, #0x30"),
    0x1347ac: ("add", "x1, x25, x26"),
    0x1347b0: ("mov", "x0, x25"),
    SORT_STOP: ("bl", "#0x3cedb0"),
}


def original_first_ceres_scratch_copy_456(vm, solver_sp, *, source_parameter_bytes,
                                         cost_owner, loss_owner, point_source,
                                         sort_457=False, pimpl_pointer=None,
                                         aux216_pointer=None,postsort_458=False,
                                         parameter_459=False,tree_insert_460=False,
                                         second_461=False,second_insert_462=False,third_463=False):
    assert not third_463 or second_insert_462, "463 requires source two-node tree"
    assert not second_insert_462 or second_461, "462 requires source second node"
    assert not second_461 or tree_insert_460, "461 requires source first tree"
    assert not tree_insert_460 or parameter_459, "460 requires 459 node"
    assert not parameter_459 or postsort_458, "459 requires original 458 handoff"
    assert not postsort_458 or sort_457, "458 requires original 457 sort"
    uc = vm.uc
    assert uc.reg_read(UC_ARM64_REG_PC) == FIRST_ALLOC_BL
    assert uc.reg_read(UC_ARM64_REG_X0) == 32
    assert uc.reg_read(UC_ARM64_REG_X26) == 32
    assert uc.reg_read(UC_ARM64_REG_SP) == solver_sp - 0xd0
    assert len(source_parameter_bytes) == 32
    assert bytes(uc.mem_read(solver_sp + 0x2b0, 32)) == source_parameter_bytes
    cs = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    for pc, expected in PINS.items():
        ins = list(cs.disasm(bytes(uc.mem_read(pc, 4)), pc))
        assert len(ins) == 1 and (ins[0].mnemonic, ins[0].op_str) == expected, (
            "original Ceres scratch caller source opcode", hex(pc),
            [(i.mnemonic, i.op_str) for i in ins], expected)
    native_pcs = []
    allocator_return_ptr = None
    copy_call = None
    copy_return = False
    source_sort_stop = False
    def on_source(u, pc, size, _):
        nonlocal allocator_return_ptr, copy_call, copy_return, source_sort_stop
        if FIRST_ALLOC_BL <= pc <= SORT_STOP:
            native_pcs.append(pc)
            assert len(native_pcs) <= len(EXPECTED_SOURCE_PCS), (
                "original first scratch source escaped PC limit", [hex(x) for x in native_pcs])
            assert pc == EXPECTED_SOURCE_PCS[len(native_pcs) - 1], (
                "unexpected original Ceres source scratch branch", [hex(x) for x in native_pcs])
            if pc == ALLOC_RETURN:
                allocator_return_ptr = u.reg_read(UC_ARM64_REG_X0)
                assert allocator_return_ptr and allocator_return_ptr % 16 == 0
            if pc == MEMMOVE_RETURN:
                copy_return = True
            if pc == SORT_STOP:
                source_sort_stop = True
                u.emu_stop()
        if pc == MEMMOVE_ENTRY:
            assert copy_call is None, "Ceres copy imported more than once"
            copy_call = {
                "destination": u.reg_read(UC_ARM64_REG_X0),
                "source": u.reg_read(UC_ARM64_REG_X1),
                "bytes": u.reg_read(UC_ARM64_REG_X2),
            }
            assert allocator_return_ptr is not None
            assert copy_call == {
                "destination": allocator_return_ptr,
                "source": solver_sp + 0x2b0,
                "bytes": 32,
            }
    hook = uc.hook_add(UC_HOOK_CODE, on_source)
    try:
        uc.emu_start(FIRST_ALLOC_BL, vm.ns["RET"], timeout=5_000_000, count=200)
    finally:
        uc.hook_del(hook)
    assert source_sort_stop and uc.reg_read(UC_ARM64_REG_PC) == SORT_STOP
    assert native_pcs == EXPECTED_SOURCE_PCS
    assert copy_call is not None and copy_return
    assert allocator_return_ptr is not None
    assert uc.reg_read(UC_ARM64_REG_X25) == allocator_return_ptr
    assert uc.reg_read(UC_ARM64_REG_X28) == 4
    assert uc.reg_read(UC_ARM64_REG_X26) == 32
    assert uc.reg_read(UC_ARM64_REG_X0) == allocator_return_ptr
    assert uc.reg_read(UC_ARM64_REG_X1) == allocator_return_ptr + 32
    assert uc.reg_read(UC_ARM64_REG_X2) == solver_sp - 0xd0 + 0x30
    assert bytes(uc.mem_read(allocator_return_ptr, 32)) == source_parameter_bytes
    assert bytes(uc.mem_read(solver_sp + 0x2b0, 32)) == source_parameter_bytes
    assert bytes(uc.mem_read(point_source, 28))
    assert bytes(uc.mem_read(cost_owner, 56))
    assert bytes(uc.mem_read(loss_owner, 16))
    sort_receipt_457 = None
    if sort_457:
        assert pimpl_pointer is not None and aux216_pointer is not None
        assert uc.reg_read(UC_ARM64_REG_PC)==SORT_STOP
        file_457=(Path(__file__).resolve().parents[1] /
                  "checkpoint457/live_first_native_four_pointer_sort.py")
        spec_457=spec_from_file_location("photosphere_original_native_sort_457",file_457)
        assert spec_457 and spec_457.loader
        module_457=module_from_spec(spec_457)
        spec_457.loader.exec_module(module_457)
        sort_receipt_457=module_457.source_original_small_four_pointer_sort_457(
            vm,solver_sp,original_pointer_bytes=source_parameter_bytes,
            scratch_pointer=allocator_return_ptr,
            cost_owner=cost_owner,loss_owner=loss_owner,
            point_source=point_source,pimpl_pointer=pimpl_pointer,
            aux216_pointer=aux216_pointer,postsort_458=postsort_458,
            parameter_459=parameter_459,tree_insert_460=tree_insert_460,
            second_461=second_461,second_insert_462=second_insert_462,third_463=third_463)
        assert sort_receipt_457["source_original_four_pointer_sorted_ascending_verified"]
        assert sort_receipt_457["source_original_first_parameter_lookup_executed"] is False
    return {
        "checkpoint": 456,
        "source_original_32byte_malloc_BL_executed": True,
        "source_original_32byte_allocation_returned": True,
        "source_original_source_memmove_BL_executed": True,
        "source_original_memmove_import_host_substituted": True,
        "source_original_memmove_import_implementation_native_unverified": True,
        "source_original_parameter_pointer_copy_verified": True,
        "source_original_native_parameter_pointer_bytes": 32,
        "source_original_native_parameter_count": 4,
        "source_original_parameter_pointer_sha256":
            hashlib.sha256(source_parameter_bytes).hexdigest(),
        "source_original_scratch_pointer": hex(allocator_return_ptr),
        "source_original_first_sort_BL_stop_pc": hex(SORT_STOP),
        "source_original_sort_executed": False,
        "source_original_first_parameter_lookup_executed": False,
        "source_original_residual_registered": False,
        "source_original_source_pcs": [hex(pc) for pc in native_pcs],
        "source_original_gcam_full_solver_executed": False,
        "source_original_457_sort_probe": sort_receipt_457,
        "source_original_458_postsort_probe": (
            sort_receipt_457.get("source_original_458_postsort_probe")
            if sort_receipt_457 is not None else None),
        "source_original_459_first_parameter_probe": (
            sort_receipt_457.get("source_original_459_first_parameter_probe")
            if sort_receipt_457 is not None else None),
        "source_original_460_first_tree_insert_probe": (
            sort_receipt_457.get("source_original_460_first_tree_insert_probe")
            if sort_receipt_457 is not None else None),
        "source_original_461_second_parameter_probe": (
            sort_receipt_457.get("source_original_461_second_parameter_probe")
            if sort_receipt_457 is not None else None),
        "source_original_462_second_tree_insert_probe": (
            sort_receipt_457.get("source_original_462_second_tree_insert_probe")
            if sort_receipt_457 is not None else None),
        "source_original_463_third_parameter_probe": (
            sort_receipt_457.get("source_original_463_third_parameter_probe")
            if sort_receipt_457 is not None else None),
    }
