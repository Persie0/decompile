#!/usr/bin/env python3
"""Checkpoint303: original ARM64 mode-2 null-config srand caller and bounded call graph.

Uses unchanged SHA-pinned GCam 8.8.225 ELF bytes and .eh_frame FDE ownership.
Static direct-call reachability is NOT proof of real capture reachability.
"""
import argparse
import hashlib
import json
from bisect import bisect_right
from collections import defaultdict, deque
from pathlib import Path

ORIGINAL_SHA = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
TEXT_START = 0xED630
# Exact-original instructions, including two separate mode-2 constructor paths.
PINS = {
    0x2BC1E8: ("mov", "x4, xzr"),
    0x2BC1F4: ("bl", "#0x2d4de4"),
    0x2B9DC4: ("bl", "#0x2bbe10"),
    0x2B9F74: ("bl", "#0x2bbe10"),
    0x2D4E0C: ("mov", "w0, #2"),
    0x2D4E10: ("mov", "x1, x4"),
    0x2D4E28: ("bl", "#0x2d3d98"),
    0x2D4E30: ("cbz", "x0, #0x2d4ec0"),
    0x2D4E38: ("ldr", "x0, [x0, #0x60]"),
    0x2D4E3C: ("bl", "#0x2d70a4"),
    0x2D3DAC: ("mov", "x25, x1"),
    0x2D3E88: ("cbz", "x25, #0x2d4014"),
    0x2D3FCC: ("cbz", "x25, #0x2d4054"),
    0x2D3FEC: ("ldr", "x8, [x25, #0x40]"),
    0x2D3FF0: ("str", "x8, [x19, #0x60]"),
    0x2D4058: ("mov", "x10, #-1"),
    0x2D4068: ("str", "x10, [x19, #0x60]"),
    0x2D41D4: ("ldur", "x0, [x20, #-0x50]"),
    0x2D41D8: ("bl", "#0x2d70a4"),
    0x2D70A4: ("mov", "w8, #0x10e1"),
    0x2D70A8: ("cmn", "x0, #1"),
    0x2D70AC: ("csel", "x0, x8, x0, eq"),
    0x2D70B0: ("b", "#0x2cbb90"),
    0x2C9BD4: ("mov", "x25, x4"),
    0x2C9C68: ("mov", "w0, #2"),
    0x2C9C74: ("mov", "x1, x25"),
    0x2C9C7C: ("bl", "#0x2d3d98"),
    0x120914: ("bl", "#0x30f860"),
    0x3074E4: ("bl", "#0x30f860"),
}
EXPECTED_FDES = {
    0x2BC1F4: (0x2BBE10, 0x76C),
    0x2D4DE4: (0x2D4DE4, 0xFC),
    0x2C9C7C: (0x2C9BB0, 0x4C4),
    0x2D41D8: (0x2D3D98, 0x5D0),
    0x30F860: (0x30F860, 0xFCC),
}
DEPTH = 6


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("elf", type=Path)
    ap.add_argument("--output", type=Path, default=Path("checkpoint303-original-seed-provenance.json"))
    a = ap.parse_args()
    original = a.elf.read_bytes()
    assert hashlib.sha256(original).hexdigest() == ORIGINAL_SHA, "original ELF SHA changed"
    from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs
    from elftools.dwarf.callframe import FDE
    from elftools.elf.elffile import ELFFile

    with a.elf.open("rb") as src:
        elf = ELFFile(src)
        sec = elf.get_section_by_name(".text")
        assert sec and int(sec["sh_addr"]) == int(sec["sh_offset"]) == TEXT_START
        end = TEXT_START + int(sec["sh_size"])
        frames = sorted(
            (int(x["initial_location"]), int(x["address_range"]))
            for x in elf.get_dwarf_info().EH_CFI_entries()
            if isinstance(x, FDE)
        )
    frame_starts = [s for s, length in frames]
    def fde(pc):
        i = bisect_right(frame_starts, pc) - 1
        if i < 0:
            return None
        start, length = frames[i]
        return (start, length) if pc < start + length else None
    for pc, expected in EXPECTED_FDES.items():
        assert fde(pc) == expected, (hex(pc), fde(pc), expected)

    decoder = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    for pc, expected in PINS.items():
        assert TEXT_START <= pc < end
        found = list(decoder.disasm(original[pc:pc + 4], pc))
        assert len(found) == 1
        assert (found[0].mnemonic, found[0].op_str) == expected, (
            hex(pc), found[0].mnemonic, found[0].op_str, expected
        )

    inbound = defaultdict(list)
    direct = defaultdict(list)
    for inst in decoder.disasm(original[TEXT_START:end], TEXT_START):
        if inst.mnemonic not in ("bl", "b") or not inst.op_str.startswith("#0x"):
            continue
        try:
            target = int(inst.op_str[1:], 16)
        except ValueError:
            continue
        direct[(inst.mnemonic, target)].append(inst.address)
        source_fde, dest_fde = fde(inst.address), fde(target)
        if source_fde is None or dest_fde is None:
            continue
        src, dst = source_fde[0], dest_fde[0]
        if src == dst:
            continue
        # Preserve only *entrypoint* tail branches. Other "b" are intra-function flow.
        if inst.mnemonic == "b" and target != dst:
            continue
        inbound[dst].append((src, inst.address, inst.mnemonic))

    assert direct[("bl", 0x2D4DE4)] == [0x2BC1F4]
    assert direct[("bl", 0x2D3D98)] == [0x2C9C7C, 0x2D4E28]
    assert direct[("bl", 0x2D70A4)] == [0x2D41D8, 0x2D4E3C]
    assert direct[("bl", 0x30F860)] == [0x120914, 0x3074E4]
    assert [site for src, site, kind in inbound[0x2BBE10] if kind == "bl"] == [
        0x2B9DC4, 0x2B9F74
    ]

    def ancestors(root):
        seen = {root}
        queue = deque([(root, 0)])
        while queue:
            here, depth = queue.popleft()
            if depth >= DEPTH:
                continue
            for caller, site, kind in inbound[here]:
                if caller not in seen:
                    seen.add(caller)
                    queue.append((caller, depth + 1))
        return seen
    first = ancestors(0x2BBE10)
    second = ancestors(0x2C9BB0)
    ransac = ancestors(0x30F860)
    common = sorted((first | second) & ransac)
    assert not common, (
        "new direct path found; re-evaluate limitations before making claims",
        [hex(x) for x in common],
    )

    result = {
        "checkpoint": 303,
        "original_elf_sha256": ORIGINAL_SHA,
        "pinned_original_instruction_count": len(PINS),
        "mode2_wrapper_entry": "0x2d4de4",
        "mode2_wrapper_direct_bl_callers": ["0x2bc1f4"],
        "mode2_caller_fde_start": "0x2bbe10",
        "mode2_caller_fde_size": "0x76c",
        "mode2_caller_direct_bl_inbound": ["0x2b9dc4", "0x2b9f74"],
        "mode2_caller_config_x4_zero": True,
        "constructor_mode": 2,
        "null_config_raw_seed_u64": (1 << 64) - 1,
        "null_config_srand_argument_w0": 4321,
        "constructor_direct_seed_call": "0x2d41d8",
        "wrapper_direct_seed_call": "0x2d4e3c",
        "wrapper_checks_constructor_nonnull": True,
        "other_mode2_constructor_call": "0x2c9c7c",
        "other_constructor_config_source": "incoming x4 forwarded via x25 (not statically proven null)",
        "original_ransac_entry": "0x30f860",
        "original_ransac_direct_bl_callers": ["0x120914", "0x3074e4"],
        "direct_call_graph_ancestry_depth_limit": DEPTH,
        "bounded_direct_ancestor_intersection": [hex(x) for x in common],
        "normal_capture_reachability_proven": False,
        "actual_android_bionic_srand_executed": False,
        "process_global_rand_state_proven": False,
        "full_pixel_parity_proven": False,
    }
    a.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print("CHECKPOINT303_NATIVE_SOURCE_ORACLE", json.dumps(result, sort_keys=True))
    print("CHECKPOINT303_NATIVE_ORIGINAL_VERIFIED", len(PINS), len(frames), len(first), len(second), len(ransac))


if __name__ == "__main__":
    main()
