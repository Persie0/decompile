"""Checkpoint455: source-execute first original AddResidualBlock entry to allocator gate.

This is a bounded control-flow proof, NOT a completed Ceres registration.
It receives the existing four-image VM paused at the real original 0x128e04
first-point callsite, constructs the PImpl using original 454 code, and runs
unmodified original call / forwarding / branch checks. The first Ceres-owned
32-byte scratch allocation call is a strict STOP, not emulated here.
"""
import hashlib
import struct
import os

from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs
from unicorn import UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_X0,
    UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3,
    UC_ARM64_REG_X19, UC_ARM64_REG_X20, UC_ARM64_REG_X21,
    UC_ARM64_REG_X22, UC_ARM64_REG_X23, UC_ARM64_REG_X24,
    UC_ARM64_REG_X26, UC_ARM64_REG_X27, UC_ARM64_REG_W0, UC_ARM64_REG_W4,
)

from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

CALLER_BL = 0x128e04
THUNK = 0x133ba0
THUNK_TAIL = 0x133ba4
CERES_BODY = 0x134720
NATIVE_FIRST_ALLOC_STOP = 0x13478c
EXPECTED_PARAMS = [4, 4, 2, 1]
EXPECTED_PCS = (
    CALLER_BL, THUNK, THUNK_TAIL,
    *tuple(range(CERES_BODY, NATIVE_FIRST_ALLOC_STOP + 4, 4)),
)
PINS = {
    CALLER_BL: ("bl", "#0x133ba0"),
    THUNK: ("ldr", "x0, [x0]"),
    THUNK_TAIL: ("b", "#0x134720"),
    0x13473c: ("cbz", "x1, #0x134c50"),
    0x134740: ("ldp", "x9, x8, [x1, #8]"),
    0x134758: ("asr", "x24, x27, #2"),
    0x134760: ("b.ne", "#0x134c70"),
    0x13476c: ("ldrb", "w8, [x19, #0xd]"),
    0x134770: ("cbnz", "w8, #0x134804"),
    0x13477c: ("cbz", "w22, #0x1347f4"),
    0x134780: ("tbnz", "w22, #0x1f, #0x134cac"),
    NATIVE_FIRST_ALLOC_STOP: ("bl", "#0x3f19f4"),
}


