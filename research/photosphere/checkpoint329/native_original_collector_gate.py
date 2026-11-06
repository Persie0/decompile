#!/usr/bin/env python3
"""Checkpoint329: original ARM64 collector -> original status-gate integration.

Executes the SHA-pinned full 0x318770 collector, 0x3170a4 selected
record helper, 0x1246e8 record constructor and 0x318b28 grower with
synthetic native records and bounded external ABI stubs.

Then executes the original 0xf10ec..0xf1174 status-gate instructions
against the *actual collected output bytes*. The registration producer,
opaque member helpers and model getter are not executed.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as A

SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
COLLECTOR = 0x318770
GATE = 0xf10ec
RETURN = 0x230100
GATE_OK = 0xf1178
GATE_FAILED = 0xf12a0
MEMORY_ALLOC = 0x3f19f4
MEMORY_FREE = 0x3f1a98
MEMCPY = 0x3fbb60
STUBS = {
    0x3f2d5c: "pair string init",
    0x3cd2bc: "pair string copy",
    0x124330: "pair nested 28 constructor",
    0x124510: "pair nested 36 constructor",
    0x3f1e70: "record member copy",
}
PREP = 0x230300
GETTER = 0x230400
RET = bytes.fromhex("c0035fd6")
INPUT = 0x241000
INPUT_ROWS = 0x243000
VECTOR = 0x245000
PREALLOC = 0x246000
FOCAL = 0x247000
MODEL = 0x248000
VTABLE = 0x249000
HEAP_BASE = 0x260000
TLS = 0x280000
SP = 0x250800
PC_LIMIT = 0x320000


def get(u, name):
    return u.reg_read(getattr(A, "UC_ARM64_REG_" + name))


def put(u, name, value):
    u.reg_write(getattr(A, "UC_ARM64_REG_" + name), value)


def rows_to_bytes(records):
    buffer = bytearray(len(records) * 128)
    for i, (first, second, status) in enumerate(records):
        offset = i * 128
        for j in range(40):
            buffer[offset + j] = (i * 37 + j * 19 + 11) & 255
        struct.pack_into("<Iii", buffer, offset + 0x40, status, first, second)
    return bytes(buffer)


def make_vm(binary):
    u = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for begin, end in (
        (0xf0000, 0xf2000),
        (0x124000, 0x125000),
        (0x317000, 0x31a000),
        (0x62000, 0x63000),
    ):
        u.mem_map(begin, end - begin)
        u.mem_write(begin, binary[begin:end])
    for begin, size in (
        (0x3f1000, 0x2000),
        (0x3cd000, 0x1000),
        (0x3fb000, 0x1000),
        (0x230000, 0x1000),
        (0x240000, 0x10000),
        (0x250000, 0x2000),
        (0x260000, 0x20000),
        (TLS, 0x1000),
    ):
        u.mem_map(begin, size)
    for addr in [MEMORY_ALLOC, MEMORY_FREE, MEMCPY, *STUBS, PREP, GETTER, RETURN]:
        u.mem_write(addr, RET)
    put(u, "TPIDR_EL0", TLS)
    u.mem_write(TLS + 0x28, struct.pack("<Q", 0x0d19a3b505b0e3f3))
    state = {
        "heap": HEAP_BASE, "alloc": [], "free": [], "memcpy": [],
        "stubs": {}, "collector_pcs": [], "gate_pcs": [],
        "phase": "collector", "getter_calls": [], "stop": None,
    }

    def hook(vm, pc, size, unused):
        phase = state["phase"]
        pcs = state["collector_pcs"] if phase == "collector" else state["gate_pcs"]
        pcs.append(pc)
        if pc in (RETURN, GATE_OK, GATE_FAILED):
            state["stop"] = pc
            vm.emu_stop()
            return
        if pc == MEMORY_ALLOC:
            size = get(vm, "X0")
            assert 0 < size <= 8192, (pc, size)
            at = (state["heap"] + 15) & ~15
            assert at + size <= 0x280000, (at, size)
            state["heap"] = (at + size + 15) & ~15
            state["alloc"].append(size)
            put(vm, "X0", at)
        elif pc == MEMORY_FREE:
            state["free"].append(get(vm, "X0"))
        elif pc == MEMCPY:
            dest, src, n = (get(vm, "X" + str(i)) for i in range(3))
            assert 0 < n <= 4096, n
            vm.mem_write(dest, bytes(vm.mem_read(src, n)))
            state["memcpy"].append(n)
        elif pc in STUBS:
            label = STUBS[pc]
            state["stubs"][label] = state["stubs"].get(label, 0) + 1
        elif pc == PREP:
            state["getter_calls"].append("virtual_0x20")
        elif pc == GETTER:
            state["getter_calls"].append("virtual_0x40")
            put(vm, "S0", 0x42908000)

    u.hook_add(UC_HOOK_CODE, hook)
    return u, state


CASES = [
    ("empty", 2, [], 0, 1),
    ("unmatched", 6, [(0, 1, 0x80000001), (3, 5, 2)], 0, 1),
    ("single_first_zero", 3, [(3, 5, 0)], 0, 1),
    ("single_second_high_bit", 5, [(3, 5, 0x80000000)], 0, 0),
    ("later_single", 4, [(0, 2, 9), (1, 3, 7), (4, 7, 1)], 0, 1),
    ("multiple_zero", 2, [(2, 3, 0), (2, 4, 0), (1, 2, 0)], 0, 1),
    ("multiple_first_failure", 4, [(4, 5, 0xffffffff), (4, 6, 0), (4, 8, 0)], 0, 1),
    ("multiple_middle_failure", 4, [(4, 5, 0), (2, 4, 0x80000001), (4, 6, 0), (4, 9, 1)], 0, 1),
    ("multiple_last_failure", 4, [(4, 5, 0), (4, 6, 0), (4, 7, 3)], 0, 1),
    ("direct_preallocated", 2, [(2, 5, 0), (2, 6, 0x80000000), (2, 7, 0)], 4, 1),
    ("negative_indices", -2, [(-2, -1, 0), (-2, 3, 0), (3, 5, 0xffffffff)], 0, 1),
    ("unmatched_reverse_ignored", 9, [(2, 1, 3), (9, 11, 0)], 0, 1),
]


def execute_case(binary, case):
    name, requested, records, capacity, flag = case
    u, st = make_vm(binary)
    u.mem_write(INPUT, struct.pack("<QQ", INPUT_ROWS, INPUT_ROWS + len(records) * 128))
    if records:
        u.mem_write(INPUT_ROWS, rows_to_bytes(records))
    output_begin = PREALLOC if capacity else 0
    u.mem_write(VECTOR, struct.pack("<QQQ", output_begin, output_begin, output_begin + capacity * 128 if capacity else 0))
    put(u, "SP", SP)
    put(u, "X0", INPUT)
    put(u, "X1", requested & 0xffffffff)
    put(u, "X2", flag)
    put(u, "X3", VECTOR)
    put(u, "X30", RETURN)
    u.emu_start(COLLECTOR, RETURN + 4, timeout=2000000, count=10000)
    assert st["stop"] == RETURN, (name, hex(st["stop"] or 0), [hex(pc) for pc in st["collector_pcs"][-15:]])
    assert get(u, "SP") == SP
    out_begin, out_end, out_cap = struct.unpack("<QQQ", bytes(u.mem_read(VECTOR, 24)))
    assert (out_end - out_begin) % 128 == 0, (name, out_begin, out_end)
    n = (out_end - out_begin) // 128
    assert 0 <= n <= len(records), (name, n, len(records))
    results = []
    for j in range(n):
        raw = bytes(u.mem_read(out_begin + j * 128, 128))
        results.append(list(struct.unpack_from("<Iii", raw, 0x40)))
    expected = [[s, a, b] for a, b, s in records if (a == requested or b == requested) and b > a]
    assert results == expected, (name, results, expected)
    if capacity:
        assert st["alloc"] == [], (name, st["alloc"])
        assert out_begin == PREALLOC and out_cap == PREALLOC + capacity * 128
    else:
        expected_alloc = []
        logical_capacity = 0
        for j in range(n):
            if j == logical_capacity:
                logical_capacity = max(j + 1, logical_capacity * 2)
                expected_alloc.append(logical_capacity * 128)
        assert st["alloc"] == expected_alloc, (name, st["alloc"], expected_alloc)
        if n == 0:
            assert (out_begin, out_end, out_cap) == (0, 0, 0)
        else:
            assert out_cap - out_begin == logical_capacity * 128

    # Original estimator acceptance gate consumes the *just-created*
    # vector memory, not an independent synthetic reconstructed record.
    st["phase"] = "gate"
    st["stop"] = None
    u.mem_write(SP + 0x18, struct.pack("<QQ", out_begin, out_end))
    u.mem_write(SP + 0x70, struct.pack("<Q", MODEL))
    u.mem_write(MODEL, struct.pack("<Q", VTABLE))
    u.mem_write(VTABLE + 0x20, struct.pack("<Q", PREP))
    u.mem_write(VTABLE + 0x40, struct.pack("<Q", GETTER))
    u.mem_write(FOCAL, b"\0\0\0\0")
    put(u, "SP", SP)
    put(u, "X19", FOCAL)
    put(u, "X20", 0)
    u.emu_start(GATE, GATE_FAILED + 4, timeout=1000000, count=350)
    first_failed = next((i for i, row in enumerate(results) if row[0] != 0), None)
    ok = first_failed is None
    assert st["stop"] == (GATE_OK if ok else GATE_FAILED), (name, st["stop"], first_failed, results)
    assert st["getter_calls"] == (["virtual_0x20", "virtual_0x40"] if ok else []), (name, st["getter_calls"])
    bits = struct.unpack("<I", bytes(u.mem_read(FOCAL, 4)))[0]
    assert bits == (0x42908000 if ok else 0), (name, hex(bits))
    if not ok:
        assert get(u, "X19") == first_failed, (name, first_failed, get(u, "X19"))
    source_pcs = st["collector_pcs"]
    if n:
        assert 0x317128 in source_pcs and 0x124728 in source_pcs
        assert (0x318860 in source_pcs) or (0x3188b4 in source_pcs)
    if capacity:
        assert 0x318860 in source_pcs and 0x3188b4 not in source_pcs

    return {
        "name": name,
        "requested_image_index": requested,
        "input_record_fields": [list(v) for v in records],
        "constructor_flag_low_bit": flag & 1,
        "preallocated_capacity_records": capacity,
        "output_records": results,
        "output_statuses": [r[0] for r in results],
        "first_failed_record_index": first_failed,
        "native_gate_invokes_getter": ok,
        "original_gate_stop_pc": hex(st["stop"]),
        "native_growth_allocation_bytes": st["alloc"],
        "native_collector_grow_branch_count": source_pcs.count(0x3188b4),
        "native_collector_direct_branch_count": source_pcs.count(0x318860),
        "original_insertion_calls": source_pcs.count(0x1246e8),
        "original_gate_getter_stub_calls": st["getter_calls"],
        "original_collector_pc_count": len(source_pcs),
        "original_gate_pc_count": len(st["gate_pcs"]),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("elf", type=Path)
    parser.add_argument("--output", type=Path, default=Path("checkpoint329-integrated-collector.json"))
    args = parser.parse_args()
    data = args.elf.read_bytes()
    assert hashlib.sha256(data).hexdigest() == SHA
    cs = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    pins = {
        0x3187f8: ("ldp", "w9, w8, [x0, #0x44]"),
        0x318848: ("bl", "#0x3170a4"),
        0x318860: ("bl", "#0x1246e8"),
        0x3188b4: ("bl", "#0x318b28"),
        0x317128: ("ldr", "w8, [x20, #0x40]"),
        0x31712c: ("str", "w8, [x19, #0x40]"),
        0x124728: ("stur", "w8, [x0, #-8]"),
        0x12472c: ("stur", "x9, [x0, #-0x10]"),
        0x318ba4: ("bl", "#0x1246e8"),
        0xf1100: ("ldr", "w8, [x9, #0x40]"),
        0xf1120: ("ldr", "w12, [x11], #0x80"),
        0xf116c: ("str", "s0, [x19]"),
    }
    for addr, exp in pins.items():
        decoded = list(cs.disasm(data[addr:addr + 4], addr))
        assert len(decoded) == 1 and (decoded[0].mnemonic, decoded[0].op_str) == exp, (hex(addr), exp, decoded)
    results = []
    for case in CASES:
        row = execute_case(data, case)
        results.append(row)
        print("CHECKPOINT329_CASE_PASS", row["name"], "records", len(row["output_records"]), "alloc", row["native_growth_allocation_bytes"], "failure", row["first_failed_record_index"])
    report = {
        "checkpoint": 329,
        "elf_sha256": SHA,
        "original_full_collector_executed": True,
        "original_full_selected_record_helper_executed": True,
        "original_full_record_copy_and_vector_growth_executed": True,
        "original_result_gate_fragment_executed_on_collected_memory": True,
        "original_registration_and_fov_optimizer_executed": False,
        "original_device_execution": False,
        "original_external_helpers_stubbed": [hex(p) for p in [MEMORY_ALLOC, MEMORY_FREE, MEMCPY, *STUBS]],
        "original_virtual_model_getter_stubbed": True,
        "opcode_pins": len(pins),
        "cases": results,
    }
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print("CHECKPOINT329_INTEGRATED_ORIGINAL_PASS", len(results), len(pins))


if __name__ == "__main__":
    main()
