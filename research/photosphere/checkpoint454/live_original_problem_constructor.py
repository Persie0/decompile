"""Checkpoint454 opt-in: source-execute entire original Ceres Problem constructor.

Starting from a test-supplied ABI X0=source solver SP+0x4a0, this uses the
same existing source-native four-image VM (not a synthetic Ceres PImpl).
No native residual registration or nonlinear optimizer is invoked here.
"""
import hashlib
import struct

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_SP, UC_ARM64_REG_PC, UC_ARM64_REG_X0,
    UC_ARM64_REG_X30, UC_ARM64_REG_W0,
)

ORIGINAL_ENTRY = 0x133b48
ORIGINAL_INTERNAL = 0x1342ec
ORIGINAL_AUX = 0x1399c0
ORIGINAL_AUX_HELPER = 0x139a30
ORIGINAL_TAIL = 0x17f494
ORIGINAL_TAIL_RET = 0x17f4bc
ORIGINAL_PIMPL_ATTACH = 0x134384
ORIGINAL_WRAPPER_ATTACH = 0x133b64
EXPECTED_REQUESTS = [192, 56, 216]
ALLOCATION_CALLS = (0x133b58, 0x13433c, 0x134378)
ALLOCATION_RETURNS = (0x133b5c, 0x134340, 0x13437c)
EXPECTED_TEMP_VTABLE = 0x3fe570
EXPECTED_FINAL_VTABLE = 0x3fe538