def source_original_first_add_entry_455(vm, solver_sp, *, cost_owner, loss_owner,
                                        point_data, point_source, scratch_456=False,
                                        sort_457=False,postsort_458=False,
                                        parameter_459=False,tree_insert_460=False,
                                        second_461=False,second_insert_462=False,third_463=False):
    assert not third_463 or second_insert_462, "463 requires source two-node tree"
    assert not second_insert_462 or second_461, "462 requires native second parameter"
    assert not second_461 or tree_insert_460, "461 requires source native tree owner"
    assert not tree_insert_460 or parameter_459, "460 requires 459 first native node"
    assert not parameter_459 or postsort_458, "459 requires original 458 handoff"
    assert not postsort_458 or sort_457, "458 post-sort requires original 457 source sort"
    assert not sort_457 or scratch_456, "native 457 sort requires original scratch 456"
    uc = vm.uc
    assert uc.reg_read(UC_ARM64_REG_PC) == CALLER_BL
    assert uc.reg_read(UC_ARM64_REG_SP) == solver_sp
    wrapper = solver_sp + 0x4a0
    assert uc.reg_read(UC_ARM64_REG_X0) == wrapper
    assert uc.reg_read(UC_ARM64_REG_X1) == cost_owner
    assert uc.reg_read(UC_ARM64_REG_X2) == loss_owner
    assert uc.reg_read(UC_ARM64_REG_X3) == solver_sp + 0x2b0
    assert uc.reg_read(UC_ARM64_REG_W4) == 4
    original_pointer_words = bytes(uc.mem_read(solver_sp + 0x2b0, 32))
    actual_pointers = struct.unpack("<4Q", original_pointer_words)
    assert all(p != 0 for p in actual_pointers)
    assert actual_pointers[2:] == (solver_sp + 0x4b0, solver_sp + 0x4a8)
    assert len(set(actual_pointers)) == 4
    original_cost = bytes(uc.mem_read(cost_owner, 56))
    assert struct.unpack_from("<4I", bytes(uc.mem_read(
        struct.unpack_from("<Q", original_cost, 8)[0], 16))) == tuple(EXPECTED_PARAMS)
    assert struct.unpack_from("<Q", original_cost, 40)[0] == point_data
    assert struct.unpack_from("<I", original_cost, 32)[0] == 2
    original_point = bytes(uc.mem_read(point_source, 28))
    original_loss = bytes(uc.mem_read(loss_owner, 16))
    snapshot = uc.context_save()
    original_borrowed_stack = bytes(uc.mem_read(solver_sp - 0x100, 0x100))
    original_wrapper = bytes(uc.mem_read(wrapper, 8))
    cs = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    for pc, expected in PINS.items():
        ins = list(cs.disasm(bytes(uc.mem_read(pc, 4)), pc))
        assert len(ins) == 1 and (ins[0].mnemonic, ins[0].op_str) == expected, (
            "source original AddResidualBlock opcode changed",
            hex(pc), [(x.mnemonic, x.op_str) for x in ins], expected)
    probe_path = Path(__file__).resolve().parents[1] / "checkpoint454" / "live_original_problem_constructor.py"
    spec = spec_from_file_location("photosphere_native_problem_454_for_455", probe_path)
    assert spec and spec.loader
    ctor = module_from_spec(spec)
    spec.loader.exec_module(ctor)
    pc_trace = []
    stopped = False
    def code_trace(u, pc, size, _):
        nonlocal stopped
        if len(pc_trace) < 400:
            pc_trace.append(pc)
        # Fail closed: the only permitted instruction outside the fixed list
        # is NONE. Neither native allocation, sort nor helper may run.
        if len(pc_trace) > len(EXPECTED_PCS):
            u.emu_stop()
            raise AssertionError(("native AddResidualBlock escaped instruction limit", hex(pc)))
        if pc != EXPECTED_PCS[len(pc_trace) - 1]:
            u.emu_stop()
            raise AssertionError(("native AddResidualBlock unexpected control path",
                                  [hex(i) for i in pc_trace]))
        if pc == NATIVE_FIRST_ALLOC_STOP:
            stopped = True
            u.emu_stop()
    try:
        constructor = ctor.probe_original_problem_constructor_454(
            vm, solver_sp, retain_native_wrapper=True)
        assert constructor["source_original_full_problem_constructor_source_executed"]
        assert constructor["source_original_native_wrapper_retained_for_455"]
        pimpl = int(constructor["source_original_pimpl_address"], 16)
        assert vm.u64(wrapper) == pimpl
        assert vm.u64(pimpl + 0x28) == int(constructor["source_original_aux216_address"], 16)
        assert uc.reg_read(UC_ARM64_REG_PC) == CALLER_BL
        pimpl_before = bytes(uc.mem_read(pimpl, 192))
        aux216 = int(constructor["source_original_aux216_address"], 16)
        aux216_before = bytes(uc.mem_read(aux216, 216))
        hook = uc.hook_add(UC_HOOK_CODE, code_trace)
        try:
            uc.emu_start(CALLER_BL, vm.ns["RET"], timeout=5_000_000, count=120)
        finally:
            uc.hook_del(hook)
        assert stopped and uc.reg_read(UC_ARM64_REG_PC) == NATIVE_FIRST_ALLOC_STOP, (
            "original Ceres first allocation boundary missing", [hex(i) for i in pc_trace])
        assert pc_trace == list(EXPECTED_PCS)
        assert uc.reg_read(UC_ARM64_REG_X19) == pimpl
        assert uc.reg_read(UC_ARM64_REG_X21) == cost_owner
        assert uc.reg_read(UC_ARM64_REG_X20) == loss_owner
        assert uc.reg_read(UC_ARM64_REG_X23) == solver_sp + 0x2b0
        assert uc.reg_read(UC_ARM64_REG_X22) == 4
        assert uc.reg_read(UC_ARM64_REG_X24) == 4
        assert uc.reg_read(UC_ARM64_REG_X27) == 16
        assert uc.reg_read(UC_ARM64_REG_X26) == 32
        assert uc.reg_read(UC_ARM64_REG_W0) == 32
        assert uc.reg_read(UC_ARM64_REG_SP) == solver_sp - 0xd0
        assert bytes(uc.mem_read(cost_owner, 56)) == original_cost
        assert bytes(uc.mem_read(loss_owner, 16)) == original_loss
        assert bytes(uc.mem_read(point_source, 28)) == original_point
        assert bytes(uc.mem_read(solver_sp + 0x2b0, 32)) == original_pointer_words
        assert bytes(uc.mem_read(pimpl, 192)) == pimpl_before
        assert bytes(uc.mem_read(aux216, 216)) == aux216_before
        scratch_receipt_456 = None
        if scratch_456:
            # The source 455 instruction stop is independently preserved as
            # a regression. Resume its real PC in a separately audited 456
            # native scratch/host-import-copy probe.
            source_456 = Path(__file__).resolve().parents[1] / (
                "checkpoint456/live_first_scratch_copy.py")
            spec_456 = spec_from_file_location(
                "photosphere_original_scratch_456", source_456)
            assert spec_456 and spec_456.loader
            mod_456 = module_from_spec(spec_456)
            spec_456.loader.exec_module(mod_456)
            scratch_receipt_456 = mod_456.original_first_ceres_scratch_copy_456(
                vm, solver_sp, source_parameter_bytes=original_pointer_words,
                cost_owner=cost_owner, loss_owner=loss_owner,
                point_source=point_source,
                sort_457=sort_457, pimpl_pointer=pimpl,
                aux216_pointer=aux216,postsort_458=postsort_458,
                parameter_459=parameter_459,tree_insert_460=tree_insert_460,
                second_461=second_461,second_insert_462=second_insert_462,third_463=third_463)
            assert scratch_receipt_456["source_original_parameter_pointer_copy_verified"]
            assert scratch_receipt_456["source_original_first_sort_BL_stop_pc"]=="0x1347b4"
            assert bytes(uc.mem_read(cost_owner, 56)) == original_cost
            assert bytes(uc.mem_read(loss_owner, 16)) == original_loss
            assert bytes(uc.mem_read(point_source, 28)) == original_point
            if tree_insert_460:
                # Checkpoint460 legitimately registers the first source
                # parameter into the original PImpl map. Preserve all
                # preexisting checkpoint455 proof bytes except exactly the
                # original tree header slots +0x30/+0x38/+0x40.
                tree_460=scratch_receipt_456["source_original_460_first_tree_insert_probe"]
                assert tree_460 and tree_460["checkpoint"]==460
                assert tree_460["source_original_original_pimpl_tree_invariants_verified"]
                assert tree_460["source_original_first_parameter_tree_count"]==1
                tree_root=int(tree_460["source_original_first_tree_node_pointer"],16)
                after_expected=bytearray(pimpl_before)
                tree_count=1
                if second_insert_462:
                    second_tree=scratch_receipt_456["source_original_462_second_tree_insert_probe"]
                    assert second_tree and second_tree["checkpoint"]==462
                    assert second_tree["original_second_tree_node_count"]==2
                    assert second_tree["original_second_tree_native_return_pc"]=="0x134858"
                    tree_count=2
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
                    # Source-original checkpoint464 extends the nested 463
                    # stop to insert a lower-key third node. +0x30 is the
                    # leftmost pointer, +0x38 remains the black root, and
                    # +0x40 holds the native map's three-node count.
                    assert third_463 and second_insert_462
                    third=scratch_receipt_456["source_original_463_third_parameter_probe"]
                    assert third and third["checkpoint"]==463
                    third_tree=third["original_source_464_third_tree_insert_probe"]
                    assert third_tree and third_tree["checkpoint"]==464
                    assert third_tree["original_third_tree_node_count"]==3
                    assert third_tree["original_third_tree_root_black_two_red_children_verified"]
                    third_node=int(third_tree["original_third_tree_node_pointer"],16)
                    if (os.environ.get("PHOTOSPHERE_FOURTH_CERES466")=="1" or
                            os.environ.get("PHOTOSPHERE_FOURTH_CERES467")=="1" or
                        os.environ.get("PHOTOSPHERE_FOURTH_CERES468")=="1" or
                        os.environ.get("PHOTOSPHERE_FOURTH_CERES469")=="1" or
                        os.environ.get("PHOTOSPHERE_FOURTH_CERES470")=="1" or
                        os.environ.get("PHOTOSPHERE_FOURTH_CERES471")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES472")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES473")=="1" or
            os.environ.get("PHOTOSPHERE_FOURTH_CERES474")=="1"):
                        fourth=third_tree["original_source_465_fourth_parameter_probe"]
                        assert fourth and fourth["checkpoint"]==465
                        fourth_tree=fourth["original_source_466_fourth_tree_insert_probe"]
                        assert fourth_tree and fourth_tree["checkpoint"]==466
                        assert fourth_tree["original_fourth_tree_node_count"]==4
                        assert fourth_tree["original_fourth_tree_red_uncle_recolor_verified"]
                        fourth_node=int(fourth_tree["original_fourth_tree_new_node_pointer"],16)
                        struct.pack_into("<3Q",after_expected,0x30,fourth_node,tree_root,4)
                    else:
                        struct.pack_into("<3Q",after_expected,0x30,third_node,tree_root,3)
                else:
                    struct.pack_into("<3Q",after_expected,0x30,tree_root,tree_root,tree_count)
                # Checkpoint474 legitimately continues well beyond this old
                # checkpoint455 entry: the source residual-node tree may
                # mutate PImpl +0x90..+0xbf. Keep this predecessor's
                # four-parameter map (+0x30..+0x40) and all earlier fields
                # byte-for-byte pinned. The dedicated source-native 474
                # probe verifies every residual-tree mutation and preserves
                # its own pre-allocation PImpl snapshot.
                after_actual=bytes(uc.mem_read(pimpl,192))
                if os.environ.get("PHOTOSPHERE_FOURTH_CERES474")=="1":
                    assert after_actual[:0x90]==bytes(after_expected[:0x90]),(
                        "checkpoint455 source parameter/PImpl prefix changed",
                        [hex(i) for i in range(0x90)
                         if after_actual[i]!=after_expected[i]])
                else:
                    assert after_actual==bytes(after_expected)
            else:
                assert bytes(uc.mem_read(pimpl, 192)) == pimpl_before
            assert bytes(uc.mem_read(aux216, 216)) == aux216_before
        return {
            "checkpoint": 455,
            "original_source_0x128e04_call_executed": True,
            "original_source_0x133ba0_wrapper_dereference_executed": True,
            "original_source_0x134720_registration_entry_executed": True,
            "original_source_native_problem_pimpl_owned": True,
            "original_source_registration_cost_and_loss_identical": True,
            "original_source_parameter_array_identical": True,
            "original_source_four_parameter_block_sizes": EXPECTED_PARAMS,
            "original_source_parameter_count_check_passed": True,
            "original_source_native_problem_option_flag_zero": True,
            "original_source_first_allocator_request_bytes": 32,
            "original_source_first_allocator_called": False,
            "original_source_first_parameter_lookup_unexecuted": True,
            "original_source_residual_block_registration_unexecuted": True,
            "original_source_first_native_add_boundary_pc": hex(NATIVE_FIRST_ALLOC_STOP),
            "original_source_executed_pcs": [hex(p) for p in pc_trace],
            "original_source_native_pimpl_first_192_sha256": hashlib.sha256(pimpl_before).hexdigest(),
            "original_source_native_aux216_sha256": hashlib.sha256(aux216_before).hexdigest(),
            "original_source_constructor_454_reused_and_verified": True,
            "original_source_ceres_optimization_unexecuted": True,
            "source_original_456_scratch_probe": scratch_receipt_456,
            "source_original_457_sort_probe": (scratch_receipt_456.get("source_original_457_sort_probe")
               if scratch_receipt_456 is not None else None),
            "source_original_458_postsort_probe": (scratch_receipt_456.get("source_original_458_postsort_probe")
               if scratch_receipt_456 is not None else None),
            "source_original_459_first_parameter_probe": (
               scratch_receipt_456.get("source_original_459_first_parameter_probe")
               if scratch_receipt_456 is not None else None),
            "source_original_460_first_tree_insert_probe": (
               scratch_receipt_456.get("source_original_460_first_tree_insert_probe")
               if scratch_receipt_456 is not None else None),
            "source_original_461_second_parameter_probe": (
               scratch_receipt_456.get("source_original_461_second_parameter_probe")
               if scratch_receipt_456 is not None else None),
            "source_original_462_second_tree_insert_probe": (
               scratch_receipt_456.get("source_original_462_second_tree_insert_probe")
               if scratch_receipt_456 is not None else None),
            "source_original_463_third_parameter_probe": (
                scratch_receipt_456.get("source_original_463_third_parameter_probe")
                if scratch_receipt_456 is not None else None),
        }
    finally:
        uc.context_restore(snapshot)
        uc.mem_write(solver_sp - 0x100, original_borrowed_stack)
        uc.mem_write(wrapper, original_wrapper)
