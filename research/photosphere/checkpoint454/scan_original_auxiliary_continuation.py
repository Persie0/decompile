#!/usr/bin/env python3
"""Static, checksum-pinned source-original Ceres auxiliary continuation inventory.

This intentionally does NOT construct a Ceres object or execute residual registration.
The report distinguishes original decoded instructions from bounded reachability;
an edge leaving the scan range is an unresolved frontier, not an implicit return.
"""
import argparse
import hashlib
import json
import re
from collections import deque
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from elftools.elf.elffile import ELFFile

EXPECTED_ELF_SHA256 = "878feb4ab3912bc0a4c399d9eb14b6c615926e132b324ad8ea02d4988fd428d1"
WINDOWS = {
    "problem_wrapper": (0x133b48, 0x133b74),
    "problem_pimpl_return": (0x13435c, 0x134394),
    "aux_entry_and_helper": (0x1399c0, 0x139ad0),
    "aux_tail_frontier": (0x17f494, 0x17fc94),
}
DIRECT_BRANCH = {"b", "bl"}
CONDITIONAL = {"cbz", "cbnz", "tbz", "tbnz"}
HEX_TARGET = re.compile(r"#(0x[0-9a-fA-F]+)")

def target_of(ins):
    if ins.mnemonic not in (DIRECT_BRANCH | CONDITIONAL) and not ins.mnemonic.startswith("b."):
        return None
    match = HEX_TARGET.search(ins.op_str)
    return int(match.group(1), 16) if match else None

def record(ins, raw):
    return {
        "pc": hex(ins.address),
        "opcode_le_hex": raw[ins.address:ins.address + 4].hex(),
        "mnemonic": ins.mnemonic,
        "operands": ins.op_str,
    }