def probe_original_problem_constructor_454(vm, solver_sp, *, retain_native_wrapper=False):
    uc = vm.uc
    wrapper = solver_sp + 0x4a0
    previous_wrapper = bytes(uc.mem_read(wrapper, 8))
    previous_stack = bytes(uc.mem_read(solver_sp - 0x100, 0x100))
    previous_context = uc.context_save()
    completed = False

    cs = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    source_pins = {
        0x133b60: ("bl", "#0x1342ec"),
        0x134380: ("bl", "#0x1399c0"),
        0x1399c8: ("bl", "#0x139a30"),
        0x1399d8: ("str", "x8, [x19], #8"),
        0x1399e4: ("b", "#0x17f494"),
        0x139a3c: ("str", "x8, [x0]"),
        0x17f4bc: ("ret", ""),
        0x134384: ("stur", "x20, [x19, #-0x88]"),
        0x133b64: ("str", "x20, [x19]"),
    }
    for pc, expected in source_pins.items():
        ins = list(cs.disasm(bytes(uc.mem_read(pc, 4)), pc))
        assert len(ins) == 1 and (ins[0].mnemonic, ins[0].op_str) == expected, (
            "original 454 source opcode mismatch", hex(pc), expected,
            [(i.mnemonic, i.op_str) for i in ins],
        )

    pcs = []
    requests = []
    returns = {}
    vtables_seen = {}
    def trace_original(u, pc, size, _):
        if len(pcs) < 3000:
            pcs.append(pc)
        if pc in ALLOCATION_CALLS:
            # Observe original size at the actual source instruction, not
            # the mapped allocator whose X0 has become the returned pointer.
            requests.append(u.reg_read(UC_ARM64_REG_W0))
        if pc in ALLOCATION_RETURNS:
            returns[pc] = u.reg_read(UC_ARM64_REG_X0)
        if pc in (0x1399d8, 0x1399dc):
            # At 0x1399d8 source helper has written its vtable; at
            # 0x1399dc the source wrapper has overwritten that vtable.
            auxiliary = returns.get(0x13437c)
            assert auxiliary is not None
            vtables_seen[pc] = vm.u64(auxiliary)

    hook = uc.hook_add(UC_HOOK_CODE, trace_original)
    try:
        uc.reg_write(UC_ARM64_REG_SP, solver_sp)
        uc.reg_write(UC_ARM64_REG_X0, wrapper)
        uc.reg_write(UC_ARM64_REG_X30, vm.ns["RET"])
        # Finish genuine original caller and both nested original auxiliary
        # bodies. "until" is only the original test-return sentinel.
        uc.emu_start(ORIGINAL_ENTRY, vm.ns["RET"], timeout=10_000_000, count=2000)
        assert uc.reg_read(UC_ARM64_REG_PC) == vm.ns["RET"], (
            "original constructor did not return naturally",
            [hex(pc) for pc in pcs[-30:]])
        assert requests == EXPECTED_REQUESTS, ("native allocation sizes", requests)
        assert set(returns) == set(ALLOCATION_RETURNS), ("native allocator returns", returns)
        pimpl, aux56, aux216 = (returns[pc] for pc in ALLOCATION_RETURNS)
        assert all(p > 0 and p % 8 == 0 for p in (pimpl, aux56, aux216))
        assert aux56 == pimpl + 0xc0 and aux216 == aux56 + 0x40
        required = (
            ORIGINAL_ENTRY, ORIGINAL_INTERNAL, ORIGINAL_AUX,
            ORIGINAL_AUX_HELPER, 0x139a3c, 0x1399d8, 0x1399dc,
            0x1399e4, ORIGINAL_TAIL, ORIGINAL_TAIL_RET,
            ORIGINAL_PIMPL_ATTACH, ORIGINAL_WRAPPER_ATTACH,
        )
        assert all(pc in pcs for pc in required), (
            "missing original source constructor instruction", [hex(pc) for pc in required if pc not in pcs])
        assert vtables_seen == {
            0x1399d8: EXPECTED_TEMP_VTABLE,
            0x1399dc: EXPECTED_FINAL_VTABLE,
        }, ("source-native sequential aux vtable writes", vtables_seen)
        assert vm.u64(aux216) == EXPECTED_FINAL_VTABLE
        assert bytes(uc.mem_read(aux216 + 8, 0x88)) == bytes(0x88)
        assert bytes(uc.mem_read(aux216 + 0x90, 1)) == bytes([1])
        assert bytes(uc.mem_read(aux216 + 0x98, 0x40)) == bytes(0x40)
        assert bytes(uc.mem_read(aux56, 56)) == bytes(56)
        assert vm.u64(pimpl + 0x70) == aux56
        assert vm.u64(pimpl + 0x28) == aux216
        assert vm.u64(wrapper) == pimpl
        assert vm.u64(pimpl) == 0x100000001
        assert vm.u64(pimpl + 0x30) == pimpl + 0x38
        assert vm.u64(pimpl + 0x90) == pimpl + 0x98
        assert vm.u64(pimpl + 0xa8) == pimpl + 0xb0
        receipt = {
            "checkpoint": 454,
            "source_original_full_problem_constructor_source_executed": True,
            "source_original_stack_wrapper_x0_test_supplied": True,
            "source_original_earlier_solver_camera_prologue_not_executed": True,
            "source_original_native_three_allocations": requests,
            "source_original_pimpl_address": hex(pimpl),
            "source_original_aux56_address": hex(aux56),
            "source_original_aux216_address": hex(aux216),
            "source_original_native_auxiliary_entry_executed": True,
            "source_original_native_auxiliary_helper_executed": True,
            "source_original_native_auxiliary_tail_executed": True,
            "source_original_216byte_aux_vtables_source_writes_verified": True,
            "source_original_216byte_aux_native_initialized_ranges_verified": True,
            "source_original_pimpl_plus28_pointer_native_attached": True,
            "source_original_sp_plus4a0_wrapper_native_attached": True,
            "source_original_heap_bytes_untouched_by_test": True,
            "source_original_required_source_pcs": [hex(pc) for pc in required],
            "source_original_pimpl_sha256": hashlib.sha256(
                bytes(uc.mem_read(pimpl, 192))).hexdigest(),
            "source_original_aux216_sha256": hashlib.sha256(
                bytes(uc.mem_read(aux216, 216))).hexdigest(),
            "source_original_problem_residual_registration_unexecuted": True,
            "source_original_ceres_optimizer_unexecuted": True,
            "source_original_native_wrapper_retained_for_455": retain_native_wrapper,
        }
        completed = True
        return receipt
    finally:
        uc.hook_del(hook)
        # Restores borrowed fixture state only. No fabricated native PImpl,
        # auxiliary object, cost function, or heap patch is ever introduced.
        uc.context_restore(previous_context)
        if not (retain_native_wrapper and completed):
            uc.mem_write(wrapper, previous_wrapper)
        uc.mem_write(solver_sp - 0x100, previous_stack)
