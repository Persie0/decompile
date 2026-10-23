#!/usr/bin/env python3
"""Execute the original ARM64 IBFS label finalizer on synthetic 1-node graphs.

The call target is raw ELF 0x33dc58 from the SHA-pinned liblightcycle.so.
Only allocator/free entry points are intercepted; the finalizer instructions run
from the original binary bytes. The synthetic object uses recovered solver
fields: node count/source/sink at +8/+0xc/+0x10, adjacency table at +0x18,
residual capacities at +0x30, labels vector at +0x158.
"""
from pathlib import Path
import sys

sys.path.insert(0, "/tmp/gcam206-python")
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X19, UC_ARM64_REG_X30

ELF = Path(__file__).resolve().parents[2] / "native" / "liblightcycle.so"
ELF_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
CODE_BASE = 0
CODE_MAP_SIZE = 0x500000
STACK_BASE = 0x700000
HEAP_BASE = 0x800000
STOP = 0x900000
MALLOC = 0x3F19F4
FREE = 0x3F1A98
MEMMOVE = 0x3FBB60
FINALIZER = 0x33DC58

with ELF.open("rb") as f:
    elf = ELFFile(f)
    f.seek(0)
    raw = f.read()
    actual_hash = __import__("hashlib").sha256(raw).hexdigest()
    assert actual_hash == ELF_SHA256, actual_hash


def run_case(name, node_count, residual_caps, pair_arcs=()):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    uc.mem_map(CODE_BASE, CODE_MAP_SIZE)
    uc.mem_write(CODE_BASE, raw)
    uc.mem_map(STACK_BASE, 0x10000)
    uc.mem_map(HEAP_BASE, 0x10000)
    uc.mem_map(STOP, 0x1000)

    obj = 0x600000
    uc.mem_map(obj, 0x1000)
    adj = 0x610000
    uc.mem_map(adj, 0x1000)
    caps = 0x620000
    uc.mem_map(caps, 0x1000)
    labels = 0x630000
    uc.mem_map(labels, 0x1000)
    vec_data = 0x640000
    uc.mem_map(vec_data, 0x1000)

    source_id, sink_id = node_count, node_count + 1
    uc.mem_write(obj + 8, node_count.to_bytes(4, "little", signed=True))
    uc.mem_write(obj + 0xC, source_id.to_bytes(4, "little", signed=True))
    uc.mem_write(obj + 0x10, sink_id.to_bytes(4, "little", signed=True))
    uc.mem_write(obj + 0x18, adj.to_bytes(8, "little"))
    uc.mem_write(obj + 0x30, caps.to_bytes(8, "little"))

    # The native adjacency table holds one 24-byte std::vector descriptor per
    # pixel. Each edge record is 12 bytes: neighbor id, padding, residual index.
    per_node = [[] for _ in range(node_count)]
    for u, v, cap_uv_index, cap_vu_index in pair_arcs:
        per_node[u].append((v, cap_uv_index))
        per_node[v].append((u, cap_vu_index))
    for node, records in enumerate(per_node):
        begin = vec_data + 12 * sum(map(len, per_node[:node]))
        end = begin + 12 * len(records)
        desc = adj + 24 * node
        uc.mem_write(desc, begin.to_bytes(8, "little"))
        uc.mem_write(desc + 8, end.to_bytes(8, "little"))
        uc.mem_write(desc + 16, end.to_bytes(8, "little"))
        for offset, (neighbor, cap_index) in enumerate(records):
            record = begin + offset * 12
            uc.mem_write(record, neighbor.to_bytes(4, "little", signed=True))
            uc.mem_write(record + 4, bytes(4))
            uc.mem_write(record + 8, cap_index.to_bytes(4, "little", signed=True))

    cap_bytes = bytearray(8 * 64)
    for index, value in residual_caps.items():
        cap_bytes[index * 8:index * 8 + 8] = int(value).to_bytes(8, "little", signed=True)
    uc.mem_write(caps, bytes(cap_bytes))
    label_count = node_count + 2
    uc.mem_write(obj + 0x158, labels.to_bytes(8, "little"))
    uc.mem_write(obj + 0x160, (labels + 4 * label_count).to_bytes(8, "little"))
    uc.mem_write(obj + 0x168, (labels + 4 * label_count).to_bytes(8, "little"))
    uc.mem_write(labels, bytes(4 * label_count))

    heap_next = [HEAP_BASE]

    def allocator(emu, address, size, user_data):
        if address == MALLOC:
            n = emu.reg_read(UC_ARM64_REG_X0)
            ptr = heap_next[0]
            alloc = max((n + 15) & ~15, 16)
            heap_next[0] += alloc
            emu.reg_write(UC_ARM64_REG_X0, ptr)
            emu.reg_write(UC_ARM64_REG_PC, emu.reg_read(UC_ARM64_REG_X30))
        elif address == FREE:
            emu.reg_write(UC_ARM64_REG_PC, emu.reg_read(UC_ARM64_REG_X30))
        elif address == MEMMOVE:
            dst = emu.reg_read(UC_ARM64_REG_X0)
            src = emu.reg_read(UC_ARM64_REG_X1)
            n = emu.reg_read(UC_ARM64_REG_X2)
            emu.mem_write(dst, bytes(emu.mem_read(src, n)))
            emu.reg_write(UC_ARM64_REG_X0, dst)
            emu.reg_write(UC_ARM64_REG_PC, emu.reg_read(UC_ARM64_REG_X30))

    uc.hook_add(UC_HOOK_CODE, allocator, begin=MALLOC, end=MALLOC)
    uc.hook_add(UC_HOOK_CODE, allocator, begin=FREE, end=FREE)
    uc.hook_add(UC_HOOK_CODE, allocator, begin=MEMMOVE, end=MEMMOVE)
    uc.reg_write(UC_ARM64_REG_SP, STACK_BASE + 0xF000)
    uc.reg_write(UC_ARM64_REG_X0, obj)
    uc.reg_write(UC_ARM64_REG_X30, STOP)
    try:
        uc.emu_start(FINALIZER, STOP, count=5000)
    except Exception as error:
        print("native finalizer exception", name, type(error).__name__, error, "PC", hex(uc.reg_read(UC_ARM64_REG_PC)))
        raise
    got = [int.from_bytes(uc.mem_read(labels + 4 * i, 4), "little", signed=True) for i in range(label_count)]
    print({"case": name, "pixel_labels": got[:node_count], "source_label": got[source_id], "sink_label": got[sink_id], "residual_caps": residual_caps, "pair_arcs": pair_arcs})
    return got


if __name__ == "__main__":
    # Terminal capacity indexing is 2*i for source->pixel, 2*(n+i) for
    # pixel->sink. A connected neutral pair also gets two positive residual
    # pair arcs at indices 8 and 9, beyond the terminal slots for n=2.
    assert run_case("no-terminals", 1, {})[0] == 0
    assert run_case("old-terminal", 1, {0: 10_000_000_000_000})[0] == 0
    assert run_case("new-terminal", 1, {2: 10_000_000_000_000})[0] == 1
    connected = run_case("two-node-connected-neutral", 2, {8: 10_000, 9: 10_000}, [(0, 1, 8, 9)])
    assert connected[:2] == [0, 0], connected
    sink_reached = run_case("two-node-connected-new-terminal", 2, {4: 10_000_000_000_000, 8: 10_000, 9: 10_000}, [(0, 1, 8, 9)])
    assert sink_reached[:2] == [1, 1], sink_reached
