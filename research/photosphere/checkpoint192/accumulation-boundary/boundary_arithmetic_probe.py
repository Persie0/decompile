#!/usr/bin/env python3
"""Execute only native coordinate-key and occupancy-update instruction blocks."""
import hashlib, importlib.util, json, struct
from pathlib import Path
from unicorn.arm64_const import *

HERE = Path(__file__).resolve()
VM_PATH = HERE.parents[2] / "checkpoint190/native_chroma_resize_probe.py"
spec = importlib.util.spec_from_file_location("native_vm", VM_PATH)
vm = importlib.util.module_from_spec(spec); spec.loader.exec_module(vm)
STOP_PC = 0x70201000
REC = vm.SW + 0x3000
NODE = vm.SW + 0x3100
MASK32 = 0xffffffff
uc = vm.create_vm()
uc.mem_map(STOP_PC, 0x1000, 7)

def pack_key(local_x, local_y, origin_x, origin_y):
    local = ((local_y & MASK32) << 32) | (local_x & MASK32)
    origin = ((origin_y & MASK32) << 32) | (origin_x & MASK32)
    uc.reg_write(UC_ARM64_REG_PC, 0)
    for reg, value in [(UC_ARM64_REG_X9, local), (UC_ARM64_REG_X24, origin),
                       (UC_ARM64_REG_X22, (origin_y & MASK32) << 32),
                       (UC_ARM64_REG_X10, 0), (UC_ARM64_REG_X11, 0),
                       (UC_ARM64_REG_X26, 0), (UC_ARM64_REG_W10, 0),
                       (UC_ARM64_REG_W20, 0), (UC_ARM64_REG_W28, 0)]:
        uc.reg_write(reg, value)
    uc.emu_start(0x323d50, 0x323d68, count=16)
    assert uc.reg_read(UC_ARM64_REG_PC) == 0x323d68
    return uc.reg_read(UC_ARM64_REG_X10)

def update_count(old, incoming):
    uc.mem_write(REC, bytes(8) + struct.pack("<I", incoming & MASK32))
    uc.mem_write(NODE, bytes(8) + struct.pack("<I", old & MASK32))
    for reg, value in [(UC_ARM64_REG_SP, vm.STACK + 0xf000),
                       (UC_ARM64_REG_X30, STOP_PC), (UC_ARM64_REG_X8, REC),
                       (UC_ARM64_REG_X19, 0), (UC_ARM64_REG_X27, 12),
                       (UC_ARM64_REG_X17, NODE)]:
        uc.reg_write(reg, value)
    uc.emu_start(0x323e40, 0x323e54, count=16)
    assert uc.reg_read(UC_ARM64_REG_PC) == 0x323e54
    return struct.unpack("<I", uc.mem_read(NODE + 8, 4))[0]

coords = [
    {"local_x": 5, "local_y": 9, "origin_x": 7, "origin_y": 11},
    {"local_x": MASK32, "local_y": MASK32, "origin_x": 1, "origin_y": 2},
    {"local_x": 0x7fffffff, "local_y": 0x80000000, "origin_x": 1, "origin_y": MASK32},
    {"local_x": 0x80000000, "local_y": 0x7fffffff, "origin_x": MASK32, "origin_y": 1},
    {"local_x": 0xffffffff, "local_y": 0x80000000, "origin_x": 0xffffffff, "origin_y": 0x80000000}
]
coord_fixture = []
for c in coords:
    got = pack_key(**c)
    x = (c["local_x"] + c["origin_x"]) & MASK32
    y = (c["local_y"] + c["origin_y"]) & MASK32
    expected = (y << 32) | x
    assert got == expected, (c, hex(got), hex(expected))
    coord_fixture.append({**c, "packed_key_hex": f"0x{got:016x}", "x_u32": x, "y_u32": y,
                          "x_i32": x if x < 0x80000000 else x - (1 << 32),
                          "y_i32": y if y < 0x80000000 else y - (1 << 32)})
counts = [(0, 0), (1, 2), (MASK32, 1), (0x80000000, 0x80000000), (MASK32, MASK32)]
count_fixture = []
for old, incoming in counts:
    got = update_count(old, incoming)
    expected = (old + incoming) & MASK32
    assert got == expected, (old, incoming, got, expected)
    count_fixture.append({"existing_u32": old, "incoming_u32": incoming,
                          "stored_u32": got, "stored_i32": got if got < 0x80000000 else got - (1 << 32)})
result = {
    "elf_sha256": hashlib.sha256(vm.ELF_PATH.read_bytes()).hexdigest(),
    "scope": "original instruction blocks only; no full boundary-consumer call",
    "coordinate_block": {"entry": "0x323d50", "end_before": "0x323d68", "cases": coord_fixture,
       "finding": "low and high 32-bit coordinate halves add modulo 2^32 and are packed as [y:u32][x:u32]"},
    "occupancy_block": {"entry": "0x323e40", "end_before": "0x323e54", "cases": count_fixture,
       "finding": "incoming and existing 32-bit occupancy add modulo 2^32; no saturation/check in this update block"},
    "key_match": "consumer compares stored x and y 32-bit words for equality; signedness is not involved in key equality",
    "limits": ["The map insertion/lookup call and complete source-owner ABI were not executed.",
               "Spatial ROI bounds use signed condition codes elsewhere in the consumer; this probe does not claim arbitrary wrapped coordinates pass those bounds."]
}
assert result["elf_sha256"] == vm.EXPECTED
HERE.with_name("native-boundary-arithmetic-fixtures.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({"coordinate_cases":len(coord_fixture), "occupancy_cases":len(count_fixture), "all_exact":True,
                  "elf_sha256":result["elf_sha256"]}, indent=2))