def trace_bounded_cfg(by_pc, start, low, high):
    pending = deque([start])
    visited = set()
    edges = []
    unresolved = []
    calls = []
    returns = []
    indirect = []
    while pending:
        pc = pending.popleft()
        if pc in visited:
            continue
        if not (low <= pc < high):
            unresolved.append({"from": None, "to": hex(pc), "reason": "outside_bound"})
            continue
        ins = by_pc.get(pc)
        if ins is None:
            unresolved.append({"from": None, "to": hex(pc), "reason": "not_decoded"})
            continue
        visited.add(pc)
        mn = ins.mnemonic
        next_pc = pc + 4
        branch_to = target_of(ins)
        if mn == "ret":
            returns.append(hex(pc))
            continue
        if mn in ("br", "blr", "braa", "brab", "blraa", "blrab"):
            indirect.append({"pc": hex(pc), "insn": mn, "register": ins.op_str})
            if mn.startswith("blr"):
                pending.append(next_pc)
            continue
        if mn == "bl":
            calls.append({"pc": hex(pc), "target": hex(branch_to) if branch_to is not None else None})
            pending.append(next_pc)
            continue
        if mn == "b":
            edges.append({"from": hex(pc), "to": hex(branch_to) if branch_to is not None else None, "type": "tail_or_jump"})
            if branch_to is not None and low <= branch_to < high:
                pending.append(branch_to)
            else:
                unresolved.append({"from": hex(pc), "to": hex(branch_to) if branch_to is not None else None, "reason": "branch_outside_bound"})
            continue
        if mn in CONDITIONAL or mn.startswith("b."):
            edges.append({"from": hex(pc), "to": hex(branch_to) if branch_to is not None else None, "type": "conditional"})
            if branch_to is not None:
                if low <= branch_to < high:
                    pending.append(branch_to)
                else:
                    unresolved.append({"from": hex(pc), "to": hex(branch_to), "reason": "conditional_outside_bound"})
            pending.append(next_pc)
            continue
        pending.append(next_pc)
    return {
        "entry": hex(start),
        "scan_bound": [hex(low), hex(high)],
        "reachable_instruction_count": len(visited),
        "reachable_pcs": [hex(p) for p in sorted(visited)],
        "source_calls": calls,
        "source_branches": edges,
        "source_returns": returns,
        "source_indirect_transfers": indirect,
        "out_of_bound_or_undecoded_frontier": unresolved,
        "complete_control_flow_proven": not unresolved and not indirect,
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("elf", type=Path)
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    raw = args.elf.read_bytes()
    actual_sha = hashlib.sha256(raw).hexdigest()
    assert actual_sha == EXPECTED_ELF_SHA256, ("original GCam ARM64 ELF mismatch", actual_sha)
    with args.elf.open("rb") as stream:
        elf = ELFFile(stream)
        assert elf["e_machine"] == "EM_AARCH64"
        # This exact original ELF uses matching raw-file offsets and virtual addresses
        # for the source-address windows below; assert rather than silently assume.
        segments = [seg for seg in elf.iter_segments() if seg["p_type"] == "PT_LOAD"]
        for lo, hi in WINDOWS.values():
            assert any(
                seg["p_offset"] <= lo and hi <= seg["p_offset"] + seg["p_filesz"]
                and seg["p_vaddr"] - seg["p_offset"] == 0
                for seg in segments
            ), ("unmapped original source window", hex(lo), hex(hi))
    cs = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    decoded = {}
    by_pc = {}
    for name, (lo, hi) in WINDOWS.items():
        insns = list(cs.disasm(raw[lo:hi], lo))
        assert len(insns) == (hi - lo) // 4, ("source decode gap", name)
        decoded[name] = [record(i, raw) for i in insns]
        for ins in insns:
            by_pc[ins.address] = ins
    assert (by_pc[0x133b60].mnemonic, by_pc[0x133b60].op_str) == ("bl", "#0x1342ec")
    assert (by_pc[0x134380].mnemonic, by_pc[0x134380].op_str) == ("bl", "#0x1399c0")
    assert (by_pc[0x134384].mnemonic, by_pc[0x134384].op_str) == ("stur", "x20, [x19, #-0x88]")
    assert (by_pc[0x133b64].mnemonic, by_pc[0x133b64].op_str) == ("str", "x20, [x19]")
    aux_instructions = [
        ins for pc, ins in sorted(by_pc.items()) if 0x1399c0 <= pc < 0x139ad0
    ]
    aux_transfers = [
        {"pc": hex(ins.address), "mnemonic": ins.mnemonic,
         "operands": ins.op_str, "target": hex(target_of(ins)) if target_of(ins) is not None else None}
        for ins in aux_instructions if ins.mnemonic in DIRECT_BRANCH
        or ins.mnemonic in CONDITIONAL or ins.mnemonic.startswith("b.")
        or ins.mnemonic in ("ret", "br", "blr")
    ]
    nested_helper_refs = [x for x in aux_transfers if x["target"] == "0x139a30"]
    tail_refs = [x for x in aux_transfers if x["target"] == "0x17f494"]
    assert nested_helper_refs, "expected original 0x139a30 dependency not found"
    assert tail_refs, "expected original 0x17f494 dependency not found"
    aux_cfg = trace_bounded_cfg(by_pc, 0x1399c0, 0x1399c0, 0x139ad0)
    tail_cfg = trace_bounded_cfg(by_pc, 0x17f494, 0x17f494, 0x17fc94)
    result = {
        "checkpoint": 454,
        "original_elf_sha256": EXPECTED_ELF_SHA256,
        "original_source_binary_verified": True,
        "original_problem_pimpl_constructor_453_still_stops_before_1399c0": True,
        "source_original_auxiliary_initializer_executed": False,
        "source_original_problem_owner_attachments_executed": False,
        "source_original_ceres_registration_executed": False,
        "auxiliary_entry_pc": "0x1399c0",
        "auxiliary_nested_helper_pc": "0x139a30",
        "auxiliary_tail_entry_pc": "0x17f494",
        "auxiliary_helper_references": nested_helper_refs,
        "auxiliary_tail_references": tail_refs,
        "auxiliary_transfer_inventory": aux_transfers,
        "auxiliary_cfg": aux_cfg,
        "tail_cfg": tail_cfg,
        "source_windows": decoded,
    }
    serialized = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(serialized, encoding="utf-8")
    print("CHECKPOINT454_ORIGINAL_AUXILIARY_FRONTIER=" + json.dumps({
        "checkpoint": 454,
        "elf_sha256": EXPECTED_ELF_SHA256,
        "aux_helper_references": nested_helper_refs,
        "aux_tail_references": tail_refs,
        "auxiliary_calls": aux_cfg["source_calls"],
        "auxiliary_returns": aux_cfg["source_returns"],
        "auxiliary_frontier": aux_cfg["out_of_bound_or_undecoded_frontier"],
        "tail_reachable_instruction_count": tail_cfg["reachable_instruction_count"],
        "tail_source_calls": tail_cfg["source_calls"],
        "tail_source_returns": tail_cfg["source_returns"],
        "tail_indirect_transfers": tail_cfg["source_indirect_transfers"],
        "tail_unresolved_frontier": tail_cfg["out_of_bound_or_undecoded_frontier"],
        "native_ceres_construction_completed": False,
    }, sort_keys=True))

if __name__ == "__main__":
    main()
