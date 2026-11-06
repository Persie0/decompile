#!/usr/bin/env python3
"""Source-execute original GCam ARM64 FOV record-copy and vector-growth code.

Only external helper boundaries are stubbed: local alloc/free, string-like
member copy, imported memcpy. The original constructor and vector-growth
instructions remain unmodified. No numerical optimizer/device run is implied.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_PC,
    UC_ARM64_REG_SP,
    UC_ARM64_REG_X0,
    UC_ARM64_REG_X1,
    UC_ARM64_REG_X2,
    UC_ARM64_REG_X30,
)

EXPECTED_SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
RET = bytes.fromhex("c0035fd6")
COPY_ENTRY = 0x1246e8
GROW_ENTRY = 0x318b28
ALLOC = 0x3f19f4
FREE = 0x3f1a98
MEMCPY = 0x3fbb60
MEMBER_COPY = 0x3f1e70
RETURN_PC = 0x230100
SRC = 0x241000
OLD = 0x242000
DIRECT = 0x243000
HEADER = 0x244000
STACK = 0x250800
HEAP = 0x260000
CHILD_28 = 0x270000
CHILD_36 = 0x270100


def record(status, first, second, seed):
    data = bytearray(0x80)
    for i in range(0x28):
        data[i] = (i * 17 + seed) & 0xff
    data[0x40:0x4c] = struct.pack("<Iii", status, first, second)
    return data


def make_vm(original):
    vm = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for page in (0x124000, 0x318000):
        vm.mem_map(page, 0x1000)
        vm.mem_write(page, original[page : page + 0x1000])
    for page in (0x3f1000, 0x3fb000):
        vm.mem_map(page, 0x1000)
    for pc in (ALLOC, FREE, MEMCPY, MEMBER_COPY):
        vm.mem_write(pc, RET)
    vm.mem_map(0x230000, 0x1000)
    vm.mem_write(RETURN_PC, RET)
    vm.mem_map(0x240000, 0x10000)
    vm.mem_map(0x250000, 0x1000)
    vm.mem_map(0x260000, 0x10000)
    vm.mem_map(0x270000, 0x1000)
    vm.reg_write(UC_ARM64_REG_SP, STACK)
    vm.reg_write(UC_ARM64_REG_X30, RETURN_PC)
    state = {"alloc": [], "free": [], "memcpy": [], "member_copy": 0, "pcs": [], "heap_next": HEAP}

    def hook(u, pc, size, ignored):
        state["pcs"].append(pc)
        if pc == RETURN_PC:
            u.emu_stop()
        elif pc == ALLOC:
            requested = u.reg_read(UC_ARM64_REG_X0)
            assert 0 < requested <= 8192, requested
            at = (state["heap_next"] + 15) & ~15
            assert at + requested < 0x270000, (at, requested)
            state["heap_next"] = (at + requested + 15) & ~15
            state["alloc"].append({"bytes": requested, "address": at})
            u.reg_write(UC_ARM64_REG_X0, at)
        elif pc == FREE:
            state["free"].append(u.reg_read(UC_ARM64_REG_X0))
        elif pc == MEMCPY:
            dest = u.reg_read(UC_ARM64_REG_X0)
            src = u.reg_read(UC_ARM64_REG_X1)
            count = u.reg_read(UC_ARM64_REG_X2)
            assert 0 < count <= 4096, count
            u.mem_write(dest, bytes(u.mem_read(src, count)))
            state["memcpy"].append(count)
        elif pc == MEMBER_COPY:
            state["member_copy"] += 1

    vm.hook_add(UC_HOOK_CODE, hook)
    return vm, state


def put_children(vm, data, count28, count36):
    if count28:
        payload = bytes((i * 31 + 5) & 0xff for i in range(count28 * 28))
        vm.mem_write(CHILD_28, payload)
        data[0x50:0x68] = struct.pack("<QQQ", CHILD_28, CHILD_28 + len(payload), CHILD_28 + len(payload))
    if count36:
        payload = bytes((i * 13 + 7) & 0xff for i in range(count36 * 36))
        vm.mem_write(CHILD_36, payload)
        data[0x68:0x80] = struct.pack("<QQQ", CHILD_36, CHILD_36 + len(payload), CHILD_36 + len(payload))


def inspect_dest(vm, base, source, count28=0, count36=0):
    dest = bytes(vm.mem_read(base, 0x80))
    assert dest[:0x28] == source[:0x28]
    assert dest[0x40:0x4c] == source[0x40:0x4c], (dest[0x40:0x4c].hex(), source[0x40:0x4c].hex())
    for offset, srcptr, n, stride in ((0x50, CHILD_28, count28, 28), (0x68, CHILD_36, count36, 36)):
        begin, end, cap = struct.unpack_from("<QQQ", dest, offset)
        if n:
            assert begin != srcptr and end - begin == n * stride and cap - begin >= n * stride
            assert bytes(vm.mem_read(begin, n * stride)) == bytes(vm.mem_read(srcptr, n * stride))
        else:
            assert (begin, end, cap) == (0, 0, 0), (offset, begin, end, cap)
    return list(struct.unpack_from("<Iii", dest, 0x40))


def execute(vm, entry, state):
    vm.emu_start(entry, RETURN_PC + 4, timeout=1000000, count=5000)
    assert state["pcs"][-1] == RETURN_PC, [hex(pc) for pc in state["pcs"][-12:]]


def direct_case(original, status, count28, count36):
    vm, state = make_vm(original)
    source = record(status, -7, 9, 37)
    put_children(vm, source, count28, count36)
    vm.mem_write(SRC, bytes(source))
    vm.mem_write(DIRECT, b"\xa5" * 0x80)
    vm.reg_write(UC_ARM64_REG_X0, DIRECT)
    vm.reg_write(UC_ARM64_REG_X1, SRC)
    execute(vm, COPY_ENTRY, state)
    values = inspect_dest(vm, DIRECT, source, count28, count36)
    assert 0x124728 in state["pcs"] and 0x12472c in state["pcs"]
    assert 0x124878 in state["pcs"]
    assert state["member_copy"] == 1
    assert state["memcpy"] == ([count28 * 28] if count28 else []) + ([count36 * 36] if count36 else [])
    assert [a["bytes"] for a in state["alloc"]] == ([count28 * 28] if count28 else []) + ([count36 * 36] if count36 else [])
    return {
        "kind": "direct_copy",
        "input_status": status,
        "endpoints": [-7, 9],
        "output_fields": values,
        "nested_28_count": count28,
        "nested_36_count": count36,
        "allocation_bytes": [a["bytes"] for a in state["alloc"]],
        "memcpy_bytes": state["memcpy"],
        "source_pc_count": len(state["pcs"]),
    }


def growth_case(original, count, status, nested):
    vm, state = make_vm(original)
    source = record(status, -7, 9, 71)
    put_children(vm, source, 1 if nested else 0, 1 if nested else 0)
    vm.mem_write(SRC, bytes(source))
    old_statuses = []
    for i in range(count):
        old_status = (0x80000001 + i * 119) & 0xffffffff
        old_statuses.append(old_status)
        data = record(old_status, i, i + 1, 9 + i)
        vm.mem_write(OLD + i * 0x80, bytes(data))
    vm.mem_write(HEADER, struct.pack("<QQQ", OLD if count else 0, OLD + count * 128 if count else 0, OLD + count * 128 if count else 0))
    vm.reg_write(UC_ARM64_REG_X0, HEADER)
    vm.reg_write(UC_ARM64_REG_X1, SRC)
    execute(vm, GROW_ENTRY, state)
    begin, end, capacity = struct.unpack("<QQQ", bytes(vm.mem_read(HEADER, 24)))
    expected_capacity = max(count + 1, count * 2)
    assert end - begin == (count + 1) * 128, (count, begin, end)
    assert capacity - begin == expected_capacity * 128, (count, capacity, begin)
    assert [a["bytes"] for a in state["alloc"]][0] == expected_capacity * 128
    for i, old_status in enumerate(old_statuses):
        output = bytes(vm.mem_read(begin + i * 128, 128))
        assert struct.unpack_from("<I", output, 0x40)[0] == old_status, (count, i)
        assert struct.unpack_from("<ii", output, 0x44) == (i, i + 1)
    values = inspect_dest(vm, begin + count * 128, source, int(nested), int(nested))
    assert 0x318ba4 in state["pcs"]
    if count:
        assert 0x318c00 in state["pcs"] and 0x318c58 in state["pcs"], count
        assert OLD in state["free"], state["free"]
    else:
        assert 0x318cc0 in state["pcs"], state["pcs"][-12:]
    return {
        "kind": "vector_growth",
        "original_records": count,
        "input_status": status,
        "output_fields": values,
        "old_statuses": old_statuses,
        "output_statuses": [*old_statuses, status],
        "new_capacity_records": expected_capacity,
        "allocation_bytes": [a["bytes"] for a in state["alloc"]],
        "memcpy_bytes": state["memcpy"],
        "freed_old_buffer": OLD in state["free"],
        "nested": nested,
        "source_pc_count": len(state["pcs"]),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("elf", type=Path)
    parser.add_argument("--output", type=Path, default=Path("checkpoint328-original-vector-exec.json"))
    args = parser.parse_args()
    original = args.elf.read_bytes()
    assert hashlib.sha256(original).hexdigest() == EXPECTED_SHA
    cs = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    pins = {
        0x12471c: ("ldr", "w8, [x20, #0x48]"),
        0x124720: ("ldr", "x9, [x20, #0x40]"),
        0x124728: ("stur", "w8, [x0, #-8]"),
        0x12472c: ("stur", "x9, [x0, #-0x10]"),
        0x318b84: ("lsl", "x0, x22, #7"),
        0x318ba4: ("bl", "#0x1246e8"),
        0x318c00: ("stur", "w14, [x12, #-0x38]"),
        0x318c04: ("stur", "x13, [x12, #-0x40]"),
        0x318c58: ("stp", "x9, x8, [x20]"),
    }
    for pc, expected in pins.items():
        decoded = list(cs.disasm(original[pc : pc + 4], pc))
        assert len(decoded) == 1 and (decoded[0].mnemonic, decoded[0].op_str) == expected, (hex(pc), expected, decoded)
    cases = []
    for status, cnt28, cnt36 in [
        (0, 0, 0),
        (1, 0, 0),
        (0x80000000, 0, 0),
        (0xffffffff, 0, 0),
        (0x80000001, 1, 0),
        (0x10000, 0, 2),
        (0x12345678, 2, 1),
    ]:
        cases.append(direct_case(original, status, cnt28, cnt36))
    for count, status, nested in [
        (0, 0, False),
        (0, 0x80000001, True),
        (1, 0xffffffff, False),
        (2, 0x10000, False),
        (3, 0x12345678, False),
    ]:
        cases.append(growth_case(original, count, status, nested))
    report = {
        "checkpoint": 328,
        "elf_sha256": EXPECTED_SHA,
        "original_full_copy_constructor_executed": True,
        "original_full_vector_growth_executed": True,
        "nonlocal_helpers_stubbed": ["0x3f19f4 allocator", "0x3f1a98 free", "0x3fbb60 memcpy", "0x3f1e70 member copier"],
        "original_registration_and_optimizer_executed": False,
        "original_android_device_execution": False,
        "opcode_pins": len(pins),
        "cases": cases,
    }
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print("CHECKPOINT328_SOURCE_EXEC_PASS", len(cases), len(pins))
    for c in cases:
        print("CASE", c["kind"], c.get("original_records"), hex(c["input_status"]), "alloc", c["allocation_bytes"], "memcpy", c["memcpy_bytes"])


if __name__ == "__main__":
    main()
